# Buylist Data Processor

A full-stack application that downloads JSON data, processes it with external APIs, and displays the results in a user-friendly interface.

## Overview

This application consists of two main components:

1. **Backend** (Python Flask): Handles data downloading, pandas DataFrame operations, and external API integration
2. **Frontend** (React + Material-UI): Provides an intuitive interface for managing and viewing data

## Architecture

```
┌─────────────────┐    HTTP/REST    ┌─────────────────┐    HTTP     ┌─────────────────┐
│                 │    API calls    │                 │   requests  │                 │
│  React Frontend │◄───────────────►│ Python Backend  │────────────►│  External APIs  │
│   (Port 3000)   │                 │   (Port 5000)   │             │                 │
│                 │                 │                 │             │                 │
└─────────────────┘                 └─────────────────┘             └─────────────────┘
         │                                   │
         │                                   │
    Material-UI                         pandas DataFrame
    Components                          + JSON processing
```

## Features

- 📥 **Data Import**: Download JSON data from any URL
- 🔄 **Data Processing**: Iterate through data and call external APIs
- 📊 **Data Visualization**: Interactive tables with expandable details
- 🎨 **Modern UI**: Material-UI components with responsive design
- 🔧 **API Integration**: RESTful backend with comprehensive error handling

## Quick Start

### 1. Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
python app.py
```

Backend will be available at `http://localhost:5000`

### 2. Frontend Setup

```bash
cd frontend
npm install
npm start
```

Frontend will be available at `http://localhost:3000`

## Usage Workflow

1. **Download**: Enter a JSON data URL and download the buylist
2. **Process**: Configure an external API to enrich each data row
3. **View**: Examine original and processed data in interactive tables

## Sample Data Sources

The application includes sample URLs for testing:
- JSONPlaceholder Posts API
- JSONPlaceholder Users API
- Or use any public JSON API

## Project Structure

```
buylist-data-processor/
├── backend/
│   ├── app.py              # Flask application
│   ├── requirements.txt    # Python dependencies
│   └── README.md          # Backend documentation
├── frontend/
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── App.js        # Main app component
│   │   └── index.js      # Entry point
│   ├── package.json      # Node.js dependencies
│   └── README.md        # Frontend documentation
└── README.md           # This file
```

## Technology Stack

### Backend
- **Python 3.8+**
- **Flask**: Web framework
- **pandas**: Data manipulation
- **requests**: HTTP client
- **Flask-CORS**: Cross-origin support

### Frontend
- **React 18**: UI framework
- **Material-UI 5**: Component library
- **axios**: HTTP client
- **Create React App**: Build toolchain

## API Endpoints

- `POST /api/download-buylist`: Download and parse JSON data
- `POST /api/process-data`: Process data with external API calls
- `GET /api/buylist-data`: Retrieve current buylist data
- `GET /api/processed-data`: Retrieve processed data
- `GET /api/sample-urls`: Get sample data sources

## Development

Both applications support hot reloading for efficient development. The frontend is configured to proxy API requests to the backend automatically.

## Error Handling

Comprehensive error handling includes:
- Network request failures
- Invalid JSON formats
- API authentication issues
- Data processing errors

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.