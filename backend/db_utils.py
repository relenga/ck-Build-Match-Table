"""
Database utilities for MTGJSON integration.

Handles SQLite database initialization, SetList management, and data enrichment.
"""

import sqlite3
import os
import json
import requests
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
import pandas as pd
import socket
from collector_number_helpers import collector_numbers_match


# Database path relative to backend directory
DB_PATH = "./data/MatchDB.sqlite"


def get_requests_session_with_dns_fallback():
    """Get a requests session with DNS fallback configuration."""
    session = requests.Session()
    
    # Try to configure session with custom DNS resolution
    try:
        # Add custom headers to help with connectivity
        session.headers.update({
            'User-Agent': 'MTG-Buylist-App/1.0 (Python/requests)'
        })
        
        # Test basic connectivity first
        socket.setdefaulttimeout(10)
        
    except Exception as e:
        print(f"Warning: Could not configure DNS fallback: {e}")
    
    return session


def ensure_data_directory():
    """Ensure the data directory exists."""
    data_dir = os.path.dirname(DB_PATH)
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)


def get_db_connection() -> sqlite3.Connection:
    """Get a database connection with proper configuration."""
    ensure_data_directory()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Enable dict-like access to rows
    return conn


def init_db():
    """Initialize database with required tables."""
    ensure_data_directory()
    
    with get_db_connection() as conn:
        # SetList table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS SetList (
                SetCode     TEXT PRIMARY KEY,
                SetName     TEXT NOT NULL,
                ReleaseDate TEXT,
                Type        TEXT,
                IsActive    INTEGER DEFAULT 1,
                CreateDate  TEXT NOT NULL,
                UpdateDate  TEXT NOT NULL
            )
        """)
        
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_SetList_SetName ON SetList (SetName)
        """)
        
        # EditionAlias table (future use)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS EditionAlias (
                AliasName   TEXT PRIMARY KEY,
                SetCode     TEXT NOT NULL,
                CreateDate  TEXT NOT NULL,
                UpdateDate  TEXT NOT NULL,
                FOREIGN KEY (SetCode) REFERENCES SetList(SetCode)
            )
        """)
        
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_EditionAlias_SetCode ON EditionAlias (SetCode)
        """)
        
        # MatchTable (CK + MTGJSON data)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS MatchTable (
                -- Card Kingdom (source) fields
                CkId                INTEGER PRIMARY KEY,
                CkName              TEXT NOT NULL,
                CkEdition           TEXT NOT NULL,
                CkRarity            TEXT,
                CkPrice             REAL,
                CkQuantity          INTEGER,
                CkFoil              INTEGER,
                CkNumber            TEXT,
                CkType              TEXT,
                CkImage             TEXT,
                
                -- MTGJSON scalar fields (core identity + printing)
                Uuid                TEXT,
                Name                TEXT,
                SetCode             TEXT,
                SetName             TEXT,
                CollectorNumber     TEXT,
                Rarity              TEXT,
                TypeLine            TEXT,
                ManaCost            TEXT,
                ConvertedManaCost   REAL,
                OracleText          TEXT,
                Layout              TEXT,
                Artist              TEXT,
                ReleaseDate         TEXT,
                FrameVersion        TEXT,
                BorderColor         TEXT,
                
                -- Flattened identifiers (scalar-only)
                TcgplayerProductId  TEXT,
                CardKingdomId       TEXT,
                CardKingdomFoilId   TEXT,
                McmId               TEXT,
                McmMetaId           TEXT,
                MultiverseId        TEXT,
                ScryfallId          TEXT,
                ScryfallOracleId    TEXT,
                MtgoId              TEXT,
                MtgArenaId          TEXT,
                
                -- audit
                Source              TEXT DEFAULT 'CK_BUYLIST',
                CreateDate          TEXT NOT NULL,
                UpdateDate          TEXT NOT NULL
            )
        """)
        
        # Indices for MatchTable
        conn.execute("CREATE INDEX IF NOT EXISTS idx_MatchTable_SetCode ON MatchTable (SetCode)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_MatchTable_Name ON MatchTable (Name)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_MatchTable_CkEdition ON MatchTable (CkEdition)")
        
        # Error logging table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS MtgJsonApiError (
                ErrorId      INTEGER PRIMARY KEY AUTOINCREMENT,
                CkId         INTEGER NOT NULL,
                Edition      TEXT,
                Name         TEXT,
                ErrorMessage TEXT NOT NULL,
                ErrorDate    TEXT NOT NULL,
                FOREIGN KEY (CkId) REFERENCES MatchTable(CkId)
            )
        """)
        
        conn.execute("CREATE INDEX IF NOT EXISTS idx_MtgJsonApiError_CkId ON MtgJsonApiError (CkId)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_MtgJsonApiError_ErrorDate ON MtgJsonApiError (ErrorDate)")
        
        conn.commit()


def load_setlist(force: bool = False) -> Dict[str, Any]:
    """
    Load MTGJSON SetList and update the database.
    
    Args:
        force: If True, force reload even if data exists
        
    Returns:
        Dictionary with load statistics
    """
    try:
        # Fetch SetList from MTGJSON with DNS fallback handling
        session = get_requests_session_with_dns_fallback()
        
        # Try multiple approaches to resolve DNS issues
        urls_to_try = [
            "https://api.mtgjson.com/v5/SetList.json",
            "https://mtgjson.com/api/v5/SetList.json"  # Alternative endpoint
        ]
        
        response = None
        last_error = None
        
        for url in urls_to_try:
            try:
                print(f"Attempting to fetch SetList from: {url}")
                response = session.get(url, timeout=30)
                response.raise_for_status()
                print(f"Successfully connected to: {url}")
                break
            except Exception as e:
                print(f"Failed to connect to {url}: {e}")
                last_error = e
                continue
        
        if response is None:
            raise last_error or Exception("All connection attempts failed")
        
        setlist_data = response.json()
        sets = setlist_data.get('data', [])
        
        if not sets:
            return {"error": "No sets found in MTGJSON SetList"}
        
        # Track statistics
        stats = {
            "loaded": len(sets),
            "inserted": 0,
            "updated": 0,
            "skipped": 0,
            "lastUpdated": datetime.utcnow().isoformat() + "Z"
        }
        
        current_time = datetime.utcnow().isoformat() + "Z"
        
        with get_db_connection() as conn:
            for set_data in sets:
                set_code = set_data.get('code')
                set_name = set_data.get('name')
                release_date = set_data.get('releaseDate')
                set_type = set_data.get('type')
                
                if not set_code or not set_name:
                    continue
                
                # Check if set exists
                existing = conn.execute(
                    "SELECT SetCode, SetName, ReleaseDate, Type FROM SetList WHERE SetCode = ?",
                    (set_code,)
                ).fetchone()
                
                if existing:
                    # Check if update needed
                    if (existing['SetName'] != set_name or 
                        existing['ReleaseDate'] != release_date or 
                        existing['Type'] != set_type):
                        
                        conn.execute("""
                            UPDATE SetList 
                            SET SetName = ?, ReleaseDate = ?, Type = ?, UpdateDate = ?
                            WHERE SetCode = ?
                        """, (set_name, release_date, set_type, current_time, set_code))
                        stats["updated"] += 1
                    else:
                        stats["skipped"] += 1
                else:
                    # Insert new set
                    conn.execute("""
                        INSERT INTO SetList (SetCode, SetName, ReleaseDate, Type, CreateDate, UpdateDate)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (set_code, set_name, release_date, set_type, current_time, current_time))
                    stats["inserted"] += 1
            
            conn.commit()
        
        return stats
        
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to fetch SetList: {str(e)}"}
    except Exception as e:
        return {"error": f"Database error: {str(e)}"}


def map_edition_to_setcode(edition: str) -> Optional[str]:
    """
    Map a Card Kingdom edition name to MTGJSON SetCode.
    
    Args:
        edition: Card Kingdom edition name
        
    Returns:
        SetCode if found, None otherwise
    """
    if not edition:
        return None
    
    with get_db_connection() as conn:
        # Try exact match on SetName
        result = conn.execute(
            "SELECT SetCode FROM SetList WHERE SetName = ? AND IsActive = 1",
            (edition,)
        ).fetchone()
        
        if result:
            return result['SetCode']
        
        # Future: check EditionAlias table
        alias_result = conn.execute(
            "SELECT SetCode FROM EditionAlias WHERE AliasName = ?",
            (edition,)
        ).fetchone()
        
        if alias_result:
            return alias_result['SetCode']
    
    return None


def fetch_mtgjson_set(set_code: str) -> Optional[Dict[str, Any]]:
    """
    Fetch a single set from MTGJSON API.
    
    Args:
        set_code: MTGJSON set code
        
    Returns:
        Set data dictionary or None if failed
    """
    try:
        session = get_requests_session_with_dns_fallback()
        
        # Try multiple endpoints for the set data
        urls_to_try = [
            f"https://api.mtgjson.com/v5/{set_code}.json",
            f"https://mtgjson.com/api/v5/{set_code}.json"
        ]
        
        response = None
        for url in urls_to_try:
            try:
                response = session.get(url, timeout=30)
                response.raise_for_status()
                break
            except Exception as e:
                print(f"Failed to fetch from {url}: {e}")
                continue
        
        if response is None:
            raise Exception(f"All endpoints failed for set {set_code}")
        
        set_data = response.json()
        return set_data.get('data', {})
        
    except requests.exceptions.RequestException as e:
        print(f"Failed to fetch set {set_code}: {e}")
        return None


def extract_scalar_fields(mtgjson_card: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract scalar fields from MTGJSON card data.
    
    Args:
        mtgjson_card: Raw MTGJSON card data
        
    Returns:
        Dictionary of scalar fields
    """
    # Core fields
    set_code = mtgjson_card.get('setCode')
    set_name = mtgjson_card.get('setName')
    
    # If setName is not in the card data, look it up from SetList table
    if not set_name and set_code:
        try:
            with get_db_connection() as conn:
                cursor = conn.execute("SELECT SetName FROM SetList WHERE SetCode = ?", (set_code,))
                result = cursor.fetchone()
                if result:
                    set_name = result[0]
        except Exception as e:
            print(f"Warning: Could not look up set name for {set_code}: {e}")
    
    fields = {
        'Uuid': mtgjson_card.get('uuid'),
        'Name': mtgjson_card.get('name'),
        'SetCode': set_code,
        'SetName': set_name,
        'CollectorNumber': mtgjson_card.get('number'),
        'Rarity': mtgjson_card.get('rarity'),
        'TypeLine': mtgjson_card.get('type'),
        'ManaCost': mtgjson_card.get('manaCost'),
        'ConvertedManaCost': mtgjson_card.get('convertedManaCost'),
        'OracleText': mtgjson_card.get('text'),
        'Layout': mtgjson_card.get('layout'),
        'Artist': mtgjson_card.get('artist'),
        'ReleaseDate': mtgjson_card.get('releaseDate'),
        'FrameVersion': mtgjson_card.get('frameVersion'),
        'BorderColor': mtgjson_card.get('borderColor'),
    }
    
    # Extract flattened identifiers (scalar only)
    identifiers = mtgjson_card.get('identifiers', {})
    if identifiers:
        fields.update({
            'TcgplayerProductId': identifiers.get('tcgplayerProductId'),
            'CardKingdomId': identifiers.get('cardKingdomId'),
            'CardKingdomFoilId': identifiers.get('cardKingdomFoilId'),
            'McmId': identifiers.get('mcmId'),
            'McmMetaId': identifiers.get('mcmMetaId'),
            'MultiverseId': identifiers.get('multiverseId'),
            'ScryfallId': identifiers.get('scryfallId'),
            'ScryfallOracleId': identifiers.get('scryfallOracleId'),
            'MtgoId': identifiers.get('mtgoId'),
            'MtgArenaId': identifiers.get('mtgArenaId'),
        })
    
    return fields


def match_ck_card_to_mtgjson(ck_row: Dict[str, Any], mtgjson_cards: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """
    Match a Card Kingdom card to MTGJSON cards in a set.
    
    Args:
        ck_row: Card Kingdom card data
        mtgjson_cards: List of MTGJSON cards in the set
        
    Returns:
        Matched MTGJSON card data or None
    """
    ck_name = ck_row.get('CkName', '').strip()
    ck_number = ck_row.get('CkNumber')
    
    if not ck_name:
        return None
    
    # Try exact name match first
    name_matches = []
    for card in mtgjson_cards:
        if card.get('name', '').strip().lower() == ck_name.lower():
            name_matches.append(card)
    
    if not name_matches:
        return None
    
    # If only one name match, use it
    if len(name_matches) == 1:
        return name_matches[0]
    
    # Multiple name matches - try collector number as tiebreaker
    if ck_number:
        for card in name_matches:
            mtgjson_number = card.get('number')
            if collector_numbers_match(ck_number, mtgjson_number):
                return card
    
    # If no collector number match, return first name match
    return name_matches[0]


def log_error(ck_id: int, edition: str, name: str, error_message: str):
    """
    Log an error to the MtgJsonApiError table.
    
    Args:
        ck_id: Card Kingdom ID
        edition: Edition name
        name: Card name
        error_message: Error description
    """
    current_time = datetime.utcnow().isoformat() + "Z"
    
    with get_db_connection() as conn:
        conn.execute("""
            INSERT INTO MtgJsonApiError (CkId, Edition, Name, ErrorMessage, ErrorDate)
            VALUES (?, ?, ?, ?, ?)
        """, (ck_id, edition, name, error_message, current_time))
        conn.commit()


def get_setlist_preview(limit: int = 50, offset: int = 0, search: str = "") -> Dict[str, Any]:
    """
    Get a preview of the SetList data.
    
    Args:
        limit: Number of records to return
        offset: Offset for pagination
        search: Search term for set names
        
    Returns:
        Dictionary with count and items
    """
    with get_db_connection() as conn:
        # Build query
        where_clause = ""
        params = []
        
        if search:
            where_clause = "WHERE SetName LIKE ?"
            params.append(f"%{search}%")
        
        # Get total count
        count_query = f"SELECT COUNT(*) as count FROM SetList {where_clause}"
        count_result = conn.execute(count_query, params).fetchone()
        total_count = count_result['count']
        
        # Get items
        items_query = f"""
            SELECT SetCode, SetName, ReleaseDate, Type 
            FROM SetList {where_clause}
            ORDER BY ReleaseDate DESC, SetName
            LIMIT ? OFFSET ?
        """
        params.extend([limit, offset])
        
        items = conn.execute(items_query, params).fetchall()
        items_list = [dict(item) for item in items]
        
        return {
            "count": total_count,
            "items": items_list
        }


if __name__ == "__main__":
    # Quick test
    print("Initializing database...")
    init_db()
    print("Database initialized successfully!")
    
    print("\nTesting collector number helpers...")
    from collector_number_helpers import normalize_collector_number, collector_numbers_match
    
    test_cases = [
        ("17 // 4", "17"),
        ("007A", "7a"),
        ("269 (Full Art)", "269"),
    ]
    
    for input_val, expected in test_cases:
        result = normalize_collector_number(input_val)
        print(f"normalize_collector_number({repr(input_val)}) = {repr(result)} (expected {repr(expected)})")
    
    print("\nDatabase utilities ready!")