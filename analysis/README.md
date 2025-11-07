# Analysis Scripts

This folder contains various analysis and validation scripts used during development to understand the MTGJSON data structure and validate approaches.

## Key Discovery Scripts

### `analyze_identifiers_correct.py`
**Purpose**: Comprehensive analysis of MTGJSON AllIdentifiers.json  
**Key Finding**: Discovered 81,792 records with both cardKingdomId and tcgplayerProductId (71% coverage)  
**Impact**: Proved AllIdentifiers.json is the optimal approach for direct ID mapping

### `test_real_match_rate.py`
**Purpose**: Test actual match rates between Card Kingdom buylist and MTGJSON data  
**Findings**: Validated coverage rates and matching strategies

### `quick_match_test.py`
**Purpose**: Quick validation of matching logic  
**Use**: Rapid prototyping and testing of card matching algorithms

## MTGJSON Structure Analysis

### `test_atomic_cards.py` & `test_atomic_cards_v2.py`
**Purpose**: Analyze AtomicCards.json structure  
**Finding**: AtomicCards lacks printing-specific identifiers (only unique cards, not printings)

### `search_tcgplayer_atomic.py`
**Purpose**: Search for TCGPlayer IDs in AtomicCards.json  
**Result**: Confirmed AtomicCards doesn't have the identifiers we need

## Validation & Verification Scripts

### `check_duplicates.py` & `check_duplicates_server.py`
**Purpose**: Analyze duplicate records in Card Kingdom buylist data  
**Result**: Confirmed 141,115 unique records in buylist

### `verify_ck_count.py`
**Purpose**: Verify actual record count in Card Kingdom buylist  
**Result**: Confirmed frontend count of 141,115 records is accurate

### `validate_record_count.py`
**Purpose**: Cross-validate record counts between different sources  
**Use**: Ensure data integrity during import process

### `demo_duplicates.py`
**Purpose**: Demonstrate duplicate detection logic  
**Use**: Testing and validation of deduplication strategies

## Results Summary

- **AllIdentifiers.json**: Best approach with 81,792 direct mappings (71% coverage)
- **Card Kingdom Buylist**: 141,115 unique records confirmed
- **AtomicCards.json**: Not suitable (lacks printing-specific IDs)
- **Set-Level Approach**: Good fallback for unmapped records

## Usage Notes

These scripts were used for research and validation. The main application should implement the hybrid approach:
1. Primary: Direct lookup via AllIdentifiers.json 
2. Fallback: Set-level MTGJSON API calls for unmapped records

Most scripts require the AllIdentifiers.json file to be downloaded to `C:\Users\AiDev\Downloads\AllIdentifiers.json`.