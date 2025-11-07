import React, { useState } from 'react';
import {
  Box,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Typography,
  Button,
  Chip,
  Alert,
  CircularProgress,
  Card,
  CardContent,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Divider,
  Radio,
  RadioGroup,
  FormControlLabel,
  FormLabel,
  Checkbox,
} from '@mui/material';
import {
  ExpandMore as ExpandMoreIcon,
  Upload as UploadIcon,
  FilterAlt as FilterIcon,
  Download as DownloadIcon,
  CompareArrows as CompareIcon,
  Storage as StorageIcon,
  AccountTree as MappingIcon,
  Autorenew as ProcessIcon,
  Error as ErrorIcon,
} from '@mui/icons-material';
import axios from 'axios';

// Import existing components for reuse
import DownloadTab from './DownloadTab';
import DataViewer from './DataViewer';

function ProcessingPipeline({ 
  buylistData, 
  onBuylistDataChanged, 
  processedData, 
  onProcessedDataChanged 
}) {
  // Step completion states
  const [completedSteps, setCompletedSteps] = useState(new Set());
  
  // Track which accordions are expanded
  const [expandedAccordions, setExpandedAccordions] = useState(new Set([1])); // Start with step 1 expanded
  
  // Step-specific states
  const [step1Loading, setStep1Loading] = useState(false);
  const [step1Stats, setStep1Stats] = useState(null);
  
  const [step2Loading, setStep2Loading] = useState(false);
  const [step2Stats, setStep2Stats] = useState(null);
  
  const [step3Loading, setStep3Loading] = useState(false);
  const [step3Stats, setStep3Stats] = useState(null);
  
  // Step 4: Process MTGJSON All Identifiers (Direct ID matching)
  const [step4Loading, setStep4Loading] = useState(false);
  const [step4Stats, setStep4Stats] = useState(null);
  
  const [step5Loading, setStep5Loading] = useState(false);
  const [step5Stats, setStep5Stats] = useState(null);
  
  const [step6Loading, setStep6Loading] = useState(false);
  const [step6Stats, setStep6Stats] = useState(null);
  const [step6Option, setStep6Option] = useState('existing');
  
  const [step7Loading, setStep7Loading] = useState(false);
  const [step7Stats, setStep7Stats] = useState(null);
  
    const [step8Loading, setStep8Loading] = React.useState(false);
  const [matchedExportLoading, setMatchedExportLoading] = React.useState(false);
  const [unmatchedExportLoading, setUnmatchedExportLoading] = React.useState(false);
  const [pipelineCompleted, setPipelineCompleted] = React.useState(false);
  const [removeZeroQuantity, setRemoveZeroQuantity] = React.useState(true);
  const [downloadMatchesLoading, setDownloadMatchesLoading] = React.useState(false);
  const [clearMatchesLoading, setClearMatchesLoading] = React.useState(false);
  const [step8Stats, setStep8Stats] = useState(null);

  // Helper function to mark step as completed
  const markStepCompleted = (stepNumber) => {
    setCompletedSteps(prev => new Set([...prev, stepNumber]));
    
    // Auto-collapse completed steps and expand the next step
    setExpandedAccordions(prev => {
      const newExpanded = new Set(prev);
      
      // Collapse all previous completed steps
      for (let i = 1; i < stepNumber; i++) {
        newExpanded.delete(i);
      }
      
      // Special handling for Step 8 - keep it expanded for exports
      if (stepNumber === 8) {
        // Don't collapse Step 8, keep it accessible for exports
        newExpanded.add(8);
      } else {
        // Collapse current step and expand next step immediately
        newExpanded.delete(stepNumber);
        // Expand next step if it exists and is enabled
        if (stepNumber < 8) {
          newExpanded.add(stepNumber + 1);
        }
      }
      
      return newExpanded;
    });
  };

  // Helper function to handle manual accordion expand/collapse
  const handleAccordionChange = (stepNumber) => (event, isExpanded) => {
    setExpandedAccordions(prev => {
      const newExpanded = new Set(prev);
      if (isExpanded) {
        newExpanded.add(stepNumber);
      } else {
        newExpanded.delete(stepNumber);
      }
      return newExpanded;
    });
  };

  // Helper function to check if step is enabled
  const isStepEnabled = (stepNumber) => {
    if (stepNumber === 1) return true; // Step 1 always enabled
    return completedSteps.has(stepNumber - 1); // Each step enabled when previous is complete
  };

  // Step icons
  const stepIcons = [
    UploadIcon,
    FilterIcon, 
    DownloadIcon,
    CompareIcon,
    StorageIcon,
    MappingIcon,
    ProcessIcon,
    ErrorIcon
  ];

  const steps = [
    {
      id: 1,
      title: "Import Buy List Data",
      description: "Import Card Kingdom buylist data with normalized field names",
      icon: UploadIcon,
    },
    {
      id: 2, 
      title: "Process Buy List",
      description: "Process Buy List in prepare to update the matching table",
      icon: FilterIcon,
    },
    {
      id: 3,
      title: "Import All Identifiers Data", 
      description: "Load MTGJSON AllIdentifiers for direct ID matching",
      icon: DownloadIcon,
    },
    {
      id: 4,
      title: "Process MTGJSON All Identifiers",
      description: "Match cards via direct CkId → cardKingdomId lookup",
      icon: CompareIcon,
    },
    {
      id: 5,
      title: "Import SetList Data",
      description: "Download MTGJSON SetList and populate database",
      icon: StorageIcon,
    },
    {
      id: 6,
      title: "Populate/Rebuild Edition Mappings",
      description: "Create edition name → SetCode mapping table",
      icon: MappingIcon,
    },
    {
      id: 7,
      title: "Set-Level Processing", 
      description: "Batch process remaining cards by edition",
      icon: ProcessIcon,
    },
    {
      id: 8,
      title: "Unmatched Records",
      description: "Handle final unmatched cards and export options",
      icon: ErrorIcon,
    }
  ];

  // Sample data component
  const SampleDataTable = ({ data, title = "Sample Data" }) => {
    if (!data || data.length === 0 || !data[0]) return null;

    const keys = Object.keys(data[0]).slice(0, 6); // Show first 6 columns
    
    return (
      <Card variant="outlined" sx={{ mt: 2 }}>
        <CardContent>
          <Typography variant="subtitle2" gutterBottom>
            {title} (showing first {Math.min(data.length, 10)} records)
          </Typography>
          <TableContainer component={Paper} variant="outlined">
            <Table size="small">
              <TableHead>
                <TableRow>
                  {keys.map(key => (
                    <TableCell key={key}><strong>{key}</strong></TableCell>
                  ))}
                </TableRow>
              </TableHead>
              <TableBody>
                {data.slice(0, 10).map((record, index) => (
                  <TableRow key={index}>
                    {keys.map(key => (
                      <TableCell key={key}>
                        {typeof record[key] === 'object' ? 
                          JSON.stringify(record[key]) : 
                          (record[key] || '-')
                        }
                      </TableCell>
                    ))}
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </CardContent>
      </Card>
    );
  };

  // Helper function to format numbers with thousands separators
  const formatNumber = (value) => {
    if (typeof value === 'number') {
      return value.toLocaleString();
    }
    // If it's a string that looks like a number, format it
    if (typeof value === 'string' && /^\d+$/.test(value)) {
      return parseInt(value).toLocaleString();
    }
    return value;
  };

  // Statistics display component
  const StatsCard = ({ stats, title = "Statistics" }) => {
    if (!stats) return null;
    
    return (
      <Card variant="outlined" sx={{ mt: 2 }}>
        <CardContent>
          <Typography variant="subtitle2" gutterBottom>{title}</Typography>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 0.5 }}>
            {Object.entries(stats).map(([key, value]) => (
              <Typography key={key} variant="body2">
                <strong>{key.replace(/([A-Z])/g, ' $1').trim()}:</strong> {formatNumber(value)}
              </Typography>
            ))}
          </Box>
        </CardContent>
      </Card>
    );
  };

  // Loading state lookup
  const getLoadingState = (stepId) => {
    const loadingStates = {
      1: step1Loading,
      2: step2Loading, 
      3: step3Loading,
      4: step4Loading,
      5: step5Loading,
      6: step6Loading,
      7: step7Loading,
      8: step8Loading
    };
    return loadingStates[stepId] || false;
  };

  return (
    <Box>
      {/* Match List Management Section */}
      <Box sx={{ mb: 3, p: 2, bgcolor: 'rgba(25, 118, 210, 0.04)', borderRadius: 1, border: '1px solid rgba(25, 118, 210, 0.2)' }}>
        <Typography variant="h6" gutterBottom sx={{ color: 'primary.main' }}>
          Match List Management
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
          Download or clear the current MatchTable data before starting a new processing session
        </Typography>
        
        <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap' }}>
          <Button
            variant="contained"
            color="primary"
            onClick={async () => {
              setDownloadMatchesLoading(true);
              try {
                const response = await axios.post('http://localhost:5000/api/export-matches', {}, {
                  responseType: 'blob'
                });
                
                // Create blob URL and trigger download
                const blob = new Blob([response.data], {
                  type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                });
                const url = window.URL.createObjectURL(blob);
                const link = document.createElement('a');
                link.href = url;
                
                // Extract filename from response headers or use timestamped default
                const contentDisposition = response.headers['content-disposition'] || response.headers['Content-Disposition'];
                let filename = `${new Date().toISOString().slice(0, 16).replace('T', '-').replace(':', '')} Matched Records.xlsx`;
                
                if (contentDisposition) {
                  // Try multiple patterns for filename extraction
                  const patterns = [
                    /filename\*=UTF-8''([^;]+)/,
                    /filename="([^"]+)"/,
                    /filename=([^;]+)/
                  ];
                  
                  for (const pattern of patterns) {
                    const match = contentDisposition.match(pattern);
                    if (match) {
                      filename = decodeURIComponent(match[1].trim());
                      break;
                    }
                  }
                }
                
                link.setAttribute('download', filename);
                document.body.appendChild(link);
                link.click();
                link.remove();
                window.URL.revokeObjectURL(url);
                
                alert(`✅ Downloaded matched records successfully!`);
                
              } catch (error) {
                console.error('Download failed:', error);
                
                // Handle blob error response
                let errorMessage = error.message;
                if (error.response?.data instanceof Blob) {
                  try {
                    const errorText = await error.response.data.text();
                    const errorData = JSON.parse(errorText);
                    errorMessage = errorData.error || errorMessage;
                  } catch (parseError) {
                    // If we can't parse the blob, use the original error message
                  }
                }
                
                alert('Download failed: ' + errorMessage);
              } finally {
                setDownloadMatchesLoading(false);
              }
            }}
            disabled={downloadMatchesLoading}
            startIcon={downloadMatchesLoading ? <CircularProgress size={20} /> : null}
          >
            {downloadMatchesLoading ? 'Downloading...' : 'Download Current Match List'}
          </Button>
          
          <Button
            variant="outlined"
            color="error"
            onClick={async () => {
              const confirmed = window.confirm(
                '⚠️ This will permanently delete all records in the MatchTable.\n\n' +
                'This will also reset your processing progress and take you back to Step 1.\n\n' +
                'Are you sure you want to clear the current Match List?'
              );
              
              if (!confirmed) return;
              
              setClearMatchesLoading(true);
              try {
                const response = await axios.post('http://localhost:5000/api/clear-match-table');
                const data = response.data;
                
                // Reset all processing states
                setCompletedSteps(new Set());
                setExpandedAccordions(new Set([1])); // Return to step 1 expanded
                
                // Reset all step stats
                setStep1Stats(null);
                setStep2Stats(null);
                setStep3Stats(null);
                setStep4Stats(null);
                setStep5Stats(null);
                setStep6Stats(null);
                setStep7Stats(null);
                setStep8Stats(null);
                
                alert(`✅ Successfully cleared ${data.deleted_count.toLocaleString()} records from MatchTable\n\nProcessing has been reset to Step 1.`);
                
              } catch (error) {
                console.error('Clear failed:', error);
                alert('Clear failed: ' + (error.response?.data?.error || error.message));
              } finally {
                setClearMatchesLoading(false);
              }
            }}
            disabled={clearMatchesLoading}
            startIcon={clearMatchesLoading ? <CircularProgress size={20} /> : null}
          >
            {clearMatchesLoading ? 'Clearing...' : 'Clear Current Match List'}
          </Button>
        </Box>
      </Box>

      {steps.map((step, index) => {
        const StepIcon = step.icon;
        const isCompleted = completedSteps.has(step.id);
        const isEnabled = isStepEnabled(step.id);
        const isLoading = getLoadingState(step.id);
        
        return (
          <Accordion
            key={step.id}
            expanded={expandedAccordions.has(step.id)}
            onChange={handleAccordionChange(step.id)}
            disabled={!isEnabled && !isCompleted}
            sx={{
              mb: 2,
              opacity: !isEnabled && !isCompleted ? 0.5 : 1,
              '&.Mui-disabled': {
                backgroundColor: 'rgba(0, 0, 0, 0.02)'
              }
            }}
          >
            <AccordionSummary
              expandIcon={<ExpandMoreIcon />}
              sx={{
                backgroundColor: isCompleted ? 'rgba(46, 125, 50, 0.1)' : 
                                isEnabled ? 'rgba(25, 118, 210, 0.1)' : 
                                'rgba(0, 0, 0, 0.02)'
              }}
            >
              <Box sx={{ display: 'flex', alignItems: 'center', width: '100%' }}>
                <StepIcon 
                  sx={{ 
                    mr: 2, 
                    color: isCompleted ? 'success.main' : 
                           isEnabled ? 'primary.main' : 'text.disabled'
                  }} 
                />
                <Box sx={{ flexGrow: 1 }}>
                  <Typography variant="h6">
                    Step {step.id}: {step.title}
                  </Typography>
                  <Typography variant="body2" color="textSecondary">
                    {step.description}
                  </Typography>
                </Box>
                <Box sx={{ ml: 2 }}>
                  {isLoading && <CircularProgress size={24} />}
                  {isCompleted && (
                    <Chip 
                      label="Complete" 
                      color="success" 
                      size="small" 
                    />
                  )}
                  {!isCompleted && !isEnabled && (
                    <Chip 
                      label="Disabled" 
                      color="default" 
                      size="small" 
                    />
                  )}
                </Box>
              </Box>
            </AccordionSummary>
            
            <AccordionDetails>
              <Box sx={{ width: '100%' }}>
                {/* Step 1: Import Buy List Data */}
                {step.id === 1 && (
                  <Box>

                    
                    <DownloadTab 
                      onDataDownloaded={(data) => {
                        onBuylistDataChanged(data);
                        setStep1Stats({
                          'Total Records': data?.length || 0,
                          'Load Status': 'Success'
                        });
                        markStepCompleted(1);
                      }}
                      data={buylistData}
                    />
                    
                    {step1Stats && <StatsCard stats={step1Stats} />}
                    {buylistData && <SampleDataTable data={buylistData} />}
                  </Box>
                )}

                {/* Step 2: Process Buy List */}
                {step.id === 2 && (
                  <Box>
                    <Typography variant="body1" gutterBottom>
                      Clean the buylist data by removing unnecessary records
                    </Typography>
                    
                    {/* Zero Quantity Removal Option */}
                    <Box sx={{ mb: 2, p: 2, bgcolor: 'rgba(0, 0, 0, 0.04)', borderRadius: 1 }}>
                      <FormControlLabel
                        control={
                          <Checkbox
                            checked={removeZeroQuantity}
                            onChange={(e) => setRemoveZeroQuantity(e.target.checked)}
                            color="primary"
                          />
                        }
                        label="Remove Zero Quantity Items in the Buy List"
                      />
                      <Typography variant="caption" display="block" color="text.secondary" sx={{ ml: 4, mt: 0.5 }}>
                        When checked, items with 0 quantity will be removed from processing. 
                        Uncheck to include all items regardless of quantity.
                      </Typography>
                    </Box>
                    
                    <Button
                      variant="contained"
                      onClick={async () => {
                        setStep2Loading(true);
                        try {
                          const response = await axios.post('http://localhost:5000/api/process-buylist', {
                            remove_zero_quantity: removeZeroQuantity
                          });
                          const data = response.data;
                          
                          setStep2Stats({
                            'Initial Records': data.stats.initial_records,
                            'Deleted (qty=0)': data.stats.deleted_qty_zero,
                            'Deleted (existing)': data.stats.deleted_existing,
                            'Remaining Records': data.stats.remaining_records
                          });
                          
                          // Update the buylist data in parent component
                          onBuylistDataChanged(data.sample_data);
                          
                          markStepCompleted(2);
                        } catch (error) {
                          console.error('Step 2 failed:', error);
                          alert('Failed to process buylist: ' + (error.response?.data?.error || error.message));
                        } finally {
                          setStep2Loading(false);
                        }
                      }}
                      disabled={step2Loading || !buylistData}
                      startIcon={step2Loading ? <CircularProgress size={20} /> : <FilterIcon />}
                      sx={{ mb: 2 }}
                    >
                      {step2Loading ? 'Processing Buy List...' : 'Process Buy List'}
                    </Button>

                    {step2Stats && <StatsCard stats={step2Stats} />}
                    {step2Stats && buylistData && (
                      <SampleDataTable 
                        data={buylistData} 
                        title="Filtered Buy List Data" 
                      />
                    )}
                  </Box>
                )}

                {/* Step 3: Import All Identifiers Data */}
                {step.id === 3 && (
                  <Box>
                    <Typography variant="body1" gutterBottom>
                      Load MTGJSON AllIdentifiers for direct ID matching capability
                    </Typography>
                    
                    <Button
                      variant="contained"
                      onClick={async () => {
                        setStep3Loading(true);
                        try {
                          const response = await axios.post('http://localhost:5000/api/load-all-identifiers');
                          const data = response.data;
                          
                          console.log('Step 3 response:', data); // Debug logging
                          
                          // Handle response structure safely
                          const stats = data.stats || {};
                          setStep3Stats({
                            'Total Records': stats.total_records || 0,
                            'CardKingdom IDs': stats.cardkingdom_ids || 0,
                            'Columns': stats.columns ? stats.columns.length : 0,
                            'Load Status': stats.load_status || 'unknown'
                          });
                          
                          markStepCompleted(3);
                        } catch (error) {
                          console.error('Step 3 failed:', error);
                          console.error('Error response:', error.response?.data);
                          alert('Failed to load AllIdentifiers: ' + (error.response?.data?.error || error.message));
                        } finally {
                          setStep3Loading(false);
                        }
                      }}
                      disabled={step3Loading}
                      startIcon={step3Loading ? <CircularProgress size={20} /> : <DownloadIcon />}
                      sx={{ mb: 2 }}
                    >
                      {step3Loading ? 'Loading All Identifiers...' : 'Load All Identifiers'}
                    </Button>

                    {step3Stats && <StatsCard stats={step3Stats} />}
                  </Box>
                )}

                {/* Step 4: Process MTGJSON All Identifiers */}
                {step.id === 4 && (
                  <Box>
                    <Typography variant="body1" gutterBottom>
                      Direct ID matching for maximum efficiency (handles ~60% of cards)
                    </Typography>
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      Match CkId against AllIdentifiers.cardKingdomId, write matches to MatchTable, and remove from work queue
                    </Typography>
                    
                    <Button
                      variant="contained"
                      onClick={async () => {
                        setStep4Loading(true);
                        try {
                          const response = await axios.post('http://localhost:5000/api/process-identifiers');
                          const data = response.data;
                          
                          console.log('Step 4 response:', data); // Debug logging
                          
                          // Handle response structure safely
                          const stats = data.stats || {};
                          setStep4Stats({
                            'Initial Records': formatNumber(stats.initial_records || 0),
                            'Direct Matches': formatNumber(stats.direct_matches || 0),
                            'Processing Errors': formatNumber(stats.processing_errors || 0),
                            'Remaining in Queue': formatNumber(stats.remaining_in_queue || 0),
                            'Match Rate': `${stats.match_rate_percent || 0}%`,
                            'Processing Status': stats.processing_status || 'unknown'
                          });
                          
                          // Update the buylist data if it was reduced
                          if (onBuylistDataChanged && stats.remaining_in_queue !== undefined) {
                            // Trigger a refresh of the buylist data from the backend
                            try {
                              const buylistResponse = await axios.get('http://localhost:5000/api/buylist-data');
                              onBuylistDataChanged(buylistResponse.data.data);
                            } catch (error) {
                              console.error('Failed to refresh buylist data:', error);
                            }
                          }
                          
                          markStepCompleted(4);
                        } catch (error) {
                          console.error('Step 4 failed:', error);
                          console.error('Error response:', error.response?.data);
                          alert('Failed to process AllIdentifiers: ' + (error.response?.data?.error || error.message));
                        } finally {
                          setStep4Loading(false);
                        }
                      }}
                      disabled={step4Loading}
                      startIcon={step4Loading ? <CircularProgress size={20} /> : <ProcessIcon />}
                      sx={{ mb: 2 }}
                    >
                      {step4Loading ? 'Processing AllIdentifiers...' : 'Process All Identifiers'}
                    </Button>

                    {step4Stats && (
                      <>
                        <StatsCard stats={step4Stats} />
                        {step4Stats['Direct Matches'] && parseInt(step4Stats['Direct Matches'].replace(/,/g, '')) > 0 && (
                          <Alert severity="success" sx={{ mt: 2 }}>
                            Successfully matched {step4Stats['Direct Matches']} cards via direct ID matching!
                            Match rate: {step4Stats['Match Rate']}
                          </Alert>
                        )}
                      </>
                    )}
                  </Box>
                )}

                {/* Step 5: Import SetList Data */}
                {step.id === 5 && (
                  <Box>
                    <Typography variant="body1" gutterBottom>
                      Download MTGJSON SetList and populate database for edition mapping
                    </Typography>
                    
                    <Button
                      variant="contained"
                      onClick={async () => {
                        setStep5Loading(true);
                        try {
                          const response = await axios.post('http://localhost:5000/api/update-setlist', {
                            force: false
                          });
                          const data = response.data;
                          
                          console.log('Step 5 response:', data);
                          
                          setStep5Stats({
                            'Sets Loaded': data.loaded || 0,
                            'Sets Inserted': data.inserted || 0,
                            'Sets Updated': data.updated || 0,
                            'Sets Skipped': data.skipped || 0,
                            'Last Updated': data.lastUpdated ? new Date(data.lastUpdated).toLocaleString() : 'Unknown'
                          });
                          
                          markStepCompleted(5);
                        } catch (error) {
                          console.error('Step 5 failed:', error);
                          alert('Failed to load SetList: ' + (error.response?.data?.error || error.message));
                        } finally {
                          setStep5Loading(false);
                        }
                      }}
                      disabled={step5Loading}
                      startIcon={step5Loading ? <CircularProgress size={20} /> : <DownloadIcon />}
                      sx={{ mb: 2 }}
                    >
                      {step5Loading ? 'Loading SetList...' : 'Load SetList Data'}
                    </Button>

                    {step5Stats && (
                      <Box sx={{ mt: 2 }}>
                        <Typography variant="h6" gutterBottom>Statistics</Typography>
                        {Object.entries(step5Stats).map(([key, value]) => (
                          <Typography key={key} variant="body2">
                            <strong>{key}:</strong> {typeof value === 'number' ? value.toLocaleString() : value}
                          </Typography>
                        ))}
                        
                        {step5Stats['Sets Loaded'] > 0 && (
                          <Alert severity="success" sx={{ mt: 2 }}>
                            ✅ SetList data loaded successfully! Found {step5Stats['Sets Loaded'].toLocaleString()} MTG sets for edition mapping.
                          </Alert>
                        )}
                      </Box>
                    )}
                  </Box>
                )}

                {/* Step 6: Populate/Rebuild Edition Mappings */}
                {step.id === 6 && (
                  <Box>
                    <Typography variant="body1" gutterBottom>
                      Create edition name → SetCode mapping table for remaining cards
                    </Typography>
                    
                    {/* Check existing mappings first */}
                    {!step6Stats && (
                      <Button
                        variant="outlined"
                        onClick={async () => {
                          try {
                            const response = await axios.get('http://localhost:5000/api/check-mappings');
                            const data = response.data;
                            
                            setStep6Stats({
                              'Existing Mappings': data.mapping_count || 0,
                              'Has Mappings': data.has_mappings || false,
                              'Sample Mappings': data.sample_mappings || []
                            });
                          } catch (error) {
                            console.error('Failed to check mappings:', error);
                            alert('Failed to check existing mappings: ' + (error.response?.data?.error || error.message));
                          }
                        }}
                        sx={{ mb: 2, mr: 2 }}
                      >
                        Check Existing Mappings
                      </Button>
                    )}

                    {step6Stats && (
                      <Box sx={{ mb: 2 }}>
                        <Typography variant="h6" gutterBottom>Current Status</Typography>
                        <Typography variant="body2">
                          <strong>Existing Mappings:</strong> {step6Stats['Existing Mappings'].toLocaleString()}
                        </Typography>
                        
                        {step6Stats['Has Mappings'] ? (
                          <Alert severity="info" sx={{ mt: 1, mb: 2 }}>
                            Found {step6Stats['Existing Mappings'].toLocaleString()} existing edition mappings. 
                            You can use existing mappings or rebuild them.
                          </Alert>
                        ) : (
                          <Alert severity="warning" sx={{ mt: 1, mb: 2 }}>
                            No existing mappings found. You need to build mappings first.
                          </Alert>
                        )}

                        {/* Radio button options */}
                        <FormControl component="fieldset" sx={{ mb: 2 }}>
                          <FormLabel component="legend">Choose Option:</FormLabel>
                          <RadioGroup
                            value={step6Option}
                            onChange={(e) => setStep6Option(e.target.value)}
                          >
                            <FormControlLabel 
                              value="existing" 
                              control={<Radio />} 
                              label="Use existing mappings"
                              disabled={!step6Stats['Has Mappings']}
                            />
                            <FormControlLabel 
                              value="rebuild" 
                              control={<Radio />} 
                              label="Rebuild mappings (may take a few minutes)"
                            />
                          </RadioGroup>
                        </FormControl>

                        {/* Action button */}
                        <Button
                          variant="contained"
                          onClick={async () => {
                            if (step6Option === 'existing' && step6Stats['Has Mappings']) {
                              // Just mark as complete - mappings already exist
                              setStep6Stats(prev => ({
                                ...prev,
                                'Status': 'Using existing mappings',
                                'Action': 'Completed'
                              }));
                              markStepCompleted(6);
                            } else {
                              // Rebuild mappings
                              setStep6Loading(true);
                              try {
                                const response = await axios.post('http://localhost:5000/api/rebuild-mappings');
                                const data = response.data;
                                
                                console.log('Step 6 rebuild response:', data);
                                
                                setStep6Stats(prev => ({
                                  ...prev,
                                  'Mappings Created': data.mappings_created || 0,
                                  'Rebuild Time': data.rebuild_time ? new Date(data.rebuild_time).toLocaleString() : 'Unknown',
                                  'Status': 'Rebuilt successfully',
                                  'Action': 'Completed'
                                }));
                                
                                markStepCompleted(6);
                              } catch (error) {
                                console.error('Step 6 rebuild failed:', error);
                                alert('Failed to rebuild mappings: ' + (error.response?.data?.error || error.message));
                              } finally {
                                setStep6Loading(false);
                              }
                            }
                          }}
                          disabled={step6Loading}
                          startIcon={step6Loading ? <CircularProgress size={20} /> : null}
                          sx={{ mb: 2 }}
                        >
                          {step6Loading ? 'Rebuilding Mappings...' : 
                           step6Option === 'existing' ? 'Use Existing Mappings' : 'Rebuild Mappings'}
                        </Button>

                        {/* Show completion status */}
                        {step6Stats['Action'] === 'Completed' && (
                          <Alert severity="success" sx={{ mt: 2 }}>
                            ✅ Edition mappings ready! {step6Stats['Status']}
                            {step6Stats['Mappings Created'] && 
                              ` Created ${step6Stats['Mappings Created'].toLocaleString()} new mappings.`
                            }
                          </Alert>
                        )}
                      </Box>
                    )}
                  </Box>
                )}

                {/* Step 7: Set-Level Processing */}
                {step.id === 7 && (
                  <Box>
                    <Typography variant="body1" gutterBottom>
                      Batch process remaining cards by edition using MTGJSON set data
                    </Typography>
                    
                    <Typography variant="body2" sx={{ mb: 2, color: 'text.secondary' }}>
                      This will group remaining cards by edition, map to SetCodes, and match by name + collector number within each set.
                    </Typography>

                    <Button
                      variant="contained"
                      onClick={async () => {
                        setStep7Loading(true);
                        try {
                          // Start the enrichment process
                          const response = await axios.post('http://localhost:5000/api/enrich-mtgjson', {
                            limit: 'ALL',
                            dryRun: false
                          });
                          
                          const data = response.data;
                          console.log('Step 7 response:', data);
                          
                          // Set initial stats from response
                          setStep7Stats({
                            'Records Processed': data.recordsProcessed || 0,
                            'Matches Found': data.insertedToMatchTable || 0,
                            'Errors Logged': data.errorsLogged || 0,
                            'Sets Fetched': data.uniqueSetsFetched || 0,
                            'Processing Time': data.elapsedSeconds ? `${data.elapsedSeconds}s` : 'Unknown',
                            'Status': 'Completed'
                          });
                          
                          markStepCompleted(7);
                          
                        } catch (error) {
                          console.error('Step 7 failed:', error);
                          const errorMsg = error.response?.data?.error || error.message;
                          
                          // Show partial results if available
                          if (error.response?.data) {
                            const data = error.response.data;
                            setStep7Stats({
                              'Records Processed': data.recordsProcessed || 0,
                              'Matches Found': data.insertedToMatchTable || 0,
                              'Errors Logged': data.errorsLogged || 0,
                              'Sets Fetched': data.uniqueSetsFetched || 0,
                              'Status': 'Failed',
                              'Error': errorMsg
                            });
                          }
                          
                          alert('Step 7 failed: ' + errorMsg);
                        } finally {
                          setStep7Loading(false);
                        }
                      }}
                      disabled={step7Loading}
                      startIcon={step7Loading ? <CircularProgress size={20} /> : null}
                      sx={{ mb: 2 }}
                    >
                      {step7Loading ? 'Processing Sets...' : 'Start Set-Level Processing'}
                    </Button>

                    {step7Stats && (
                      <Box sx={{ mt: 2 }}>
                        <Typography variant="h6" gutterBottom>Statistics</Typography>
                        {Object.entries(step7Stats).map(([key, value]) => (
                          <Typography key={key} variant="body2">
                            <strong>{key}:</strong> {typeof value === 'number' ? value.toLocaleString() : value}
                          </Typography>
                        ))}
                        
                        {step7Stats['Status'] === 'Completed' && (
                          <Alert severity="success" sx={{ mt: 2 }}>
                            ✅ Set-level processing complete! 
                            Matched {step7Stats['Matches Found'].toLocaleString()} additional cards 
                            using {step7Stats['Sets Fetched']} unique MTGJSON sets.
                          </Alert>
                        )}
                        
                        {step7Stats['Status'] === 'Failed' && (
                          <Alert severity="error" sx={{ mt: 2 }}>
                            ❌ Processing failed: {step7Stats['Error']}
                          </Alert>
                        )}
                      </Box>
                    )}
                  </Box>
                )}

                {/* Step 8: Unmatched Records Management */}
                {step.id === 8 && (
                  <Box>
                    <Typography variant="body1" gutterBottom>
                      Handle final unmatched records and generate processing summary
                    </Typography>
                    
                    {!step8Stats && (
                      <Button
                        variant="outlined"
                        onClick={async () => {
                          try {
                            const response = await axios.get('http://localhost:5000/api/get-unmatched-records');
                            const data = response.data;
                            
                            console.log('Step 8 unmatched data:', data);
                            
                            setStep8Stats({
                              'Unmatched Records': data.unmatched_count || 0,
                              'Total Matched': data.matched_count || 0,
                              'Total Errors': data.total_errors || 0,
                              'Overall Match Rate': `${data.overall_match_rate || 0}%`,
                              'Sample Unmatched': data.sample_unmatched || [],
                              'Status': 'Loaded'
                            });
                            
                          } catch (error) {
                            console.error('Failed to get unmatched records:', error);
                            alert('Failed to get unmatched records: ' + (error.response?.data?.error || error.message));
                          }
                        }}
                        sx={{ mb: 2, mr: 2 }}
                      >
                        Get Unmatched Records
                      </Button>
                    )}

                    {step8Stats && step8Stats['Status'] === 'Loaded' && (
                      <Box sx={{ mb: 2 }}>
                        <Typography variant="h6" gutterBottom>Final Processing Summary</Typography>
                        
                        {/* Statistics Display */}
                        <Box sx={{ mb: 2 }}>
                          <Typography variant="body2">
                            <strong>Total Matched:</strong> {typeof step8Stats['Total Matched'] === 'number' ? 
                              step8Stats['Total Matched'].toLocaleString() : step8Stats['Total Matched']}
                          </Typography>
                          <Typography variant="body2">
                            <strong>Unmatched Records:</strong> {typeof step8Stats['Unmatched Records'] === 'number' ? 
                              step8Stats['Unmatched Records'].toLocaleString() : step8Stats['Unmatched Records']}
                          </Typography>
                          <Typography variant="body2">
                            <strong>Overall Match Rate:</strong> {step8Stats['Overall Match Rate']}
                          </Typography>
                          <Typography variant="body2">
                            <strong>Total Errors:</strong> {typeof step8Stats['Total Errors'] === 'number' ? 
                              step8Stats['Total Errors'].toLocaleString() : step8Stats['Total Errors']}
                          </Typography>
                        </Box>

                        {/* Sample Unmatched Records */}
                        {step8Stats['Sample Unmatched'] && step8Stats['Sample Unmatched'].length > 0 && (
                          <Box sx={{ mb: 2 }}>
                            <Typography variant="subtitle2" gutterBottom>
                              Sample Unmatched Records (first 10):
                            </Typography>
                            <SampleDataTable 
                              data={step8Stats['Sample Unmatched']} 
                              title="Unmatched Records"
                            />
                          </Box>
                        )}

                        {/* Action Buttons */}
                        <Box sx={{ mb: 2 }}>
                          {/* Export Matched Records Button */}
                          <Button
                            variant="contained"
                            color="primary"
                            onClick={async () => {
                              setMatchedExportLoading(true);
                              try {
                                const response = await axios.post('http://localhost:5000/api/export-matches', {}, {
                                  responseType: 'blob'
                                });
                                
                                // Create blob URL and trigger download
                                const blob = new Blob([response.data], {
                                  type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                                });
                                const url = window.URL.createObjectURL(blob);
                                const link = document.createElement('a');
                                link.href = url;
                                
                                // Extract filename from response headers or use timestamped default
                                const contentDisposition = response.headers['content-disposition'] || response.headers['Content-Disposition'];
                                let filename = `${new Date().toISOString().slice(0, 16).replace('T', '-').replace(':', '')} Matched Records.xlsx`;
                                
                                if (contentDisposition) {
                                  // Try multiple patterns for filename extraction
                                  const patterns = [
                                    /filename\*=UTF-8''([^;]+)/,
                                    /filename="([^"]+)"/,
                                    /filename=([^;]+)/
                                  ];
                                  
                                  for (const pattern of patterns) {
                                    const match = contentDisposition.match(pattern);
                                    if (match) {
                                      filename = decodeURIComponent(match[1].trim());
                                      break;
                                    }
                                  }
                                }
                                
                                link.setAttribute('download', filename);
                                document.body.appendChild(link);
                                link.click();
                                link.remove();
                                window.URL.revokeObjectURL(url);
                                
                                setStep8Stats(prev => ({
                                  ...prev,
                                  'Matches Export File': filename,
                                  'Matches Export Time': new Date().toLocaleString(),
                                  'Matches Exported': true
                                }));
                                
                                alert(`✅ Downloaded matched records successfully!`);
                                
                              } catch (error) {
                                console.error('Matches export failed:', error);
                                
                                // Handle blob error response
                                let errorMessage = error.message;
                                if (error.response?.data instanceof Blob) {
                                  try {
                                    const errorText = await error.response.data.text();
                                    const errorData = JSON.parse(errorText);
                                    errorMessage = errorData.error || errorMessage;
                                  } catch (parseError) {
                                    // If we can't parse the blob, use the original error message
                                  }
                                }
                                
                                alert('Matches export failed: ' + errorMessage);
                              } finally {
                                setMatchedExportLoading(false);
                              }
                            }}
                            disabled={matchedExportLoading || unmatchedExportLoading}
                            startIcon={matchedExportLoading ? <CircularProgress size={20} /> : null}
                            sx={{ mr: 2 }}
                          >
                            {matchedExportLoading ? 'Exporting...' : 'Export Matched Records'}
                          </Button>

                          {/* Export Unmatched Records Button */}
                          {step8Stats['Unmatched Records'] > 0 && (
                            <Button
                              variant="outlined"
                              onClick={async () => {
                                setUnmatchedExportLoading(true);
                                try {
                                  const response = await axios.post('http://localhost:5000/api/export-unmatched', {}, {
                                    responseType: 'blob'
                                  });
                                  
                                  // Create blob URL and trigger download
                                  const blob = new Blob([response.data], {
                                    type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                                  });
                                  const url = window.URL.createObjectURL(blob);
                                  const link = document.createElement('a');
                                  link.href = url;
                                  
                                  // Extract filename from response headers or use timestamped default
                                  const contentDisposition = response.headers['content-disposition'] || response.headers['Content-Disposition'];
                                  let filename = `${new Date().toISOString().slice(0, 16).replace('T', '-').replace(':', '')} Unmatched Records.xlsx`;
                                  
                                  if (contentDisposition) {
                                    // Try multiple patterns for filename extraction
                                    const patterns = [
                                      /filename\*=UTF-8''([^;]+)/,
                                      /filename="([^"]+)"/,
                                      /filename=([^;]+)/
                                    ];
                                    
                                    for (const pattern of patterns) {
                                      const match = contentDisposition.match(pattern);
                                      if (match) {
                                        filename = decodeURIComponent(match[1].trim());
                                        break;
                                      }
                                    }
                                  }
                                  
                                  link.setAttribute('download', filename);
                                  document.body.appendChild(link);
                                  link.click();
                                  link.remove();
                                  window.URL.revokeObjectURL(url);
                                  
                                  setStep8Stats(prev => ({
                                    ...prev,
                                    'Unmatched Export File': filename,
                                    'Unmatched Export Time': new Date().toLocaleString(),
                                    'Unmatched Exported': true
                                  }));
                                  
                                  alert(`✅ Downloaded unmatched records successfully!`);
                                  
                                } catch (error) {
                                  console.error('Unmatched export failed:', error);
                                  
                                  // Handle blob error response
                                  let errorMessage = error.message;
                                  if (error.response?.data instanceof Blob) {
                                    try {
                                      const errorText = await error.response.data.text();
                                      const errorData = JSON.parse(errorText);
                                      errorMessage = errorData.error || errorMessage;
                                    } catch (parseError) {
                                      // If we can't parse the blob, use the original error message
                                    }
                                  }
                                  
                                  alert('Unmatched export failed: ' + errorMessage);
                                } finally {
                                  setUnmatchedExportLoading(false);
                                }
                              }}
                              disabled={matchedExportLoading || unmatchedExportLoading}
                              startIcon={unmatchedExportLoading ? <CircularProgress size={20} /> : null}
                              sx={{ mr: 2 }}
                            >
                              {unmatchedExportLoading ? 'Exporting...' : 'Export Unmatched Records'}
                            </Button>
                          )}
                          
                          <Button
                            variant="contained"
                            onClick={async () => {
                              try {
                                // Log final summary
                                await axios.post('http://localhost:5000/api/log-final-summary', {
                                  unmatched_count: step8Stats['Unmatched Records'],
                                  matched_count: step8Stats['Total Matched'],
                                  total_errors: step8Stats['Total Errors'],
                                  match_rate: parseFloat(step8Stats['Overall Match Rate'].replace('%', ''))
                                });
                                
                                setStep8Stats(prev => ({
                                  ...prev,
                                  'Status': 'Complete',
                                  'Summary Logged': true
                                }));
                                
                                setPipelineCompleted(true);
                                markStepCompleted(8);
                                
                              } catch (error) {
                                console.error('Failed to log summary:', error);
                                alert('Failed to log final summary: ' + (error.response?.data?.error || error.message));
                              }
                            }}
                            disabled={pipelineCompleted}
                            color="success"
                          >
                            {pipelineCompleted ? 'Pipeline Completed ✓' : 'Complete Processing Pipeline'}
                          </Button>
                        </Box>

                        {/* Button Descriptions */}
                        <Box sx={{ mb: 2, p: 2, bgcolor: 'rgba(0, 0, 0, 0.04)', borderRadius: 1 }}>
                          <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                            <strong>Export Options:</strong>
                          </Typography>
                          <Typography variant="body2" color="text.secondary" sx={{ mb: 1, ml: 2 }}>
                            • <strong>Export Matched Records:</strong> Downloads Excel file with all {step8Stats['Total Matched']?.toLocaleString()} successfully matched cards including Card Kingdom data + MTGJSON enrichment
                          </Typography>
                          <Typography variant="body2" color="text.secondary" sx={{ mb: 1, ml: 2 }}>
                            • <strong>Export Unmatched Records:</strong> Downloads Excel file with {step8Stats['Unmatched Records']?.toLocaleString()} cards that couldn't be matched for manual review
                          </Typography>
                          <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                            <strong>Complete Processing Pipeline:</strong> Logs final statistics to backend and marks the 8-step processing workflow as officially completed
                          </Typography>
                          <Typography variant="caption" color="text.secondary" sx={{ fontStyle: 'italic' }}>
                            💡 All Excel files are saved to: backend/exports/ directory
                          </Typography>
                        </Box>

                        {/* Export Status */}
                        {step8Stats['Exported'] && (
                          <Alert severity="info" sx={{ mb: 2 }}>
                            📁 Exported to: {step8Stats['Export File']} at {step8Stats['Export Time']}
                          </Alert>
                        )}

                        {/* Completion Status */}
                        {step8Stats['Status'] === 'Complete' && (
                          <Alert severity="success" sx={{ mt: 2 }}>
                            🎉 **Processing Pipeline Complete!** 
                            <br />
                            ✅ **{step8Stats['Overall Match Rate']} overall success rate**
                            <br />
                            ✅ **{typeof step8Stats['Total Matched'] === 'number' ? 
                              step8Stats['Total Matched'].toLocaleString() : step8Stats['Total Matched']} cards successfully matched and enriched**
                            <br />
                            ✅ **Final summary logged to database**
                          </Alert>
                        )}
                      </Box>
                    )}
                  </Box>
                )}
              </Box>
            </AccordionDetails>
          </Accordion>
        );
      })}

      {/* Final Results Summary */}
      {completedSteps.size === 8 && (
        <Card sx={{ mt: 4, backgroundColor: 'rgba(46, 125, 50, 0.1)' }}>
          <CardContent>
            <Typography variant="h6" gutterBottom color="success.main">
              🎉 Processing Pipeline Complete!
            </Typography>
            <Typography variant="body1">
              All 8 steps have been completed successfully. Your Card Kingdom buylist 
              has been enhanced with MTGJSON data.
            </Typography>
          </CardContent>
        </Card>
      )}
    </Box>
  );
}

export default ProcessingPipeline;