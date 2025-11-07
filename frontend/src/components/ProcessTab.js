import React, { useState } from 'react';
import {
  Box,
  Button,
  Typography,
  Alert,
  CircularProgress,
  Card,
  CardContent,
  Divider,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
} from '@mui/material';
import { 
  CloudDownload as DownloadIcon,
  AutoAwesome as EnrichIcon,
} from '@mui/icons-material';
import axios from 'axios';

function ProcessTab({ buylistData }) {
  // MTGJSON SetList states
  const [setlistLoading, setSetlistLoading] = useState(false);
  const [setlistMessage, setSetlistMessage] = useState('');
  const [setlistError, setSetlistError] = useState('');
  const [setlistStats, setSetlistStats] = useState(null);

  // MTGJSON Enrichment states
  const [enrichmentLoading, setEnrichmentLoading] = useState(false);
  const [enrichmentMessage, setEnrichmentMessage] = useState('');
  const [enrichmentError, setEnrichmentError] = useState('');
  const [enrichmentLimit, setEnrichmentLimit] = useState('ALL');
  const [enrichmentResults, setEnrichmentResults] = useState(null);

  const handleUpdateSetlist = async () => {
    setSetlistLoading(true);
    setSetlistError('');
    setSetlistMessage('');

    try {
      const response = await axios.post('/api/update-setlist', {
        force: false
      });

      const stats = response.data;
      setSetlistStats(stats);
      setSetlistMessage(
        `SetList updated successfully! Loaded: ${stats.loaded}, ` +
        `Inserted: ${stats.inserted}, Updated: ${stats.updated}, Skipped: ${stats.skipped}`
      );
    } catch (err) {
      setSetlistError(err.response?.data?.error || 'Failed to update SetList');
      setSetlistStats(null);
    } finally {
      setSetlistLoading(false);
    }
  };

  const handleEnrichMtgjson = async () => {
    if (!buylistData) {
      setEnrichmentError('Please import Card Kingdom buylist data first');
      return;
    }

    setEnrichmentLoading(true);
    setEnrichmentError('');
    setEnrichmentMessage('');

    try {
      const response = await axios.post('/api/enrich-mtgjson', {
        limit: enrichmentLimit,
        dryRun: false
      });

      const results = response.data;
      setEnrichmentResults(results);
      setEnrichmentMessage(
        `Set information retrieved successfully! Processed: ${results.recordsProcessed}, ` +
        `Matched: ${results.insertedToMatchTable}, Errors: ${results.errorsLogged}, ` +
        `Sets fetched: ${results.uniqueSetsFetched}, Time: ${results.elapsedSeconds}s`
      );
    } catch (err) {
      setEnrichmentError(err.response?.data?.error || 'Failed to get set information from MTGJSON');
      setEnrichmentResults(null);
    } finally {
      setEnrichmentLoading(false);
    }
  };



  return (
    <Box>
      <Typography variant="h5" gutterBottom>
        MTGJSON Data Processing
      </Typography>
      <Typography variant="body2" color="textSecondary" sx={{ mb: 3 }}>
        Enhance your Card Kingdom buylist data with comprehensive Magic: The Gathering set information
      </Typography>

      {!buylistData && (
        <Alert severity="warning" sx={{ mb: 3 }}>
          No buylist data available. Please download data first in the "Download Data" tab.
        </Alert>
      )}

      {/* MTGJSON Data Sync Section */}
      <Card sx={{ mb: 4 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            MTGJSON Data Sync
          </Typography>
          <Typography variant="body2" color="textSecondary" sx={{ mb: 3 }}>
            Load Magic: The Gathering set information and enrich your buylist data
          </Typography>

          {/* Update SetList */}
          <Box sx={{ mb: 3 }}>
            <Typography variant="subtitle1" gutterBottom>
              1. Update SetList
            </Typography>
            <Typography variant="body2" color="textSecondary" sx={{ mb: 2 }}>
              Download the latest list of Magic sets from MTGJSON (~800-900 sets)
            </Typography>
            
            <Button
              variant="contained"
              onClick={handleUpdateSetlist}
              disabled={setlistLoading}
              startIcon={setlistLoading ? <CircularProgress size={20} /> : <DownloadIcon />}
              sx={{ mb: 2 }}
            >
              {setlistLoading ? 'Updating SetList...' : 'Update SetList'}
            </Button>

            {setlistError && (
              <Alert severity="error" sx={{ mb: 2 }}>
                {setlistError}
              </Alert>
            )}

            {setlistMessage && (
              <Alert severity="success" sx={{ mb: 2 }}>
                {setlistMessage}
              </Alert>
            )}

            {setlistStats && (
              <Card variant="outlined" sx={{ mb: 2 }}>
                <CardContent>
                  <Typography variant="subtitle2" gutterBottom>
                    SetList Update Results
                  </Typography>
                  <Typography variant="body2">
                    <strong>Total Sets:</strong> {setlistStats.loaded}<br/>
                    <strong>New Sets:</strong> {setlistStats.inserted}<br/>
                    <strong>Updated Sets:</strong> {setlistStats.updated}<br/>
                    <strong>Unchanged:</strong> {setlistStats.skipped}<br/>
                    <strong>Last Updated:</strong> {new Date(setlistStats.lastUpdated).toLocaleString()}
                  </Typography>
                </CardContent>
              </Card>
            )}
          </Box>

          <Divider sx={{ mb: 3 }} />

          {/* MTGJSON Enrichment */}
          <Box sx={{ mb: 3 }}>
            <Typography variant="subtitle1" gutterBottom>
              2. Get Set Information from MTGJSON
            </Typography>
            <Typography variant="body2" color="textSecondary" sx={{ mb: 2 }}>
              Match your Card Kingdom buylist with MTGJSON card information
            </Typography>

            {!setlistStats && (
              <Alert severity="info" sx={{ mb: 2 }}>
                Please update the SetList first (step 1) before getting set information.
              </Alert>
            )}

            <FormControl sx={{ mb: 2, minWidth: 200 }}>
              <InputLabel>Record Limit</InputLabel>
              <Select
                value={enrichmentLimit}
                onChange={(e) => setEnrichmentLimit(e.target.value)}
                label="Record Limit"
                disabled={!setlistStats}
              >
                <MenuItem value="ALL">All Records</MenuItem>
                <MenuItem value="100">100 Records</MenuItem>
                <MenuItem value="500">500 Records</MenuItem>
                <MenuItem value="1000">1000 Records</MenuItem>
              </Select>
            </FormControl>

            <Box sx={{ mb: 2 }}>
              <Button
                variant="contained"
                color="secondary"
                onClick={handleEnrichMtgjson}
                disabled={enrichmentLoading || !buylistData || !setlistStats}
                startIcon={enrichmentLoading ? <CircularProgress size={20} /> : <EnrichIcon />}
                fullWidth
              >
                {enrichmentLoading ? 'Getting Set Information...' : 'Get Set Information'}
              </Button>
            </Box>

            {!setlistStats && (
              <Typography variant="body2" color="textSecondary" sx={{ fontStyle: 'italic' }}>
                This button will be enabled after you successfully update the SetList above.
              </Typography>
            )}

            {enrichmentError && (
              <Alert severity="error" sx={{ mb: 2 }}>
                {enrichmentError}
              </Alert>
            )}

            {enrichmentMessage && (
              <Alert severity="success" sx={{ mb: 2 }}>
                {enrichmentMessage}
              </Alert>
            )}

            {enrichmentResults && (
              <Box>
                <Card variant="outlined" sx={{ mb: 2 }}>
                  <CardContent>
                    <Typography variant="subtitle2" gutterBottom>
                      Set Information Results
                    </Typography>
                    <Typography variant="body2">
                      <strong>Records Processed:</strong> {enrichmentResults.recordsProcessed}<br/>
                      <strong>Successfully Matched:</strong> {enrichmentResults.insertedToMatchTable}<br/>
                      <strong>Errors:</strong> {enrichmentResults.errorsLogged}<br/>
                      <strong>Unique Sets Fetched:</strong> {enrichmentResults.uniqueSetsFetched}<br/>
                      <strong>Processing Time:</strong> {enrichmentResults.elapsedSeconds} seconds
                    </Typography>
                  </CardContent>
                </Card>

                {enrichmentResults.preview && enrichmentResults.preview.length > 0 && (
                  <Card variant="outlined">
                    <CardContent>
                      <Typography variant="subtitle2" gutterBottom>
                        Sample Records with Set Information
                      </Typography>
                      <TableContainer component={Paper} variant="outlined">
                        <Table size="small">
                          <TableHead>
                            <TableRow>
                              <TableCell>CK ID</TableCell>
                              <TableCell>Name</TableCell>
                              <TableCell>Set Code</TableCell>
                              <TableCell>Collector #</TableCell>
                              <TableCell>TCGPlayer ID</TableCell>
                            </TableRow>
                          </TableHead>
                          <TableBody>
                            {enrichmentResults.preview.slice(0, 10).map((record, index) => (
                              <TableRow key={index}>
                                <TableCell>{record.CkId}</TableCell>
                                <TableCell>{record.Name}</TableCell>
                                <TableCell>{record.SetCode}</TableCell>
                                <TableCell>{record.CollectorNumber || '-'}</TableCell>
                                <TableCell>{record.TcgplayerProductId || '-'}</TableCell>
                              </TableRow>
                            ))}
                          </TableBody>
                        </Table>
                      </TableContainer>
                    </CardContent>
                  </Card>
                )}
              </Box>
            )}
          </Box>
        </CardContent>
      </Card>


    </Box>
  );
}

export default ProcessTab;