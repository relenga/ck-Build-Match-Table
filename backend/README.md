# Buylist Data Processor - Backend

This is the Python Flask backend that handles downloading JSON data, converting it to pandas DataFrames, and processing each row with external API calls.

## Features

- Download JSON data from any URL
- Convert JSON to pandas DataFrame
- Iterate through DataFrame rows and call external APIs
- RESTful API endpoints for frontend integration
- CORS enabled for cross-origin requests

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   ```

3. Activate the virtual environment:
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```

### Running the Application

1. Make sure your virtual environment is activated
2. Run the Flask application:
   ```bash
   python app.py
   ```

The backend server will start on `http://localhost:5000`

## API Endpoints

### GET /api/health
Health check endpoint to verify the server is running.

### POST /api/download-buylist
Download JSON data from a URL and convert to DataFrame.

**Request Body:**
```json
{
  "url": "https://example.com/data.json"
}
```

**Response:**
```json
{
  "message": "Buylist downloaded successfully",
  "rows": 100,
  "columns": ["id", "name", "price"],
  "sample_data": [...]
}
```

### POST /api/process-data
Process the downloaded data by calling an external API for each row.

**Request Body:**
```json
{
  "api_url": "https://api.example.com/enrich",
  "api_key": "optional-api-key"
}
```

**Response:**
```json
{
  "message": "Data processed successfully",
  "processed_rows": 100,
  "data": [...]
}
```

### GET /api/buylist-data
Get the currently loaded buylist data.

### GET /api/processed-data
Get the processed data with additional information.

### GET /api/sample-urls
Get sample URLs for testing.

## Dependencies

- **Flask**: Web framework
- **Flask-CORS**: Cross-Origin Resource Sharing
- **pandas**: Data manipulation and analysis
- **requests**: HTTP library for API calls
- **numpy**: Numerical computing (pandas dependency)

## Development

The application runs in debug mode by default. File changes will automatically reload the server.

## Error Handling

The API includes comprehensive error handling for:
- Invalid URLs
- Network timeouts
- JSON parsing errors
- API call failures
- Missing data

All errors return appropriate HTTP status codes and descriptive error messages.