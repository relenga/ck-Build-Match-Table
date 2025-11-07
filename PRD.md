# Product Requirements Document (PRD)

## MTG Buylist Data Processing Application

### Project Overview

A full-stack web application that imports Magic: The Gathering (MTG) buylist data from Card Kingdom and enhances it with additional information from external APIs for comprehensive card analysis and processing.

---

## 1. Core Functionality

### 1.1 Data Import & Processing

**Primary Goal**: Import and process MTG buylist data for analysis and enhancement

#### Features:

- **Card Kingdom Integration**: Direct import from Card Kingdom's JSONP buylist API

- **Generic JSON Import**: Support for importing JSON data from any URL

- **Data Normalization**: Automatic conversion of abbreviated field names to human-readable format

- **Data Validation**: Syntax checking and error handling for malformed data

#### Data Fields (Card Kingdom):

- `CkId`: Internal Card Kingdom ID

- `CkName`: Card name

- `CkEdition`: Set/edition name

- `CkRarity`: Card rarity (Common, Uncommon, Rare, Mythic, Land, Token)

- `CkPrice`: Buylist price

- `CkQuantity`: Quantity wanted by Card Kingdom

- `CkFoil`: Foil status (boolean)

- `CkNumber`: Collector number (if available)

- `CkType`: Card type or token designation (if available)

- `CkImage`: Image URL

### 1.2 Sequential Data Enhancement Pipeline

**Goal**: Enrich buylist data systematically through an 8-step sequential processing workflow

#### Processing Strategy:

The application uses a "work queue" approach where the DataFrame represents remaining work to be done. Each step processes cards and removes successfully matched ones from the queue.

#### 8-Step Processing Workflow:

**Step 1: Import Buy List Data**

- Import Card Kingdom buylist.jsonp to DataFrame (buylist_data) with normalized field names
- Provide load statistics (rows, errors) and sample data preview
- Enable next step upon successful completion

**Step 2: Process Buy List**  

- Remove rows with quantity=0 (not needed for processing)
- Remove rows already existing in MatchTable (avoid duplicate processing)
- Provide processing statistics and sample data preview

**Step 3: Import All Identifiers Data**

- Load MTGJSON AllIdentifiers.json for direct ID matching
- Provide load statistics and enable processing step

**Step 4: Process MTGJSON All Identifiers**

- Add SetCode column to buylist_data (initially null)
- Direct match CkId → cardKingdomId from AllIdentifiers
- Write matches to MatchTable, remove from work queue
- Expected to handle ~60% of cards via direct matching

**Step 5: Import SetList Data**

- Import MTGJSON SetList.json and populate SetList table
- Establish edition → SetCode mapping foundation

**Step 6: Populate/Rebuild Edition Mappings**

- Check existing EditionAlias table data
- Option to rebuild mappings or use existing ones
- Run build_mappings.py script for comprehensive edition aliases

**Step 7: Set-Level Processing**

- Group remaining cards by CkEdition for efficient batch processing
- Map editions to SetCodes, download MTGJSON set data once per edition
- Match cards by name and collector number within each set
- Expected to handle ~35% of remaining cards

**Step 8: Unmatched Records Management**

- Display final unmatched cards (~5% expected)
- Log error summary to database
- Optional Excel export with timestamped filename

### 1.3 MTGJSON SetList Integration (New)

**Primary Goal:**  
Establish a local persistent reference table (`SetList`) to deterministically map Card Kingdom `edition` strings to official MTGJSON set codes, enabling efficient set-level API calls.

#### Features:

- **SetList Creation (SQLite table)** with fields:
  
  - `SetCode` (TEXT, PK)
  
  - `SetName` (TEXT, NOT NULL)
  
  - `ReleaseDate` (TEXT, `YYYY-MM-DD`)
  
  - `Type` (TEXT)
  
  - `IsActive` (INTEGER, 0/1, default 1)
  
  - `CreateDate` (TEXT, ISO-8601)
  
  - `UpdateDate` (TEXT, ISO-8601)

- **Automated Loading** from `https://api.mtgjson.com/v5/SetList.json`
  
  - Insert new sets; upsert changed fields
  
  - Persist last load timestamp

- **Deterministic Mapping** only (no fuzzy matching)
  
  - Exact match on `SetName`
  
  - Future: curated `EditionAlias` table for known CK naming variants

### 1.4 Detailed Sequential Processing Steps

Each step is implemented as a collapsible UI component with progressive enablement - only the current step is enabled, with all subsequent steps grayed out until completion.

#### Step 1: Import Buy List Data

- **Purpose**: Load Card Kingdom buylist data into application
- **Process**: Import ckbuylist.jsonp to DataFrame (buylist_data) with normalized field names
- **Output**: Statistics (rows loaded, errors), sample data preview (10 records)
- **Next**: Enable 'Process Buy List' component/button

#### Step 2: Process Buy List

- **Purpose**: Clean and filter buylist data for processing
- **Process**: 
  - Remove rows with quantity=0 (not purchasable)
  - Remove rows already in MatchTable (avoid duplicates)
- **Output**: Statistics (rows deleted for qty=0, existing records, remaining), sample data
- **Next**: Enable 'Load All Identifiers' component/button

#### Step 3: Import All Identifiers Data

- **Purpose**: Load MTGJSON AllIdentifiers for direct matching capability  
- **Process**: Download and load AllIdentifiers.json to DataFrame
- **Output**: Load statistics (rows, errors)
- **Next**: Enable 'Process MTGJSON All Identifiers' component/button

#### Step 4: Process MTGJSON All Identifiers

- **Purpose**: Direct ID matching for maximum efficiency (handles ~60% of cards)
- **Process**:
  - Add SetCode column to buylist_data (initially null)
  - Match CkId against AllIdentifiers.cardKingdomId
  - Write matches to MatchTable with enriched data
  - Remove matched rows from buylist_data work queue
- **Output**: Processing statistics, sample matched data
- **Next**: Enable 'Import SetList Data' component/button

#### Step 5: Import SetList Data

- **Purpose**: Establish edition mapping foundation
- **Process**: Download SetList.json, populate SetList table
- **Output**: Load statistics, sample SetList data  
- **Next**: Enable 'Edition Mappings' component/button (with "Use Existing" or "Rebuild" options)

#### Step 6: Populate/Rebuild Edition Mappings

- **Purpose**: Create comprehensive edition name → SetCode mappings
- **Process**:
  - Check EditionAlias table for existing data
  - If empty OR user selects "Rebuild": clear table, run build_mappings.py
  - If populated AND user selects "Use Existing": skip rebuild
- **Output**: Statistics (aliases created/verified, processing time)
- **Next**: Enable 'Set-Level Processing' component/button

#### Step 7: Set-Level Processing

- **Purpose**: Batch process remaining cards by edition (handles ~35% of remaining)
- **Process**:
  - Group buylist_data by CkEdition, sort by card count (descending)
  - For each edition: map to SetCode, download MTGJSON set data once
  - Match cards by name and collector number within set
  - Write matches to MatchTable, remove from buylist_data
- **Features**: Progress indicators, pause/resume capability, real-time statistics
- **Output**: Processing statistics (editions processed, API calls, matches, time)
- **Next**: Enable 'Unmatched Records' component/button

#### Step 8: Final Processing Summary & Export

- **Purpose**: Handle final results and provide comprehensive export options
- **Process**:
  - Display final processing statistics (matched/unmatched counts, overall match rate)
  - Provide export options for both matched and unmatched records
  - Log error summary to MtgJsonApiError table
  - Optional pipeline completion marking
- **Export Options**:
  - **Export Matched Records**: Multi-sheet Excel file with all successfully matched cards
    - Summary sheet with statistics (total records, unique sets, price analytics, rarity breakdown)
    - Matched Records sheet with complete Card Kingdom + MTGJSON data
  - **Export Unmatched Records**: Excel file with cards that couldn't be matched for manual review
- **Output**: 
  - Final processing statistics and match rate
  - Excel files: "YYYY-MM-DD-HHMM Matched Records.xlsx" and "YYYY-MM-DD-HHMM Unmatched Records.xlsx"
  - Error log entry with timestamp
  - Pipeline completion status

---

## 2. User Interface

### 2.1 Data Import Interface

**Location**: Download Tab

#### Features:

- **Card Kingdom Quick Import**: One-click import from Card Kingdom buylist

- **Custom URL Import**: Input field for importing JSON from any URL

- **Sample URL Dropdown**: Pre-configured URLs for testing and alternative data sources

- **Import Status**: Real-time feedback on import progress and results

- **Error Display**: Clear error messages with troubleshooting suggestions

### 2.2 Data Processing Interface

**Location**: Process Tab

#### Features:

- **8-Step Sequential Processing**: Collapsible sections with progressive enablement

- **Real-time Progress Tracking**: Progress bars, counters, and time estimates

- **Pause/Resume Capability**: For long-running operations

- **Statistics Display**: Comprehensive metrics at each processing step

- **Sample Data Preview**: 10-record previews after each step completion

### 2.3 Data Viewing Interface

**Location**: Data Viewer Component

#### Features:

- **Tabular Display**: Clean, sortable table view of all data

- **Pagination**: Handle large datasets efficiently (50 rows per page)

- **Search Functionality**: Real-time search across all columns

- **Column Sorting**: Sort by any column (ascending/descending)

- **Data Export**: Download processed data (planned)

- **Responsive Design**: Works on desktop and mobile devices

### 2.4 Sequential Processing Interface

**Location:** Process Tab → *Multi-Step Enrichment Pipeline*

#### Features:

- **8 Collapsible Steps**: Each step unlocks the next upon completion with auto-collapse behavior

- **Progressive UI Focus**: Completed steps auto-collapse immediately, next step auto-expands

- **Work Queue Management**: Visual indicator of remaining cards to process

- **Progress Indicators**: Real-time processing status with estimated completion times

- **Statistics Dashboard**: Comprehensive metrics for each step (matches, errors, processing time)

- **Sample Data Display**: 10-record previews for validation at each step

- **Pause/Resume Controls**: For steps involving large datasets or API calls

- **Error Management**: Detailed error logging with timestamped export files

- **Export Interface**: Dual export buttons with individual loading states
  
  - Export Matched Records (primary action)
  - Export Unmatched Records (secondary action)

- **User Guidance**: Contextual help text explaining button functions and file locations

- **Number Formatting**: All statistics display with thousands separators for readability

---

## 3. Technical Architecture

### 3.1 Frontend (React + Material-UI)

- **Component Structure**: Modular tab-based interface

- **State Management**: React hooks (or lightweight context as needed)

- **API Communication**: Axios for HTTP requests to backend

- **UI Framework**: Material-UI for consistent, professional design

### 3.2 Backend (Python Flask)

- **REST API**: RESTful endpoints for all operations

- **Data Processing**: Pandas for DataFrame operations

- **HTTP Client**: Requests library with session + basic retry

- **CORS Support**: Enabled

- **LangFlow Integration**: Enrichment controller callable from custom component

- **Caching System**: Multi-level file-based caching for API optimization

### 3.3 Data Flow

1. **Import**: User initiates CK buylist import

2. **Processing**: Backend fetches, validates, normalizes to DataFrame (in-memory)

3. **SetList Load**: Backend fetches MTGJSON SetList (if requested or stale) → persists in SQLite

4. **Enrichment**:
   
   - Group CK rows by `edition`
   
   - Map `edition` → `SetCode` using `SetList` (and future `EditionAlias`)
   
   - For each `SetCode`, fetch set once; match local cards; upsert to `MatchTable`; log errors

5. **Display**: Frontend queries stats + preview

6. **Export** (planned): Download to CSV/Excel

### 3.4 Database Schema (SQLite) (New/Expanded)

**Database file**: `./data/MatchDB.sqlite` (project-relative; create `./data` if missing)

#### 3.4.1 `SetList`

`CREATE TABLE IF NOT EXISTS SetList (   SetCode     TEXT PRIMARY KEY,   SetName     TEXT NOT NULL,   ReleaseDate TEXT,   Type        TEXT,   IsActive    INTEGER DEFAULT 1,   CreateDate  TEXT NOT NULL,   UpdateDate  TEXT NOT NULL );  CREATE INDEX IF NOT EXISTS idx_SetList_SetName ON SetList (SetName);`

#### 3.4.2 `EditionAlias` (future; optional now)

`CREATE TABLE IF NOT EXISTS EditionAlias (   AliasName   TEXT PRIMARY KEY,   SetCode     TEXT NOT NULL,   CreateDate  TEXT NOT NULL,   UpdateDate  TEXT NOT NULL,  FOREIGN KEY (SetCode) REFERENCES SetList(SetCode) );  CREATE INDEX IF NOT EXISTS idx_EditionAlias_SetCode ON EditionAlias (SetCode);`

#### 3.4.3 `MatchTable` (CK + MTGJSON flattened, **no arrays**)

> Includes CK fields plus the scalar MTGJSON fields and flattened identifiers.

`CREATE TABLE IF NOT EXISTS MatchTable (  -- Card Kingdom (source) fields   CkId                INTEGER PRIMARY KEY,   CkName              TEXT NOT NULL,   CkEdition           TEXT NOT NULL,   CkRarity            TEXT,   CkPrice             REAL,   CkQuantity          INTEGER,   CkFoil              INTEGER,   CkNumber            TEXT,   CkType              TEXT,   CkImage             TEXT,  -- MTGJSON scalar fields (core identity + printing)   Uuid                TEXT,   Name                TEXT,   SetCode             TEXT,   SetName             TEXT,   CollectorNumber     TEXT,   Rarity              TEXT,   TypeLine            TEXT,   ManaCost            TEXT,   ConvertedManaCost   REAL,   OracleText          TEXT,   Layout              TEXT,   Artist              TEXT,   ReleaseDate         TEXT,   FrameVersion        TEXT,   BorderColor         TEXT,  -- Flattened identifiers (scalar-only)   TcgplayerProductId  TEXT,   CardKingdomId       TEXT,   CardKingdomFoilId   TEXT,   McmId               TEXT,   McmMetaId           TEXT,   MultiverseId        TEXT,   ScryfallId          TEXT,   ScryfallOracleId    TEXT,   MtgoId              TEXT,   MtgArenaId          TEXT,  -- audit   Source              TEXT DEFAULT 'CK_BUYLIST',   CreateDate          TEXT NOT NULL,   UpdateDate          TEXT NOT NULL );  -- Helpful indices CREATE INDEX IF NOT EXISTS idx_MatchTable_SetCode ON MatchTable (SetCode); CREATE INDEX IF NOT EXISTS idx_MatchTable_Name ON MatchTable (Name); CREATE INDEX IF NOT EXISTS idx_MatchTable_CkEdition ON MatchTable (CkEdition);`

#### 3.4.4 `MtgJsonApiError`

`CREATE TABLE IF NOT EXISTS MtgJsonApiError (   ErrorId      INTEGER PRIMARY KEY AUTOINCREMENT,   CkId         INTEGER NOT NULL,   Edition      TEXT,   Name         TEXT,   ErrorMessage TEXT NOT NULL,   ErrorDate    TEXT NOT NULL,  FOREIGN KEY (CkId) REFERENCES MatchTable(CkId) );  CREATE INDEX IF NOT EXISTS idx_MtgJsonApiError_CkId ON MtgJsonApiError (CkId); CREATE INDEX IF NOT EXISTS idx_MtgJsonApiError_ErrorDate ON MtgJsonApiError (ErrorDate);`

**Notes/assumptions:**

- Dates use ISO-8601 strings (`YYYY-MM-DDTHH:MM:SSZ` recommended).

- `CkFoil` stored as `0/1`.

- `CkId` is the unique key from CK; doubles as `MatchTable` PK for idempotency.

---

## 4. API Endpoints

### 4.1 Current Endpoints

- `GET /api/health` — Health check

- `POST /api/download-buylist` — Import JSON from URL

- `POST /api/import-cardkingdom` — Import Card Kingdom buylist

- `POST /api/process-data` — Process data with external API

- `GET /api/buylist-data` — Retrieve current buylist data

- `GET /api/processed-data` — Retrieve processed data

- `GET /api/sample-urls` — Get sample URLs for testing

### 4.2 New Processing Endpoints

- `POST /api/process-buylist` — Clean buylist data (remove qty=0, duplicates)

- `POST /api/load-all-identifiers` — Load MTGJSON AllIdentifiers.json

- `POST /api/process-identifiers` — Match cards via direct ID lookup

- `POST /api/rebuild-mappings` — Rebuild edition alias mappings

- `POST /api/set-level-processing` — Perform set-level enrichment

- `GET /api/processing-status` — Check current processing progress

- `POST /api/export-unmatched` — Export unmatched records to Excel

- `POST /api/export-matches` — Export matched records (MatchTable) to Excel  

- `POST /api/log-final-summary` — Log final processing statistics

### 4.3 Sequential Processing API Endpoints

#### 4.3.1 `POST /api/update-setlist`

- **Purpose**: Download MTGJSON SetList and refresh the `SetList` table.

- **Request (JSON)**:
  
  `{   "force": false }`

- **Response (JSON)**:
  
  `{   "loaded": 842,   "inserted": 3,   "updated": 1,   "skipped": 838,   "lastUpdated": "2025-11-05T16:25:00Z" }`

- **Errors**: `502` on MTGJSON fetch failure.

#### 4.3.2 `GET /api/get-setlist`

- **Purpose**: Return set codes and names (paged).

- **Query Params**: `q` (search), `limit` (default 50), `offset` (default 0)

- **Response (JSON)**:
  
  `{   "count": 842,   "items": [     { "SetCode": "4ED", "SetName": "Fourth Edition", "ReleaseDate": "1995-04-01", "Type": "core" }   ] }`

#### 4.3.3 `POST /api/enrich-mtgjson`

- **Purpose**: Perform set-level enrichment for CK buylist records not yet in `MatchTable`.

- **Request (JSON)**:
  
  `{   "limit": "ALL",    // or integer, e.g. 500   "dryRun": false }`

- **Processing Logic**:
  
  - Determine unique CK `edition` values from the in-memory DataFrame
  
  - Map each `edition` → `SetCode` via `SetList` (or `EditionAlias` future)
  
  - For each `SetCode`, fetch once; match CK rows by `name`; upsert to `MatchTable`
  
  - Log errors to `MtgJsonApiError`

- **Response (JSON)**:
  
  `{   "recordsProcessed": 1200,   "insertedToMatchTable": 1150,   "errorsLogged": 50,   "uniqueSetsFetched": 22,   "elapsedSeconds": 18.4,   "preview": [     { "CkId": 10002, "Name": "Alabaster Potion", "SetCode": "4ED", "CollectorNumber": "3", "TcgplayerProductId": "1213" }   ] }`

- **Errors**: `400` on missing SetList mapping; `502` on MTGJSON set fetch failure.

#### 4.3.4 `GET /api/enrich-status`

- **Purpose**: Poll progress during long-running enrichment.

- **Response (JSON)**:
  
  `{   "state": "running",   // "idle" | "running" | "error" | "done"   "recordsProcessed": 320,   "insertedToMatchTable": 300,   "errorsLogged": 20,   "uniqueSetsFetched": 5,   "startedAt": "2025-11-05T16:25:00Z",   "lastUpdate": "2025-11-05T16:25:14Z" }`

---

## 5. User Stories

### 5.1 Primary User: Card Collector/Trader

**As a** Magic: The Gathering card collector/trader  
**I want** to import Card Kingdom's buylist data  
**So that** I can analyze which cards they're currently buying and at what prices

**As a** card trader  
**I want** to enhance the buylist data with additional card information  
**So that** I can make informed decisions about which cards to sell

**As a** data analyst  
**I want** to view and search through the enhanced dataset  
**So that** I can identify profitable trading opportunities

### 5.2 Technical User: Developer/API Consumer

**As a** developer  
**I want** to import JSON data from various MTG APIs  
**So that** I can process and analyze different data sources

**As a** API consumer  
**I want** reliable error handling and status feedback  
**So that** I can troubleshoot issues and understand processing results

---

## 6. Success Metrics

### 6.1 Functional Metrics

- **Import Success Rate**: >95% successful imports from Card Kingdom

- **Data Accuracy**: 100% field mapping accuracy for known data formats

- **Processing Efficiency**: 
  
  - Direct ID Matching (Step 4): >60% match rate
  - Set-Level Processing (Step 7): >90% of remaining cards matched
  - Overall Enhancement Rate: >95% of total records enriched

- **API Efficiency**: ≤ 1 MTGJSON request per unique set in Step 7

- **Processing Speed**: Each step completes in <30 seconds for datasets up to 10,000 records

- **User Experience**: Progressive workflow with clear status at each step

### 6.2 User Experience Metrics

- **Interface Responsiveness**: <2 second response time for UI interactions

- **Error Recovery**: Clear error messages with actionable next steps

- **Data Accessibility**: All imported data searchable and sortable

- **Number Formatting**: All numeric displays use thousands separators (e.g., "74,514" not "74514") for improved readability

---

## 7. Constraints & Assumptions

### 7.1 Technical Constraints

- **Rate Limiting**: External APIs may limit request frequency

- **Memory Usage**: Large datasets processed in-memory (current implementation)

- **Browser Compatibility**: Modern browsers with JavaScript enabled

### 7.2 Business Constraints

- **Data Source Availability**: Dependent on Card Kingdom API accessibility

- **API Access**: External APIs may require authentication or have usage limits

### 7.3 Assumptions

- **Data Format Stability**: Card Kingdom maintains consistent JSONP format

- **Network Connectivity**: Reliable internet connection for API calls

- **User Technical Level**: Users comfortable with web-based interfaces

- **Deterministic Mapping**: CK `edition` → MTGJSON `SetName` is mostly exact; exceptions handled via curated aliases (no fuzzy matching)

---

## 8. Card Mapping Process - Simple Explanation

### 8.1 The Challenge: Two Different Data Sources

**Card Kingdom** has their own way of identifying cards:

- `CkId`: Their internal ID (like `45789`)
- `CkName`: Card name (like `"Lightning Bolt"`)
- `CkEdition`: Their edition name (like `"Fourth Edition"`)

**MTGJSON** has official MTG data with different identifiers:

- `cardKingdomId`: Card Kingdom's ID (same as CkId)
- `uuid`: MTGJSON's unique card ID
- `setCode`: Official set code (like `"4ED"`)
- `name`: Official card name

### 8.2 How We Connect Them (2-Step Mapping Process)

#### Step 1: Direct ID Matching (60%+ success rate)

**What it does**: Match cards using Card Kingdom's own IDs

```
Card Kingdom Card: CkId=45789, CkName="Lightning Bolt", CkEdition="Fourth Edition"
MTGJSON AllIdentifiers: cardKingdomId=45789, uuid="abc123", setCode="4ED"
MATCH! → Save to MatchTable with both Card Kingdom and MTGJSON data
```

#### Step 2: Edition + Name Matching (35%+ additional success rate)

**What it does**: For remaining cards, match by edition name and card name

```
1. Card Kingdom Edition "Fourth Edition" → Look up in SetList → Find setCode "4ED"
2. Download MTGJSON set data for "4ED" 
3. Find card with name "Lightning Bolt" in that set
4. Match found → Save to MatchTable
```

### 8.3 Edition Name Mapping (The Tricky Part)

**The Problem**: Card Kingdom uses different edition names than MTGJSON

- Card Kingdom: `"Fourth Edition"`  
- MTGJSON: `"Fourth Edition"` ✅ (exact match)
- Card Kingdom: `"Time Spiral"`
- MTGJSON: `"Time Spiral"` ✅ (exact match)

**Our Solution**: 

1. **SetList Table**: Download official MTGJSON set names and codes
2. **Direct Matching**: Try exact match first (works for most)
3. **EditionAlias Table**: For mismatches, maintain a mapping table:
   
   ```
   Card Kingdom Name → MTGJSON SetCode
   "Commander 2017" → "C17"
   "FNM Promos" → "PFNM"
   ```

### 8.4 The Processing Pipeline

```
75,277 Card Kingdom Cards
    ↓
Step 4: Direct ID Matching
    ↓
34,475 cards matched (45.8%) → MatchTable
40,802 cards remaining
    ↓
Step 7: Edition + Name Matching  
    ↓
39,724 more cards matched (52.8%) → MatchTable
1,078 cards remaining (1.4% unmatched)
    ↓
Final Result: 98.57% match rate!
```

### 8.5 Why This Works So Well

1. **Card Kingdom's own IDs**: Step 4 uses Card Kingdom's identifiers found in MTGJSON data
2. **Comprehensive set coverage**: MTGJSON has data for 800+ MTG sets
3. **Smart caching**: We download each set's data only once per processing run
4. **Edition mapping**: We handle the few cases where names differ between systems

### 8.6 What Happens to Unmatched Cards

Cards that don't match either way (1.4% in your case):

- Usually weird edge cases (special promos, tokens, foreign cards)
- Get exported to Excel for manual review
- Logged in MtgJsonApiError table for analysis
- Can be processed individually or added to EditionAlias mapping

**Result**: From 0% match rate to 98.57% success! 🎉

---

## 9. Caching Implementation

### 8.1 Current Caching Strategy

The application implements intelligent file-based caching to optimize performance and reduce API load on external services.

#### 8.1.1 Cached Files

**✅ AllIdentifiers.json (527MB)**

- **Cache Duration**: 24 hours
- **Cache Location**: `backend/cache/`
  - `AllIdentifiers.json` (raw download, 527MB)
  - `AllIdentifiers_processed.json` (filtered Card Kingdom records only, ~1MB)
- **Logic**: Downloads once, processes to extract only Card Kingdom records (~731 from 93k+ total)
- **Performance Impact**: Massive improvement (527MB → ~1MB processed cache)
- **Cache Validation**: Age-based using file modification timestamp

#### 8.1.2 Non-Cached Files (Current Implementation)

**❌ SetList.json (~100KB)**

- **Current Behavior**: Downloaded fresh every time Step 2 runs
- **Impact**: Small file, but unnecessary network calls

**❌ Individual Set API calls (Step 6)**

- **Current Behavior**: Each MTGJSON set call (`https://mtgjson.com/api/v5/{SET_CODE}.json`) downloaded fresh
- **Impact**: Multiple API calls per Step 6 execution (~20 sets = 20 API calls)

**❌ AllPrices.json**

- **Status**: Referenced but not actively used in current implementation

### 8.2 Cache Performance Benefits

- **AllIdentifiers Processing**: 527MB download → 1MB processed cache (99.8% size reduction)
- **Step 3 Load Time**: ~2 minutes initial → ~2 seconds cached
- **Network Efficiency**: Eliminates redundant large file downloads
- **Offline Capability**: Supports processing without internet once cached

### 8.3 Cache Management

- **Automatic Expiration**: Files expire based on modification time
- **Manual Cache Clearing**: Cache files can be manually deleted to force refresh
- **Cache Directory**: `backend/cache/` (auto-created)
- **Cache Validation**: Age-checked before use, falls back to download if stale

---

## 11. Future Enhancements

### 9.1 Short Term (Next Sprint)

~~**Implement 8-Step Sequential Processing UI** with collapsible components and progressive enablement~~ ✅ **COMPLETED**

~~**Build AllIdentifiers Direct Matching** (Step 4) for high-efficiency processing~~ ✅ **COMPLETED**

~~**Implement Edition Mapping System** (Steps 5-6) with rebuild capability~~ ✅ **COMPLETED**

~~**Add Set-Level Processing** (Step 7) with progress indicators and pause/resume~~ ✅ **COMPLETED**

~~**Create Unmatched Records Export** (Step 8) with optional Excel generation~~ ✅ **COMPLETED**

**Current Status**: ✅ **ALL SHORT-TERM GOALS ACHIEVED** - 98.57% match rate with 74,199 successfully processed records

### 9.2 Medium Term (Performance & Caching Optimizations)

#### 9.2.1 Enhanced Caching System

- **SetList.json Caching**: Cache for 24-48 hours (sets don't change frequently)
- **Individual Set Data Caching**: Cache MTGJSON set files for 7 days (set data is stable)
- **AllPrices.json Integration**: Implement pricing features with 24-hour cache
- **Cache Management UI**: Admin interface for cache status and manual clearing

#### 9.2.2 Performance Improvements

- **Streaming Downloads**: Implement streaming for large files to reduce memory usage
- **Background Processing**: Move heavy processing to background workers
- **Database Optimizations**: Add indexes and query optimizations
- **API Rate Limiting**: Implement intelligent rate limiting and retry logic

#### 9.2.3 Data Management

- **EditionAlias** persistent table and UI to manage aliases
- **Retry Failed** workflow for `MtgJsonApiError`
- **Data Persistence** for historical CK imports
- **User Accounts** and multi-dataset management
- **Enhanced Export Options**: CSV, JSON, multi-sheet Excel with custom formatting

### 9.3 Long Term (Analytics & Advanced Features)

#### 9.3.1 Analytics Dashboard

- **Advanced Analytics** with charts and trends
- **Price Tracking** (historical trends)
- **Match Rate Analytics** (success metrics over time)
- **Performance Monitoring** (processing time trends)

#### 9.3.2 Automation & Integration

- **Scheduling**: Automated periodic imports
- **Notifications** for price changes, availability
- **API Webhooks**: Real-time data updates
- **Third-party Integrations**: TCGPlayer, Scryfall, other platforms

#### 9.3.3 User Experience

- **Mobile Application** (Progressive Web App)
- **Offline Mode**: Full offline processing capability
- **Advanced Search**: Faceted search with filters
- **Bulk Operations**: Batch processing and management

### 9.4 Potential Caching Enhancements (Not Currently Implemented)

#### 9.4.1 File-Based Cache Extensions

- **Smart Cache Invalidation**: Implement versioning and dependency tracking
- **Compression**: Add gzip compression for cache files
- **Cache Analytics**: Track hit rates and performance metrics
- **Distributed Caching**: Support for multiple cache locations

#### 9.4.2 Database Caching

- **Query Result Caching**: Cache expensive database queries
- **Materialized Views**: Pre-computed aggregations for analytics
- **Connection Pooling**: Optimize database connections

#### 9.4.3 Application-Level Caching

- **In-Memory Caching**: Redis or similar for frequently accessed data
- **CDN Integration**: Cache static assets and API responses
- **Session Caching**: Persistent user session data

---

## 12. Risk Assessment

### 12.1 Technical Risks

- **API Changes**: External APIs may change format or access requirements
- **Rate Limiting**: API rate limits may impact processing speed  
- **Data Volume**: Large datasets may cause performance issues
- **Name Discrepancies**: Limited number of CK edition names may not exactly match MTGJSON
- **Cache Invalidation**: Stale cache data may cause processing issues
- **Disk Space**: Cache files may consume significant storage over time

### 12.2 Mitigation Strategies

- **Fallback Options**: Multiple data source alternatives
- **Caching**: Local caching to reduce API calls (per-set) ✅ **IMPLEMENTED**
- **Progressive Loading**: Pagination and streaming for large datasets
- **Error Recovery**: Robust error handling with retry mechanisms ✅ **IMPLEMENTED**
- **EditionAlias Table**: Deterministic mapping for known name variants ✅ **IMPLEMENTED**
- **Cache Management**: Automatic expiration and manual cache clearing ✅ **IMPLEMENTED**
- **Monitoring**: Performance tracking and error logging ✅ **IMPLEMENTED**

---

*Document Version: **3.0***  
*Last Updated: November 6, 2025*  
*Status: **PROTOTYPE COMPLETE** - 98.57% match rate achieved*  
*Next Review: Before implementing medium-term enhancements*

---

## Copilot-Ready Scaffolding Notes (for your backend)

**Initialization helper (high level):**

- `init_db()` → runs the four `CREATE TABLE IF NOT EXISTS` statements

- `load_setlist(force=False)` → downloads `SetList.json`, upserts rows, returns counts

- `map_edition_to_setcode(edition: str)` → exact match on `SetList.SetName`; (future) fallback to `EditionAlias`

- `enrich_from_mtgjson(df, limit)`:
  
  - group by `edition`
  
  - for each `SetCode`: fetch once; match `name`; build scalar doc; upsert into `MatchTable`
  
  - errors → `MtgJsonApiError`
  
  - return stats + preview rows

**Endpoint stubs (Flask):**

- `POST /api/update-setlist` → calls `load_setlist(force)` and returns counts

- `GET /api/get-setlist` → paged select over `SetList`

- `POST /api/enrich-mtgjson` → calls `enrich_from_mtgjson(df, limit)`; returns stats+preview

- `GET /api/enrich-status` → returns in-memory progress tracker