# Buylist Data Processor - Frontend

This is the React frontend built with Material-UI that provides a user-friendly interface for downloading, processing, and viewing buylist data.

## Features

- **Download Tab**: Download JSON data from any URL with sample URLs provided
- **Process Tab**: Configure external API calls to enrich data
- **View Results Tab**: Display original and processed data in interactive tables
- Modern Material-UI design
- Responsive layout
- Real-time status updates

## Setup Instructions

### Prerequisites

- Node.js 16 or higher
- npm (comes with Node.js)

### Installation

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

### Running the Application

1. Make sure the backend server is running on `http://localhost:5000`
2. Start the development server:
   ```bash
   npm start
   ```

The application will open in your browser at `http://localhost:3000`

## Project Structure

```
frontend/
├── public/
│   └── index.html          # HTML template
├── src/
│   ├── components/
│   │   ├── DownloadTab.js  # Data download interface
│   │   ├── ProcessTab.js   # Data processing interface
│   │   └── DataViewer.js   # Results display
│   ├── App.js              # Main application component
│   └── index.js            # Application entry point
└── package.json            # Dependencies and scripts
```

## Usage Guide

### 1. Download Data
- Go to the "Download Data" tab
- Select a sample URL or enter your own JSON data URL
- Click "Download Data" to fetch and preview the data

### 2. Process Data
- Navigate to the "Process Data" tab
- Enter an external API URL that will enrich your data
- Optionally provide an API key if required
- Click "Process Data" to iterate through each row

### 3. View Results
- Check the "View Results" tab to see:
  - Original data in a sortable table
  - Processed data with additional information
  - Expandable rows to view API responses

## Available Scripts

- `npm start`: Run the development server
- `npm build`: Build the app for production
- `npm test`: Run the test suite
- `npm eject`: Eject from Create React App (irreversible)

## Dependencies

### Core Dependencies
- **React**: UI library
- **Material-UI (@mui/material)**: Component library
- **axios**: HTTP client for API calls

### Development Dependencies
- **Create React App**: Build toolchain
- **Testing Libraries**: Jest and React Testing Library

## API Integration

The frontend communicates with the backend through these endpoints:
- `POST /api/download-buylist`: Download JSON data
- `POST /api/process-data`: Process data with external API
- `GET /api/sample-urls`: Get sample URLs for testing

## Styling

The app uses Material-UI's theming system with:
- Light theme by default
- Primary color: Blue (#1976d2)
- Secondary color: Pink (#dc004e)
- Responsive breakpoints for mobile compatibility

## Browser Support

The app supports all modern browsers including:
- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Development

The application includes:
- Hot reloading for development
- ESLint for code quality
- Proxy configuration for backend API calls