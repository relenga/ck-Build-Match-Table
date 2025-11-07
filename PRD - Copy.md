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
- `id`: Internal Card Kingdom ID
- `name`: Card name
- `edition`: Set/edition name  
- `rarity`: Card rarity (Common, Uncommon, Rare, Mythic, Land, Token)
- `price`: Buylist price
- `quantity`: Quantity wanted by Card Kingdom
- `foil`: Foil status (boolean)
- `number`: Collector number
- `type`: Card type or token designation
- `image`: Image URL

### 1.2 API Enhancement (Planned)
**Goal**: Enrich buylist data with additional card information

#### Planned Features:
- **External API Integration**: Call external MTG APIs for each card
- **Data Enrichment**: Add supplementary card attributes to existing records
- **Batch Processing**: Process multiple cards efficiently
- **Error Handling**: Graceful handling of API failures or rate limits

#### Potential Data Sources:
- Scryfall API (comprehensive card database)
- MTGJSON (structured MTG data)
- Other MTG pricing/information APIs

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
- **API Configuration**: Input fields for external API URL and authentication
- **Processing Controls**: Start/stop processing operations
- **Progress Tracking**: Visual progress indicators for batch operations
- **Results Summary**: Statistics and status of processing operations

### 2.3 Data Viewing Interface
**Location**: Data Viewer Component

#### Features:
- **Tabular Display**: Clean, sortable table view of all data
- **Pagination**: Handle large datasets efficiently (50 rows per page)
- **Search Functionality**: Real-time search across all columns
- **Column Sorting**: Sort by any column (ascending/descending)
- **Data Export**: Download processed data (planned)
- **Responsive Design**: Works on desktop and mobile devices

---

## 3. Technical Architecture

### 3.1 Frontend (React + Material-UI)
- **Component Structure**: Modular tab-based interface
- **State Management**: Centralized data state with React hooks
- **API Communication**: Axios for HTTP requests to backend
- **UI Framework**: Material-UI for consistent, professional design

### 3.2 Backend (Python Flask)
- **REST API**: RESTful endpoints for all operations
- **Data Processing**: Pandas for DataFrame operations
- **HTTP Client**: Requests library with session management
- **CORS Support**: Cross-origin resource sharing enabled

### 3.3 Data Flow
1. **Import**: User initiates data import (Card Kingdom or custom URL)
2. **Processing**: Backend fetches, validates, and normalizes data
3. **Storage**: Data stored in memory as Pandas DataFrame
4. **Enhancement** (planned): External API calls to enrich data
5. **Display**: Frontend retrieves and displays processed data
6. **Export** (planned): User downloads enhanced dataset

---

## 4. API Endpoints

### 4.1 Current Endpoints
- `GET /api/health` - Health check
- `POST /api/download-buylist` - Import JSON from URL
- `POST /api/import-cardkingdom` - Import Card Kingdom buylist
- `POST /api/process-data` - Process data with external API
- `GET /api/buylist-data` - Retrieve current buylist data
- `GET /api/processed-data` - Retrieve processed data
- `GET /api/sample-urls` - Get sample URLs for testing

### 4.2 Planned Endpoints
- `POST /api/enhance-data` - Enhance data with external APIs
- `GET /api/export-data` - Export data in various formats
- `GET /api/processing-status` - Check processing progress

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
- **Processing Speed**: <30 seconds for datasets up to 10,000 records
- **API Enhancement**: Successfully enhance >90% of imported records

### 6.2 User Experience Metrics
- **Interface Responsiveness**: <2 second response time for UI interactions
- **Error Recovery**: Clear error messages with actionable next steps
- **Data Accessibility**: All imported data searchable and sortable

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

---

## 8. Future Enhancements

### 8.1 Short Term (Next Sprint)
- **API Enhancement Implementation**: Complete external API integration
- **Batch Processing**: Efficient processing of large datasets
- **Enhanced Error Handling**: More detailed error reporting and recovery

### 8.2 Medium Term
- **Data Persistence**: Database storage for imported datasets
- **User Accounts**: Save and manage multiple datasets
- **Data Export**: Multiple export formats (CSV, JSON, Excel)
- **Scheduling**: Automated periodic data imports

### 8.3 Long Term
- **Advanced Analytics**: Statistical analysis and visualization
- **Price Tracking**: Historical price trend analysis
- **Notification System**: Alerts for price changes or availability
- **Mobile Application**: Native mobile app for on-the-go access

---

## 9. Risk Assessment

### 9.1 Technical Risks
- **API Changes**: External APIs may change format or access requirements
- **Rate Limiting**: API rate limits may impact processing speed
- **Data Volume**: Large datasets may cause performance issues

### 9.2 Mitigation Strategies
- **Fallback Options**: Multiple data source alternatives
- **Caching**: Local caching to reduce API calls
- **Progressive Loading**: Pagination and streaming for large datasets
- **Error Recovery**: Robust error handling with retry mechanisms

---

*Document Version: 1.0*  
*Last Updated: November 5, 2025*  
*Next Review: As needed for new features*