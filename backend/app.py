from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import pandas as pd
import requests
import json
import os
import re
from datetime import datetime
from typing import Dict, List, Any

# Import our database utilities
from db_utils import (
    init_db, load_setlist, map_edition_to_setcode, 
    fetch_mtgjson_set, extract_scalar_fields, match_ck_card_to_mtgjson,
    log_error, get_setlist_preview
)

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize database on startup
init_db()

# Global variable to store the buylist data
buylist_data = None

# Global variable to track enrichment progress
enrichment_status = {
    "state": "idle",  # "idle" | "running" | "error" | "done"
    "recordsProcessed": 0,
    "insertedToMatchTable": 0,
    "errorsLogged": 0,
    "uniqueSetsFetched": 0,
    "startedAt": None,
    "lastUpdate": None,
    "errorMessage": None
}

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "message": "Backend is running"})

@app.route('/api/download-buylist', methods=['POST'])
def download_buylist():
    """Download JSON file from URL and convert to DataFrame"""
    global buylist_data
    
    try:
        data = request.get_json()
        url = data.get('url')
        
        if not url:
            return jsonify({"error": "URL is required"}), 400
        
        # Download JSON from URL
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        # Convert to pandas DataFrame
        json_data = response.json()
        
        # Handle different JSON structures
        if isinstance(json_data, list):
            buylist_data = pd.DataFrame(json_data)
        elif isinstance(json_data, dict):
            # If it's a dict, try to find the main data array
            if 'data' in json_data:
                buylist_data = pd.DataFrame(json_data['data'])
            else:
                # Convert dict to single-row DataFrame
                buylist_data = pd.DataFrame([json_data])
        else:
            return jsonify({"error": "Invalid JSON format"}), 400
        
        return jsonify({
            "message": "Buylist downloaded successfully",
            "rows": len(buylist_data),
            "columns": list(buylist_data.columns),
            "sample_data": buylist_data.head().to_dict('records')
        })
        
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Failed to download data: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"error": f"An error occurred: {str(e)}"}), 500

@app.route('/api/buylist-data', methods=['GET'])
def get_buylist_data():
    """Get the current buylist data"""
    global buylist_data
    
    if buylist_data is None:
        return jsonify({"error": "No buylist data available"}), 404
    
    return jsonify({
        "data": buylist_data.to_dict('records'),
        "rows": len(buylist_data),
        "columns": list(buylist_data.columns)
    })



def load_cardkingdom_buylist():
    """
    Download and normalize Card Kingdom's public buylist JSONP feed.

    Returns:
        pandas.DataFrame with Ck-prefixed column names:
        CkId, CkName, CkEdition, CkRarity, CkPrice, CkQuantity, CkFoil, CkNumber, CkType, CkImage
    """
    # --- Step 1: Download JSONP from Card Kingdom ---
    url = "https://www.cardkingdom.com/json/buylist.jsonp"
    
    # Create a session to maintain cookies
    session = requests.Session()
    
    # Add browser-like headers to avoid 403 errors
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': '*/*',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
        'Referer': 'https://www.cardkingdom.com/',
        'Origin': 'https://www.cardkingdom.com',
        'DNT': '1',
        'Connection': 'keep-alive',
        'Sec-Fetch-Dest': 'script',
        'Sec-Fetch-Mode': 'no-cors',
        'Sec-Fetch-Site': 'same-origin',
        'Cache-Control': 'no-cache',
        'Pragma': 'no-cache'
    }
    
    try:
        # First, visit the main page to get any necessary cookies
        session.get('https://www.cardkingdom.com/', headers={
            'User-Agent': headers['User-Agent'],
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'
        }, timeout=10)
        
        # Then request the JSONP file
        resp = session.get(url, headers=headers, timeout=30)
        resp.raise_for_status()
        
    except Exception as e:
        # If session approach fails, try with simple requests as fallback
        resp = requests.get(url, headers=headers, timeout=30)
        resp.raise_for_status()

    # --- Step 2: Strip JSONP wrapper (remove callback parentheses) ---
    json_str = re.sub(r"^[^(]*\(|\);?$", "", resp.text.strip())

    # --- Step 3: Parse JSON array ---
    raw_data = json.loads(json_str)

    # --- Step 4: Expand short field names to Ck-prefixed names ---
    keymap = {
        "i": "CkId",        # internal CK ID
        "n": "CkName",      # card name
        "e": "CkEdition",   # set/edition name
        "r": "CkRarity",    # rarity code (C/U/R/M/T/L)
        "p": "CkPrice",     # buylist price
        "q": "CkQuantity",  # quantity wanted
        "f": "CkFoil",      # foil flag
        "cn": "CkNumber",   # collector number
        "t": "CkType",      # card type or token flag
        "u": "CkImage"      # image URL
    }

    expanded = [
        {keymap.get(k, k): v for k, v in row.items()}
        for row in raw_data
    ]

    # --- Step 5: Convert to DataFrame ---
    df = pd.DataFrame(expanded)

    # --- Step 6: Data inspection and debugging ---
    print(f"DataFrame shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")
    if not df.empty:
        print("Sample raw data:")
        print(df.head(3).to_dict('records'))
        
        # Check for problematic price data
        if 'CkPrice' in df.columns:
            print(f"Price column type: {df['CkPrice'].dtype}")
            print("Sample price values:")
            print(df['CkPrice'].head(10).tolist())
            
            # Look for concatenated prices
            problematic_prices = df[df['CkPrice'].astype(str).str.len() > 10]['CkPrice']
            if not problematic_prices.empty:
                print("Problematic price values found:")
                print(problematic_prices.head().tolist())

    # --- Step 7: Optional normalization ---
    if "CkFoil" in df.columns:
        df["CkFoil"] = df["CkFoil"].astype(bool)

    if "CkRarity" in df.columns:
        rarity_map = {
            "C": "common", "U": "uncommon", "R": "rare",
            "M": "mythic", "L": "land", "T": "token"
        }
        df["CkRarity"] = df["CkRarity"].map(rarity_map).fillna(df["CkRarity"])

    # Clean up price data if it exists and has issues
    if "CkPrice" in df.columns:
        # Convert price to string first to handle any data type issues
        df["CkPrice"] = df["CkPrice"].astype(str)
        
        # If prices look like concatenated values, try to extract the first valid price
        def clean_price(price_str):
            try:
                # If it's already a clean number, return as float
                return float(price_str)
            except:
                # If it looks like concatenated prices, try to extract first valid price
                if isinstance(price_str, str) and len(price_str) > 10:
                    # Look for patterns like "0.030.030.030.08" - extract first valid decimal
                    import re
                    matches = re.findall(r'\d+\.\d+', price_str)
                    if matches:
                        return float(matches[0])
                # Default to 0 if we can't parse it
                return 0.0
        
        df["CkPrice"] = df["CkPrice"].apply(clean_price)

    return df

@app.route('/api/import-cardkingdom', methods=['POST'])
def import_cardkingdom_buylist():
    """Import Card Kingdom buylist data"""
    global buylist_data
    
    try:
        # Load the Card Kingdom buylist
        df = load_cardkingdom_buylist()
        buylist_data = df
        
        # Get some statistics
        total_rows = len(df)
        sample_data = df.head(10).to_dict('records') if not df.empty else []
        
        # Calculate stats with better error handling
        stats = {}
        stats["total_cards"] = total_rows
        
        try:
            stats["unique_names"] = df['CkName'].nunique() if 'CkName' in df.columns else 0
        except:
            stats["unique_names"] = 0
            
        try:
            stats["unique_editions"] = df['CkEdition'].nunique() if 'CkEdition' in df.columns else 0
        except:
            stats["unique_editions"] = 0
            
        try:
            stats["foil_cards"] = int(df['CkFoil'].sum()) if 'CkFoil' in df.columns else 0
        except:
            stats["foil_cards"] = 0
            
        try:
            if 'CkPrice' in df.columns and not df['CkPrice'].empty:
                # Convert to numeric, replacing any non-numeric values with 0
                numeric_prices = pd.to_numeric(df['CkPrice'], errors='coerce').fillna(0)
                stats["avg_price"] = float(numeric_prices.mean())
            else:
                stats["avg_price"] = 0.0
        except Exception as e:
            print(f"Error calculating average price: {e}")
            stats["avg_price"] = 0.0
        
        return jsonify({
            "message": "Card Kingdom buylist imported successfully",
            "rows": total_rows,
            "columns": list(df.columns),
            "sample_data": sample_data,
            "stats": stats
        })
        
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 403:
            return jsonify({
                "error": "Access forbidden by Card Kingdom. This might be due to:\n"
                        "• Rate limiting - try again in a few minutes\n"
                        "• IP blocking - Card Kingdom may be blocking automated requests\n"
                        "• Changed access policy - they may have restricted API access\n\n"
                        "Alternative: Try using the manual URL import with a different JSON source."
            }), 403
        elif e.response.status_code == 429:
            return jsonify({"error": "Rate limited by Card Kingdom. Please wait a few minutes and try again."}), 429
        else:
            return jsonify({"error": f"HTTP error {e.response.status_code}: {str(e)}"}), 400
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Network error while accessing Card Kingdom: {str(e)}"}), 400
    except json.JSONDecodeError as e:
        return jsonify({"error": f"Failed to parse JSONP data. The response format may have changed: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"error": f"An error occurred during import: {str(e)}"}), 500

@app.route('/api/sample-urls', methods=['GET'])
def get_sample_urls():
    """Get sample URLs for testing"""
    return jsonify({
        "sample_urls": [
            {
                "name": "MTGJSON All Prices",
                "url": "https://mtgjson.com/api/v5/AllPrices.json",
                "description": "Comprehensive MTG price data from MTGJSON"
            },
            {
                "name": "Scryfall Default Cards",
                "url": "https://api.scryfall.com/cards/search?q=*&format=json&page=1",
                "description": "Magic card data from Scryfall API"
            },
            {
                "name": "JSONPlaceholder Posts",
                "url": "https://jsonplaceholder.typicode.com/posts",
                "description": "Sample API with post data"
            },
            {
                "name": "JSONPlaceholder Users",
                "url": "https://jsonplaceholder.typicode.com/users",
                "description": "Sample API with user data"
            }
        ]
    })

# =============================================================================
# MTGJSON SetList and Enrichment Endpoints
# =============================================================================

@app.route('/api/update-setlist', methods=['POST'])
def update_setlist():
    """Download MTGJSON SetList and refresh the SetList table"""
    try:
        data = request.get_json() or {}
        force = data.get('force', False)
        
        result = load_setlist(force=force)
        
        if 'error' in result:
            return jsonify({"error": result['error']}), 502
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"error": f"Failed to update SetList: {str(e)}"}), 500

@app.route('/api/get-setlist', methods=['GET'])
def get_setlist():
    """Return set codes and names (paged)"""
    try:
        # Get query parameters
        search = request.args.get('q', '')
        limit = int(request.args.get('limit', 50))
        offset = int(request.args.get('offset', 0))
        
        # Validate parameters
        limit = min(limit, 200)  # Cap at 200
        offset = max(offset, 0)  # No negative offsets
        
        result = get_setlist_preview(limit=limit, offset=offset, search=search)
        return jsonify(result)
        
    except ValueError as e:
        return jsonify({"error": "Invalid limit or offset parameter"}), 400
    except Exception as e:
        return jsonify({"error": f"Failed to get SetList: {str(e)}"}), 500

@app.route('/api/rebuild-mappings', methods=['POST'])
def rebuild_mappings():
    """Rebuild edition alias mappings by running build_mappings.py"""
    import subprocess
    import sys
    
    try:
        print("🔄 Starting edition mappings rebuild...")
        
        # Run the build_mappings.py script
        result = subprocess.run(
            [sys.executable, 'build_mappings.py'],
            cwd=os.path.dirname(os.path.dirname(__file__)),  # Run from project root
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        if result.returncode == 0:
            # Parse the output to get statistics
            output_lines = result.stdout.strip().split('\n')
            
            # Try to extract statistics from the output
            mappings_created = 0
            for line in output_lines:
                if 'mappings created' in line.lower() or 'aliases created' in line.lower():
                    # Extract number from line
                    import re
                    numbers = re.findall(r'\d+', line)
                    if numbers:
                        mappings_created = int(numbers[0])
                        break
            
            print(f"✅ Edition mappings rebuilt successfully")
            
            return jsonify({
                "message": "Edition mappings rebuilt successfully",
                "mappings_created": mappings_created,
                "output": result.stdout,
                "rebuild_time": datetime.utcnow().isoformat() + "Z"
            })
        else:
            print(f"❌ Edition mappings rebuild failed: {result.stderr}")
            return jsonify({
                "error": f"Failed to rebuild mappings: {result.stderr}",
                "output": result.stdout
            }), 500
            
    except subprocess.TimeoutExpired:
        return jsonify({"error": "Rebuild mappings timed out after 5 minutes"}), 408
    except Exception as e:
        return jsonify({"error": f"Failed to rebuild mappings: {str(e)}"}), 500

@app.route('/api/check-mappings', methods=['GET'])
def check_mappings():
    """Check existing edition alias mappings"""
    try:
        from db_utils import get_db_connection
        
        with get_db_connection() as conn:
            # Count existing mappings
            cursor = conn.execute("SELECT COUNT(*) FROM EditionAlias")
            mapping_count = cursor.fetchone()[0]
            
            # Get sample mappings
            cursor = conn.execute("""
                SELECT AliasName, SetCode 
                FROM EditionAlias 
                ORDER BY AliasName 
                LIMIT 10
            """)
            sample_mappings = [{"alias": row[0], "setCode": row[1]} for row in cursor.fetchall()]
            
            return jsonify({
                "mapping_count": mapping_count,
                "sample_mappings": sample_mappings,
                "has_mappings": mapping_count > 0
            })
            
    except Exception as e:
        return jsonify({"error": f"Failed to check mappings: {str(e)}"}), 500

@app.route('/api/enrich-mtgjson', methods=['POST'])
def enrich_mtgjson():
    """Perform set-level enrichment for CK buylist records"""
    global buylist_data, enrichment_status
    
    if buylist_data is None:
        return jsonify({"error": "No buylist data available. Please import Card Kingdom data first."}), 400
    
    if enrichment_status["state"] == "running":
        return jsonify({"error": "Enrichment already in progress"}), 409
    
    try:
        data = request.get_json() or {}
        limit = data.get('limit', 'ALL')
        dry_run = data.get('dryRun', False)
        
        # Parse limit
        if limit == 'ALL':
            limit_num = len(buylist_data)
        else:
            try:
                limit_num = int(limit)
                limit_num = min(limit_num, len(buylist_data))
            except (ValueError, TypeError):
                return jsonify({"error": "Invalid limit parameter"}), 400
        
        # Initialize status
        enrichment_status.update({
            "state": "running",
            "recordsProcessed": 0,
            "insertedToMatchTable": 0,
            "errorsLogged": 0,
            "uniqueSetsFetched": 0,
            "startedAt": datetime.utcnow().isoformat() + "Z",
            "lastUpdate": datetime.utcnow().isoformat() + "Z",
            "errorMessage": None
        })
        
        # Get subset of data to process
        df_subset = buylist_data.head(limit_num) if limit_num < len(buylist_data) else buylist_data
        
        # Group by edition
        edition_groups = df_subset.groupby('CkEdition')
        unique_editions = list(edition_groups.groups.keys())
        
        preview_records = []
        sets_fetched = set()
        sets_data = {}  # Cache for MTGJSON set data
        
        from db_utils import get_db_connection
        
        with get_db_connection() as conn:
            for edition in unique_editions:
                try:
                    edition_str = str(edition)  # Ensure string type
                    
                    # Map edition to SetCode
                    set_code = map_edition_to_setcode(edition_str)
                    if not set_code:
                        # Log error for unmapped edition
                        edition_group = edition_groups.get_group(edition)
                        for _, ck_row in edition_group.iterrows():
                            ck_id = ck_row.get('CkId', 0)
                            card_name = ck_row.get('CkName', '')
                            log_error(ck_id, edition_str, card_name, f"No SetList mapping for edition '{edition_str}'")
                            enrichment_status["errorsLogged"] += 1
                        continue
                    
                    # Fetch MTGJSON set data (only once per set)
                    if set_code not in sets_fetched:
                        mtgjson_set = fetch_mtgjson_set(set_code)
                        if not mtgjson_set:
                            # Log error for failed set fetch
                            edition_group = edition_groups.get_group(edition)
                            for _, ck_row in edition_group.iterrows():
                                ck_id = ck_row.get('CkId', 0)
                                card_name = ck_row.get('CkName', '')
                                log_error(ck_id, edition_str, card_name, f"Failed to fetch MTGJSON set '{set_code}'")
                                enrichment_status["errorsLogged"] += 1
                            continue
                        
                        sets_fetched.add(set_code)
                        enrichment_status["uniqueSetsFetched"] += 1
                        # Store the cards data for this set
                        sets_data[set_code] = mtgjson_set.get('cards', [])
                    
                    # Get the cards for this set (either just fetched or previously cached)
                    mtgjson_cards = sets_data.get(set_code, [])
                    
                    # Process cards in this edition
                    edition_group = edition_groups.get_group(edition)
                    for _, ck_row in edition_group.iterrows():
                        ck_id = ck_row.get('CkId', 0)
                        card_name = ck_row.get('CkName', '')
                        
                        try:
                            # Skip if already in MatchTable (idempotency)
                            existing = conn.execute(
                                "SELECT CkId FROM MatchTable WHERE CkId = ?", (ck_id,)
                            ).fetchone()
                            
                            if existing:
                                enrichment_status["recordsProcessed"] += 1
                                continue
                            
                            # Match CK card to MTGJSON card
                            matched_card = match_ck_card_to_mtgjson(ck_row.to_dict(), mtgjson_cards)
                            
                            if not matched_card:
                                log_error(ck_id, edition_str, card_name, f"No MTGJSON match found in set '{set_code}'")
                                enrichment_status["errorsLogged"] += 1
                                enrichment_status["recordsProcessed"] += 1
                                continue
                            
                            # Extract scalar fields
                            mtgjson_fields = extract_scalar_fields(matched_card)
                            
                            if not dry_run:
                                # Insert into MatchTable
                                current_time = datetime.utcnow().isoformat() + "Z"
                                
                                conn.execute("""
                                    INSERT OR REPLACE INTO MatchTable (
                                        CkId, CkName, CkEdition, CkRarity, CkPrice, CkQuantity, 
                                        CkFoil, CkNumber, CkType, CkImage,
                                        Uuid, Name, SetCode, SetName, CollectorNumber, Rarity,
                                        TypeLine, ManaCost, ConvertedManaCost, OracleText,
                                        Layout, Artist, ReleaseDate, FrameVersion, BorderColor,
                                        TcgplayerProductId, CardKingdomId, CardKingdomFoilId,
                                        McmId, McmMetaId, MultiverseId, ScryfallId, 
                                        ScryfallOracleId, MtgoId, MtgArenaId,
                                        Source, CreateDate, UpdateDate
                                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                                """, (
                                    ck_id, ck_row.get('CkName'), ck_row.get('CkEdition'), 
                                    ck_row.get('CkRarity'), ck_row.get('CkPrice'), ck_row.get('CkQuantity'),
                                    1 if ck_row.get('CkFoil') else 0, ck_row.get('CkNumber'), 
                                    ck_row.get('CkType'), ck_row.get('CkImage'),
                                    mtgjson_fields.get('Uuid'), mtgjson_fields.get('Name'),
                                    mtgjson_fields.get('SetCode'), mtgjson_fields.get('SetName'),
                                    mtgjson_fields.get('CollectorNumber'), mtgjson_fields.get('Rarity'),
                                    mtgjson_fields.get('TypeLine'), mtgjson_fields.get('ManaCost'),
                                    mtgjson_fields.get('ConvertedManaCost'), mtgjson_fields.get('OracleText'),
                                    mtgjson_fields.get('Layout'), mtgjson_fields.get('Artist'),
                                    mtgjson_fields.get('ReleaseDate'), mtgjson_fields.get('FrameVersion'),
                                    mtgjson_fields.get('BorderColor'), mtgjson_fields.get('TcgplayerProductId'),
                                    mtgjson_fields.get('CardKingdomId'), mtgjson_fields.get('CardKingdomFoilId'),
                                    mtgjson_fields.get('McmId'), mtgjson_fields.get('McmMetaId'),
                                    mtgjson_fields.get('MultiverseId'), mtgjson_fields.get('ScryfallId'),
                                    mtgjson_fields.get('ScryfallOracleId'), mtgjson_fields.get('MtgoId'),
                                    mtgjson_fields.get('MtgArenaId'), 'CK_BUYLIST', current_time, current_time
                                ))
                                
                                enrichment_status["insertedToMatchTable"] += 1
                            
                            # Add to preview (first 20 records)
                            if len(preview_records) < 20:
                                preview_record = {
                                    "CkId": ck_id,
                                    "Name": card_name,
                                    "SetCode": set_code,
                                    "CollectorNumber": mtgjson_fields.get('CollectorNumber'),
                                    "TcgplayerProductId": mtgjson_fields.get('TcgplayerProductId')
                                }
                                preview_records.append(preview_record)
                            
                            enrichment_status["recordsProcessed"] += 1
                            
                        except Exception as e:
                            log_error(ck_id, edition_str, card_name, f"Processing error: {str(e)}")
                            enrichment_status["errorsLogged"] += 1
                            enrichment_status["recordsProcessed"] += 1
                
                except Exception as e:
                    print(f"Error processing edition '{edition}': {e}")
                    enrichment_status["errorsLogged"] += 1
            
            if not dry_run:
                conn.commit()
        
        # Calculate elapsed time
        start_time = datetime.fromisoformat(enrichment_status["startedAt"].replace('Z', '+00:00'))
        end_time = datetime.utcnow().replace(tzinfo=start_time.tzinfo)
        elapsed_seconds = (end_time - start_time).total_seconds()
        
        # Update final status
        enrichment_status.update({
            "state": "done",
            "lastUpdate": datetime.utcnow().isoformat() + "Z"
        })
        
        return jsonify({
            "recordsProcessed": enrichment_status["recordsProcessed"],
            "insertedToMatchTable": enrichment_status["insertedToMatchTable"],
            "errorsLogged": enrichment_status["errorsLogged"],
            "uniqueSetsFetched": enrichment_status["uniqueSetsFetched"],
            "elapsedSeconds": round(elapsed_seconds, 1),
            "preview": preview_records
        })
        
    except Exception as e:
        enrichment_status.update({
            "state": "error",
            "errorMessage": str(e),
            "lastUpdate": datetime.utcnow().isoformat() + "Z"
        })
        return jsonify({"error": f"Enrichment failed: {str(e)}"}), 500

@app.route('/api/enrich-status', methods=['GET'])
def enrich_status():
    """Poll progress during long-running enrichment"""
    return jsonify(enrichment_status)

@app.route('/api/get-unmatched-records', methods=['GET'])
def get_unmatched_records():
    """Get final unmatched records and statistics"""
    global buylist_data
    
    if buylist_data is None:
        return jsonify({"error": "No buylist data available"}), 400
        
    try:
        from db_utils import get_db_connection
        
        # Count total records in MatchTable
        with get_db_connection() as conn:
            cursor = conn.execute("SELECT COUNT(*) FROM MatchTable")
            matched_count = cursor.fetchone()[0]
            
            # Count total errors logged
            cursor = conn.execute("SELECT COUNT(*) FROM MtgJsonApiError")
            total_errors = cursor.fetchone()[0]
        
        # Current buylist_data represents unmatched records
        unmatched_count = len(buylist_data)
        
        # Get sample of unmatched records
        sample_records = buylist_data.head(10).to_dict('records') if not buylist_data.empty else []
        
        # Calculate statistics
        original_count = matched_count + unmatched_count  # Approximate
        match_rate = (matched_count / original_count * 100) if original_count > 0 else 0
        
        return jsonify({
            "unmatched_count": unmatched_count,
            "matched_count": matched_count,
            "total_errors": total_errors,
            "overall_match_rate": round(match_rate, 2),
            "sample_unmatched": sample_records,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        })
        
    except Exception as e:
        return jsonify({"error": f"Failed to get unmatched records: {str(e)}"}), 500

@app.route('/api/export-unmatched', methods=['POST'])
def export_unmatched():
    """Export unmatched records to Excel file for browser download"""
    global buylist_data
    
    if buylist_data is None or buylist_data.empty:
        return jsonify({"error": "No unmatched records to export"}), 400
        
    try:
        import pandas as pd
        from datetime import datetime
        import io
        from flask import send_file
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d-%H%M")
        filename = f"{timestamp} Unmatched Records.xlsx"
        
        # Create Excel file in memory
        output = io.BytesIO()
        buylist_data.to_excel(output, index=False, engine='openpyxl')
        output.seek(0)
        
        # Log summary to database
        from db_utils import get_db_connection
        current_time = datetime.utcnow().isoformat() + "Z"
        
        with get_db_connection() as conn:
            # Log a summary error entry
            conn.execute("""
                INSERT INTO MtgJsonApiError (CkId, Edition, Name, ErrorMessage, ErrorDate)
                VALUES (?, ?, ?, ?, ?)
            """, (
                0,  # Use 0 for summary entries
                "SUMMARY",
                f"Export Summary - {len(buylist_data)} unmatched records",
                f"Downloaded {len(buylist_data)} unmatched records as {filename}",
                current_time
            ))
            conn.commit()
        
        return send_file(
            output,
            as_attachment=True,
            download_name=filename,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        
    except Exception as e:
        return jsonify({"error": f"Failed to export unmatched records: {str(e)}"}), 500

@app.route('/api/log-final-summary', methods=['POST'])
def log_final_summary():
    """Log final processing summary to database"""
    try:
        data = request.get_json() or {}
        
        from db_utils import get_db_connection
        current_time = datetime.utcnow().isoformat() + "Z"
        
        # Get processing statistics
        unmatched_count = data.get('unmatched_count', 0)
        matched_count = data.get('matched_count', 0)
        total_errors = data.get('total_errors', 0)
        match_rate = data.get('match_rate', 0)
        
        with get_db_connection() as conn:
            # Log final summary
            conn.execute("""
                INSERT INTO MtgJsonApiError (CkId, Edition, Name, ErrorMessage, ErrorDate)
                VALUES (?, ?, ?, ?, ?)
            """, (
                0,  # Use 0 for summary entries
                "FINAL_SUMMARY",
                "Processing Pipeline Complete",
                f"Final Results: {matched_count:,} matched ({match_rate:.1f}%), {unmatched_count:,} unmatched, {total_errors:,} errors logged",
                current_time
            ))
            conn.commit()
        
        return jsonify({
            "message": "Final summary logged successfully",
            "log_time": current_time
        })
        
    except Exception as e:
        return jsonify({"error": f"Failed to log final summary: {str(e)}"}), 500

@app.route('/api/export-matches', methods=['POST'])
def export_matches():
    """Export MatchTable (all successfully matched records) to Excel for browser download"""
    try:
        import pandas as pd
        from datetime import datetime
        import io
        from flask import send_file
        from db_utils import get_db_connection
        
        # Get all matched records from database - only specified fields in requested order
        with get_db_connection() as conn:
            query = """
                SELECT TcgplayerProductId, CardKingdomId, Name as 'Card Name', 
                       SetName as 'Set', CollectorNumber as 'Collector #', 
                       MultiverseId, ScryfallId, ScryfallOracleId, McmId, McmMetaId,
                       CkEdition, CkRarity, CkFoil
                FROM MatchTable 
                ORDER BY CkId
            """
            df = pd.read_sql_query(query, conn)
        
        if df.empty:
            return jsonify({"error": "The match list is empty, download aborted. Please process some cards first."}), 400
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d-%H%M")
        filename = f"{timestamp} Matched Records.xlsx"
        
        # Create Excel file in memory
        output = io.BytesIO()
        
        # Export to Excel with simplified format
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            # Main data sheet with only requested columns
            df.to_excel(writer, sheet_name='Matched Records', index=False)
            
            # Simple summary statistics sheet
            summary_data = {
                'Metric': [
                    'Total Matched Records',
                    'Unique Sets',
                    'Average Price',
                    'Total Value',
                    'Common Cards',
                    'Uncommon Cards', 
                    'Rare Cards',
                    'Mythic Cards',
                    'Foil Cards',
                    'Non-Foil Cards'
                ],
                'Value': [
                    len(df),
                    df['Set'].nunique() if 'Set' in df.columns else 0,
                    f"${df['CkPrice'].mean():.2f}" if 'CkPrice' in df.columns else 'N/A',
                    f"${df['CkPrice'].sum():.2f}" if 'CkPrice' in df.columns else 'N/A',
                    len(df[df['CkRarity'] == 'common']) if 'CkRarity' in df.columns else 0,
                    len(df[df['CkRarity'] == 'uncommon']) if 'CkRarity' in df.columns else 0,
                    len(df[df['CkRarity'] == 'rare']) if 'CkRarity' in df.columns else 0,
                    len(df[df['CkRarity'] == 'mythic']) if 'CkRarity' in df.columns else 0,
                    len(df[df['CkFoil'] == 1]) if 'CkFoil' in df.columns else 0,
                    len(df[df['CkFoil'] == 0]) if 'CkFoil' in df.columns else 0
                ]
            }
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
        
        # Prepare file for download
        output.seek(0)
        
        return send_file(
            output,
            as_attachment=True,
            download_name=filename,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        
    except Exception as e:
        return jsonify({"error": f"Failed to export matched records: {str(e)}"}), 500

@app.route('/api/clear-match-table', methods=['POST'])
def clear_match_table():
    """Clear all records from the MatchTable"""
    try:
        from db_utils import get_db_connection
        from datetime import datetime
        
        with get_db_connection() as conn:
            # Get count before clearing
            count_result = conn.execute("SELECT COUNT(*) FROM MatchTable").fetchone()
            deleted_count = count_result[0] if count_result else 0
            
            # Clear the MatchTable
            conn.execute("DELETE FROM MatchTable")
            conn.commit()
            
            # Log the clear operation
            current_time = datetime.utcnow().isoformat() + "Z"
            conn.execute("""
                INSERT INTO MtgJsonApiError (CkId, Edition, Name, ErrorMessage, ErrorDate)
                VALUES (?, ?, ?, ?, ?)
            """, (
                0,  # Use 0 for summary entries
                "SYSTEM",
                "MatchTable Cleared",
                f"Cleared {deleted_count} records from MatchTable",
                current_time
            ))
            conn.commit()
        
        return jsonify({
            "message": "MatchTable cleared successfully",
            "deleted_count": deleted_count,
            "clear_time": datetime.utcnow().isoformat() + "Z"
        })
        
    except Exception as e:
        return jsonify({"error": f"Failed to clear MatchTable: {str(e)}"}), 500

@app.route('/api/process-buylist', methods=['POST'])
def process_buylist():
    """Clean buylist data by removing zero quantity items and duplicate records"""
    global buylist_data
    
    if buylist_data is None:
        return jsonify({"error": "No buylist data available. Please import data first."}), 400
    
    try:
        # Get request parameters
        data = request.get_json() or {}
        remove_zero_quantity = data.get('remove_zero_quantity', True)  # Default to True
        
        initial_count = len(buylist_data)
        
        # Step 1: Optionally remove rows with quantity=0
        qty_zero_count = 0
        if remove_zero_quantity:
            qty_zero_mask = buylist_data['CkQuantity'] == 0
            qty_zero_count = qty_zero_mask.sum()
            buylist_data = buylist_data[~qty_zero_mask]
        else:
            # Count zero quantity items but don't remove them
            qty_zero_count = (buylist_data['CkQuantity'] == 0).sum()
        
        after_qty_filter_count = len(buylist_data)
        
        # Step 2: Remove rows already in MatchTable (check against CkId)
        from db_utils import get_db_connection
        
        existing_ids = []
        with get_db_connection() as conn:
            # Get all CkIds that already exist in MatchTable
            existing_records = conn.execute(
                "SELECT CkId FROM MatchTable"
            ).fetchall()
            existing_ids = [row[0] for row in existing_records]
        
        # Filter out existing records
        if existing_ids:
            existing_mask = buylist_data['CkId'].isin(existing_ids)
            existing_count = existing_mask.sum()
            buylist_data = buylist_data[~existing_mask]
        else:
            existing_count = 0
        
        final_count = len(buylist_data)
        
        # Prepare statistics
        stats = {
            "initial_records": initial_count,
            "deleted_qty_zero": int(qty_zero_count),
            "deleted_existing": int(existing_count),
            "remaining_records": final_count,
            "processing_status": "complete"
        }
        
        # Get sample data for preview
        sample_data = buylist_data.head(10).to_dict('records') if not buylist_data.empty else []
        
        return jsonify({
            "message": "Buylist processing completed successfully",
            "stats": stats,
            "sample_data": sample_data
        })
        
    except Exception as e:
        return jsonify({"error": f"Failed to process buylist: {str(e)}"}), 500

# Global variable to store AllIdentifiers data
all_identifiers_data = None

@app.route('/api/load-all-identifiers', methods=['POST'])
def load_all_identifiers():
    """Load MTGJSON AllIdentifiers.json for direct ID matching"""
    import os
    import json
    from datetime import datetime, timedelta
    
    global all_identifiers_data
    
    try:        
        # Define cache file paths
        cache_dir = os.path.join(os.path.dirname(__file__), 'cache')
        os.makedirs(cache_dir, exist_ok=True)
        raw_cache_file = os.path.join(cache_dir, 'AllIdentifiers.json')
        processed_cache_file = os.path.join(cache_dir, 'AllIdentifiers_processed.json')
        
        # Check if we have a processed cache file (much smaller, faster to load)
        if os.path.exists(processed_cache_file):
            file_age = datetime.now() - datetime.fromtimestamp(os.path.getmtime(processed_cache_file))
            if file_age < timedelta(hours=24):
                print(f"📁 Loading processed AllIdentifiers cache (age: {file_age})")
                with open(processed_cache_file, 'r', encoding='utf-8') as f:
                    processed_data = json.load(f)
                all_identifiers_data = pd.DataFrame(processed_data['records'])
                
                print(f"✅ Loaded from processed cache: {len(all_identifiers_data):,} Card Kingdom records")
                
                # Return stats immediately
                stats = processed_data['stats']
                
                # Convert sample data and handle NaN values
                if not all_identifiers_data.empty:
                    sample_df = all_identifiers_data.head(3).fillna('')  # Replace NaN with empty string
                    sample_data = sample_df.to_dict('records')
                else:
                    sample_data = []
                
                # Store for Step 4 processing
                app.config['all_identifiers_data'] = all_identifiers_data
                
                return jsonify({
                    "message": "AllIdentifiers data loaded from processed cache",
                    "stats": stats,
                    "sample_data": sample_data
                })
        
        # If no processed cache, we need to download and process
        print("🔄 No processed cache found, downloading and processing AllIdentifiers...")
        
        # Check for raw cache
        download_needed = True
        if os.path.exists(raw_cache_file) and os.path.getsize(raw_cache_file) > 0:
            file_age = datetime.now() - datetime.fromtimestamp(os.path.getmtime(raw_cache_file))
            if file_age < timedelta(hours=24):
                print(f"📁 Using raw cache file (age: {file_age})")
                download_needed = False
        
        # Download if needed
        if download_needed:
            print("⬇️ Downloading AllIdentifiers.json (527MB) - this may take a few minutes...")
            url = "https://mtgjson.com/api/v5/AllIdentifiers.json"
            
            # Use streaming download for large file
            response = requests.get(url, stream=True, timeout=600)  # 10 minute timeout
            response.raise_for_status()
            
            print("💾 Saving raw file to cache...")
            with open(raw_cache_file, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            print(f"✅ Download complete: {os.path.getsize(raw_cache_file):,} bytes")
        
        # Process the raw file to extract only Card Kingdom data
        print("� Processing raw file to extract Card Kingdom data...")
        with open(raw_cache_file, 'r', encoding='utf-8') as f:
            identifiers_json = json.load(f)
        
        # Ultra-optimized processing - only Card Kingdom relevant data
        if isinstance(identifiers_json, dict) and 'data' in identifiers_json:
            records = []
            count = 0
            total_count = len(identifiers_json['data'])
            
            print(f"Processing {total_count:,} records to find Card Kingdom IDs...")
            
            for uuid, card_data in identifiers_json['data'].items():
                identifiers = card_data.get('identifiers', {})
                
                # Only keep cards with Card Kingdom IDs
                ck_id = identifiers.get('cardKingdomId')
                ck_foil_id = identifiers.get('cardKingdomFoilId')
                
                if ck_id or ck_foil_id:
                    record = {
                        'uuid': uuid,
                        'name': card_data.get('name'),
                        'setCode': card_data.get('setCode'),
                        'number': card_data.get('number')
                    }
                    
                    if ck_id:
                        record['cardKingdomId'] = ck_id
                    if ck_foil_id:
                        record['cardKingdomFoilId'] = ck_foil_id
                    
                    records.append(record)
                
                count += 1
                if count % 25000 == 0:
                    percentage = (count / total_count) * 100
                    print(f"  Progress: {count:,}/{total_count:,} ({percentage:.1f}%) - found {len(records):,} Card Kingdom records")
            
            print(f"✅ Processing complete: {len(records):,} Card Kingdom records found")
            
            # Create DataFrame
            all_identifiers_data = pd.DataFrame(records)
            
            # Calculate statistics
            ck_id_count = 0
            ck_foil_id_count = 0
            if 'cardKingdomId' in all_identifiers_data.columns:
                ck_id_count = all_identifiers_data['cardKingdomId'].notna().sum()
            if 'cardKingdomFoilId' in all_identifiers_data.columns:
                ck_foil_id_count = all_identifiers_data['cardKingdomFoilId'].notna().sum()
            
            # Save processed cache for future use
            processed_data = {
                'records': records,
                'stats': {
                    "total_records": len(all_identifiers_data),
                    "cardkingdom_ids": int(ck_id_count),
                    "cardkingdom_foil_ids": int(ck_foil_id_count),
                    "columns": len(all_identifiers_data.columns),
                    "load_status": "success",
                    "processed_from_cache": download_needed
                },
                'created_at': datetime.now().isoformat()
            }
            
            print("💾 Saving processed cache for future use...")
            with open(processed_cache_file, 'w', encoding='utf-8') as f:
                json.dump(processed_data, f)
            
            # Store for Step 4 processing
            app.config['all_identifiers_data'] = all_identifiers_data
            
            # Get sample data and handle NaN values
            if not all_identifiers_data.empty:
                sample_df = all_identifiers_data.head(3).fillna('')  # Replace NaN with empty string
                sample_data = sample_df.to_dict('records')
            else:
                sample_data = []
            
            print(f"✅ AllIdentifiers loaded: {len(all_identifiers_data):,} records, {ck_id_count:,} cardKingdomId, {ck_foil_id_count:,} cardKingdomFoilId")
            
            return jsonify({
                "message": "AllIdentifiers data processed and loaded successfully",
                "stats": processed_data['stats'],
                "sample_data": sample_data
            })
        else:
            return jsonify({"error": "Invalid AllIdentifiers JSON structure"}), 502
            
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Failed to download AllIdentifiers: {str(e)}"}), 502
    except json.JSONDecodeError as e:
        return jsonify({"error": f"Failed to parse AllIdentifiers JSON: {str(e)}"}), 502
    except Exception as e:
        return jsonify({"error": f"Failed to load AllIdentifiers: {str(e)}"}), 500

@app.route('/api/test-allidentifiers-processing', methods=['POST'])
def test_allidentifiers_processing():
    """Test endpoint for AllIdentifiers processing with small test data"""
    import json
    
    try:
        # Get test data from request
        test_data = request.get_json()
        
        if not test_data or 'data' not in test_data:
            return jsonify({"error": "Invalid test data structure"}), 400
        
        print(f"🧪 Testing AllIdentifiers processing with {len(test_data['data'])} test records...")
        
        # Apply the same processing logic as the real endpoint
        records = []
        count = 0
        
        for uuid, card_data in test_data['data'].items():
            identifiers = card_data.get('identifiers', {})
            
            # Only process cards that have Card Kingdom IDs
            ck_id = identifiers.get('cardKingdomId')
            ck_foil_id = identifiers.get('cardKingdomFoilId')
            
            if ck_id or ck_foil_id:
                # Absolute minimum record - just what we need for matching
                record = {
                    'uuid': uuid,
                    'name': card_data.get('name'),
                    'setCode': card_data.get('setCode'),
                    'number': card_data.get('number')
                }
                
                # Add only the Card Kingdom identifiers
                if ck_id:
                    record['cardKingdomId'] = ck_id
                if ck_foil_id:
                    record['cardKingdomFoilId'] = ck_foil_id
                
                records.append(record)
            
            count += 1
        
        print(f"🧪 Processed {count} test records, found {len(records)} with Card Kingdom IDs")
        
        # Create test DataFrame
        import pandas as pd
        test_df = pd.DataFrame(records)
        
        # Prepare response
        stats = {
            "total_records": len(records),
            "cardkingdom_ids": sum(1 for r in records if 'cardKingdomId' in r),
            "cardkingdom_foil_ids": sum(1 for r in records if 'cardKingdomFoilId' in r),
            "columns": len(test_df.columns) if not test_df.empty else 0,
            "test_mode": True
        }
        
        sample_data = records[:3] if records else []
        
        return jsonify({
            "message": "Test processing completed successfully",
            "stats": stats,
            "sample_data": sample_data
        })
        
    except Exception as e:
        print(f"🧪 Test processing error: {str(e)}")
        return jsonify({"error": f"Test processing failed: {str(e)}"}), 500

@app.route('/api/process-identifiers', methods=['POST'])
def process_identifiers():
    """Process MTGJSON AllIdentifiers - Direct ID matching for maximum efficiency"""
    global buylist_data, all_identifiers_data
    
    if buylist_data is None:
        return jsonify({"error": "No buylist data available. Please import and process buylist first."}), 400
    
    if all_identifiers_data is None:
        return jsonify({"error": "No AllIdentifiers data available. Please load AllIdentifiers first."}), 400
    
    try:
        initial_count = len(buylist_data)
        
        # Add SetCode column to buylist_data (initially null)
        if 'SetCode' not in buylist_data.columns:
            buylist_data['SetCode'] = None
        
        # Prepare tracking variables
        matched_records = []
        matched_ids = []
        processing_errors = []
        
        from db_utils import get_db_connection
        current_time = datetime.utcnow().isoformat() + "Z"
        
        # Create lookup dictionary for faster matching - use BOTH cardKingdomId AND cardKingdomFoilId
        ck_id_lookup = {}
        regular_ids_added = 0
        foil_ids_added = 0
        
        # Process both regular and foil Card Kingdom IDs
        for idx, row in all_identifiers_data.iterrows():
            row_dict = row.to_dict()
            
            # Add regular cardKingdomId if present
            regular_ck_id = row.get('cardKingdomId')
            if pd.notna(regular_ck_id):
                # Convert to string to match CkId format
                ck_id_str = str(int(float(regular_ck_id)))
                ck_id_lookup[ck_id_str] = row_dict
                regular_ids_added += 1
            
            # Add foil cardKingdomFoilId if present  
            foil_ck_id = row.get('cardKingdomFoilId')
            if pd.notna(foil_ck_id):
                # Convert to string to match CkId format
                foil_id_str = str(int(float(foil_ck_id)))
                ck_id_lookup[foil_id_str] = row_dict
                foil_ids_added += 1
        
        print(f"Created lookup with {regular_ids_added:,} regular IDs and {foil_ids_added:,} foil IDs")
        print(f"Total lookup entries: {len(ck_id_lookup):,}")
        
        if len(ck_id_lookup) == 0:
            print("No Card Kingdom IDs found in AllIdentifiers data")
            print(f"Available columns: {list(all_identifiers_data.columns)}")
            return jsonify({"error": "No Card Kingdom IDs found in AllIdentifiers data"}), 400
        
        with get_db_connection() as conn:
            # Convert DataFrame to list for easier processing and index tracking
            rows_to_process = []
            for idx, ck_row in buylist_data.iterrows():
                rows_to_process.append((idx, ck_row))
            
            # Process each record
            for row_idx, ck_row in rows_to_process:
                ck_id = str(ck_row.get('CkId', ''))
                card_name = ck_row.get('CkName', '')
                
                try:
                    # Skip if already in MatchTable (idempotency)
                    existing = conn.execute(
                        "SELECT CkId FROM MatchTable WHERE CkId = ?", (ck_id,)
                    ).fetchone()
                    
                    if existing:
                        continue
                    
                    # Try to find match in AllIdentifiers
                    if ck_id in ck_id_lookup:
                        identifiers_row = ck_id_lookup[ck_id]
                        
                        # Extract MTGJSON data from AllIdentifiers
                        set_code = identifiers_row.get('setCode')
                        
                        # Look up set name from SetList table
                        set_name = None
                        if set_code:
                            set_cursor = conn.execute("SELECT SetName FROM SetList WHERE SetCode = ?", (set_code,))
                            set_result = set_cursor.fetchone()
                            if set_result:
                                set_name = set_result[0]
                        
                        mtgjson_fields = {
                            'Uuid': identifiers_row.get('uuid'),
                            'Name': identifiers_row.get('name'),
                            'SetCode': set_code,
                            'SetName': set_name,
                            'CollectorNumber': identifiers_row.get('number'),
                            'Rarity': identifiers_row.get('rarity'),
                            'TypeLine': identifiers_row.get('type'),
                            'ManaCost': identifiers_row.get('manaCost'),
                            'ConvertedManaCost': identifiers_row.get('convertedManaCost'),
                            'OracleText': identifiers_row.get('text'),
                            'Layout': identifiers_row.get('layout'),
                            'Artist': identifiers_row.get('artist'),
                            'ReleaseDate': identifiers_row.get('releaseDate'),
                            'FrameVersion': identifiers_row.get('frameVersion'),
                            'BorderColor': identifiers_row.get('borderColor'),
                            'TcgplayerProductId': identifiers_row.get('tcgplayerProductId'),
                            'CardKingdomId': identifiers_row.get('cardKingdomId'),
                            'CardKingdomFoilId': identifiers_row.get('cardKingdomFoilId'),
                            'McmId': identifiers_row.get('mcmId'),
                            'McmMetaId': identifiers_row.get('mcmMetaId'),
                            'MultiverseId': identifiers_row.get('multiverseId'),
                            'ScryfallId': identifiers_row.get('scryfallId'),
                            'ScryfallOracleId': identifiers_row.get('scryfallOracleId'),
                            'MtgoId': identifiers_row.get('mtgoId'),
                            'MtgArenaId': identifiers_row.get('mtgArenaId')
                        }
                        
                        # Insert into MatchTable
                        conn.execute("""
                            INSERT OR REPLACE INTO MatchTable (
                                CkId, CkName, CkEdition, CkRarity, CkPrice, CkQuantity, 
                                CkFoil, CkNumber, CkType, CkImage,
                                Uuid, Name, SetCode, SetName, CollectorNumber, Rarity,
                                TypeLine, ManaCost, ConvertedManaCost, OracleText,
                                Layout, Artist, ReleaseDate, FrameVersion, BorderColor,
                                TcgplayerProductId, CardKingdomId, CardKingdomFoilId,
                                McmId, McmMetaId, MultiverseId, ScryfallId, 
                                ScryfallOracleId, MtgoId, MtgArenaId,
                                Source, CreateDate, UpdateDate
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            ck_id, ck_row.get('CkName'), ck_row.get('CkEdition'), 
                            ck_row.get('CkRarity'), ck_row.get('CkPrice'), ck_row.get('CkQuantity'),
                            1 if ck_row.get('CkFoil') else 0, ck_row.get('CkNumber'), 
                            ck_row.get('CkType'), ck_row.get('CkImage'),
                            mtgjson_fields.get('Uuid'), mtgjson_fields.get('Name'),
                            mtgjson_fields.get('SetCode'), mtgjson_fields.get('SetName'),
                            mtgjson_fields.get('CollectorNumber'), mtgjson_fields.get('Rarity'),
                            mtgjson_fields.get('TypeLine'), mtgjson_fields.get('ManaCost'),
                            mtgjson_fields.get('ConvertedManaCost'), mtgjson_fields.get('OracleText'),
                            mtgjson_fields.get('Layout'), mtgjson_fields.get('Artist'),
                            mtgjson_fields.get('ReleaseDate'), mtgjson_fields.get('FrameVersion'),
                            mtgjson_fields.get('BorderColor'), mtgjson_fields.get('TcgplayerProductId'),
                            mtgjson_fields.get('CardKingdomId'), mtgjson_fields.get('CardKingdomFoilId'),
                            mtgjson_fields.get('McmId'), mtgjson_fields.get('McmMetaId'),
                            mtgjson_fields.get('MultiverseId'), mtgjson_fields.get('ScryfallId'),
                            mtgjson_fields.get('ScryfallOracleId'), mtgjson_fields.get('MtgoId'),
                            mtgjson_fields.get('MtgArenaId'), 'ALLIDENTIFIERS', current_time, current_time
                        ))
                        
                        # Track matched record for removal from work queue
                        matched_ids.append(row_idx)
                        
                        # Add to preview data (first 20 matches)
                        if len(matched_records) < 20:
                            uuid_preview = None
                            uuid_val = mtgjson_fields.get('Uuid')
                            if uuid_val and isinstance(uuid_val, str) and len(uuid_val) > 8:
                                uuid_preview = uuid_val[:8] + "..."
                            elif uuid_val:
                                uuid_preview = str(uuid_val)
                                
                            matched_records.append({
                                "CkId": ck_id,
                                "Name": card_name,
                                "SetCode": mtgjson_fields.get('SetCode'),
                                "CollectorNumber": mtgjson_fields.get('CollectorNumber'),
                                "Uuid": uuid_preview
                            })
                    
                except Exception as e:
                    processing_errors.append({
                        "CkId": ck_id,
                        "Name": card_name,
                        "Error": str(e)
                    })
                    print(f"Error processing CkId {ck_id}: {e}")
            
            # Commit all changes
            conn.commit()
        
        # Remove matched records from work queue
        if matched_ids:
            buylist_data = buylist_data.drop(matched_ids).reset_index(drop=True)
        
        final_count = len(buylist_data)
        matched_count = len(matched_ids)
        error_count = len(processing_errors)
        
        # Calculate statistics
        stats = {
            "initial_records": initial_count,
            "direct_matches": matched_count,
            "processing_errors": error_count,
            "remaining_in_queue": final_count,
            "match_rate_percent": round((matched_count / initial_count * 100), 1) if initial_count > 0 else 0,
            "processing_status": "complete"
        }
        
        return jsonify({
            "message": "AllIdentifiers processing completed successfully",
            "stats": stats,
            "sample_matches": matched_records,
            "processing_errors": processing_errors[:10] if processing_errors else []  # First 10 errors
        })
        
    except Exception as e:
        return jsonify({"error": f"Failed to process AllIdentifiers: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)