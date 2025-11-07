import React, { useState } from 'react';
import {
  Box,
  Button,
  Typography,
  Alert,
  CircularProgress,
  Card,
  CardContent,
  Grid,
  Chip,
} from '@mui/material';
import { Stars as StarsIcon } from '@mui/icons-material';
import axios from 'axios';

function DownloadTab({ onDataDownloaded, data }) {
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [ckLoading, setCkLoading] = useState(false);

  const handleCardKingdomImport = async () => {
    setCkLoading(true);
    setError('');
    setMessage('');

    try {
      const response = await axios.post('/api/import-cardkingdom');
      
      setMessage(`Successfully imported ${response.data.rows.toLocaleString()} Card Kingdom buylist entries`);
      onDataDownloaded(response.data);
    } catch (err) {
      const errorMessage = err.response?.data?.error || 'Failed to import Card Kingdom data';
      setError(errorMessage);
      onDataDownloaded(null);
    } finally {
      setCkLoading(false);
    }
  };

  return (
    <Box>
      <Typography variant="body1" gutterBottom>
        Import the latest Card Kingdom buylist data to begin processing
      </Typography>
      
      <Button
        variant="contained"
        onClick={handleCardKingdomImport}
        disabled={ckLoading}
        startIcon={ckLoading ? <CircularProgress size={20} /> : <StarsIcon />}
        size="large"
        sx={{ mb: 3 }}
      >
        {ckLoading ? 'Importing...' : 'Import Card Kingdom Buylist'}
      </Button>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      {message && (
        <Alert severity="success" sx={{ mb: 2 }}>
          {message}
        </Alert>
      )}

      {data && (
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Downloaded Data Summary
            </Typography>
            
            <Grid container spacing={2} sx={{ mb: 2 }}>
              <Grid item xs={12} sm={6} md={3}>
                <Typography variant="body2">
                  <strong>Total Rows:</strong> {data.rows?.toLocaleString() || 0}
                </Typography>
              </Grid>
              <Grid item xs={12} sm={6} md={3}>
                <Typography variant="body2">
                  <strong>Columns:</strong> {data.columns?.length || 0}
                </Typography>
              </Grid>
              {data.stats && (
                <>
                  <Grid item xs={12} sm={6} md={3}>
                    <Typography variant="body2">
                      <strong>Unique Cards:</strong> {data.stats.unique_names?.toLocaleString() || 0}
                    </Typography>
                  </Grid>
                  <Grid item xs={12} sm={6} md={3}>
                    <Typography variant="body2">
                      <strong>Editions:</strong> {data.stats.unique_editions?.toLocaleString() || 0}
                    </Typography>
                  </Grid>
                  <Grid item xs={12} sm={6} md={3}>
                    <Typography variant="body2">
                      <strong>Foil Cards:</strong> {data.stats.foil_cards?.toLocaleString() || 0}
                    </Typography>
                  </Grid>
                  <Grid item xs={12} sm={6} md={3}>
                    <Typography variant="body2">
                      <strong>Avg Price:</strong> ${data.stats.avg_price?.toFixed(2) || '0.00'}
                    </Typography>
                  </Grid>
                </>
              )}
            </Grid>

            <Box sx={{ mb: 2 }}>
              <Typography variant="subtitle2" gutterBottom>
                Columns:
              </Typography>
              <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                {data.columns?.map((column) => (
                  <Chip key={column} label={column} size="small" variant="outlined" />
                ))}
              </Box>
            </Box>
            
            {data.sample_data && data.sample_data.length > 0 && (
              <Box sx={{ mt: 2 }}>
                <Typography variant="subtitle2" gutterBottom>
                  Sample Data Preview:
                </Typography>
                <Box sx={{ 
                  backgroundColor: '#f5f5f5', 
                  padding: '10px', 
                  borderRadius: '4px',
                  overflow: 'auto',
                  maxHeight: '300px'
                }}>
                  {data.sample_data.slice(0, 3).map((row, index) => (
                    <Box key={index} sx={{ mb: 2, pb: 1, borderBottom: index < 2 ? '1px solid #ddd' : 'none' }}>
                      <Typography variant="caption" color="primary" sx={{ fontWeight: 'bold' }}>
                        Row {index + 1}:
                      </Typography>
                      <pre style={{ 
                        margin: '4px 0 0 0',
                        fontSize: '11px',
                        lineHeight: 1.3
                      }}>
                        {JSON.stringify(row, null, 2)}
                      </pre>
                    </Box>
                  ))}
                </Box>
              </Box>
            )}
          </CardContent>
        </Card>
      )}
    </Box>
  );
}

export default DownloadTab;