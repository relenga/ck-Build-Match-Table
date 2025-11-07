sequenceDiagram
    title MTG Buylist SetCode Resolution Flow
    actor User
    participant UI as Frontend (LangFlow UI)
    participant API as Backend (Flask)
    participant DB as SQLite Database
    participant MTG as MTGJSON API

    %% --- SetList Initialization ---
    User->>UI: Click "Update SetList"
    UI->>API: POST /api/update-setlist
    API->>MTG: GET /v5/SetList.json
    MTG-->>API: JSON array of sets
    API->>DB: Upsert SetList table
    API-->>UI: Return stats + preview
    UI-->>User: Display success summary

    %% --- Buylist Load ---
    User->>UI: Click "Download Buylist"
    UI->>API: POST /api/import-cardkingdom
    API-->>UI: Return parsed DataFrame
    UI-->>User: Display CK buylist

    %% --- SetCode Mapping ---
    User->>UI: Click "Start MTGJSON Sync"
    UI->>API: POST /api/enrich-mtgjson
    API->>DB: Query SetList for edition → SetCode
    alt Edition Found
        API: Assign SetCode to CK records
    else Edition Missing
        API->>DB: Insert error into MtgJsonApiError
    end

    %% --- MTGJSON Fetch + Match ---
    API->>MTG: GET /v5/{SetCode}.json
    MTG-->>API: Full set data
    API: Match CK cards by name + collector number
    API->>DB: Insert enriched rows into MatchTable
    API->>DB: Log errors to MtgJsonApiError

    %% --- Completion ---
    API-->>UI: Return summary + preview
    UI-->>User: Show stats and sample data
