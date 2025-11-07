import React, { useState } from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Chip,
  Alert,
  Tabs,
  Tab,
  Collapse,
  IconButton,
  TablePagination,
  TextField,
  InputAdornment,
  Grid,
} from '@mui/material';
import { 
  ExpandMore as ExpandMoreIcon, 
  ExpandLess as ExpandLessIcon,
  Search as SearchIcon 
} from '@mui/icons-material';

function TabPanel({ children, value, index, ...other }) {
  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`data-tabpanel-${index}`}
      aria-labelledby={`data-tab-${index}`}
      {...other}
    >
      {value === index && <Box>{children}</Box>}
    </div>
  );
}

function DataTable({ data, title, showAdditionalInfo = false }) {
  const [expandedRows, setExpandedRows] = useState(new Set());
  const [page, setPage] = useState(0);
  const [rowsPerPage, setRowsPerPage] = useState(25);
  const [searchTerm, setSearchTerm] = useState('');

  if (!data || !data.length) {
    return (
      <Alert severity="info">
        No data available
      </Alert>
    );
  }

  const columns = Object.keys(data[0]).filter(col => 
    showAdditionalInfo || col !== 'additional_info'
  );

  // Filter data based on search term
  const filteredData = data.filter(row => 
    Object.values(row).some(value => 
      String(value).toLowerCase().includes(searchTerm.toLowerCase())
    )
  );

  // Paginate filtered data
  const paginatedData = filteredData.slice(
    page * rowsPerPage,
    page * rowsPerPage + rowsPerPage
  );

  const toggleRowExpansion = (index) => {
    const newExpanded = new Set(expandedRows);
    if (newExpanded.has(index)) {
      newExpanded.delete(index);
    } else {
      newExpanded.add(index);
    }
    setExpandedRows(newExpanded);
  };

  const renderCellValue = (value, column) => {
    if (typeof value === 'object' && value !== null) {
      return (
        <pre style={{ 
          margin: 0, 
          fontSize: '12px', 
          maxWidth: '200px', 
          overflow: 'auto' 
        }}>
          {JSON.stringify(value, null, 2)}
        </pre>
      );
    }

    // Special formatting for Card Kingdom data
    if (column === 'CkPrice' && typeof value === 'number') {
      return `$${value.toFixed(2)}`;
    }
    if (column === 'CkFoil' && typeof value === 'boolean') {
      return <Chip label={value ? 'Foil' : 'Non-foil'} size="small" color={value ? 'primary' : 'default'} />;
    }
    if (column === 'CkRarity') {
      const rarityColors = {
        'common': 'default',
        'uncommon': 'info', 
        'rare': 'warning',
        'mythic': 'error',
        'land': 'success',
        'token': 'secondary'
      };
      return <Chip label={String(value)} size="small" color={rarityColors[String(value)] || 'default'} />;
    }

    return String(value);
  };

  const handleChangePage = (event, newPage) => {
    setPage(newPage);
  };

  const handleChangeRowsPerPage = (event) => {
    setRowsPerPage(parseInt(event.target.value, 10));
    setPage(0);
  };

  return (
    <Card>
      <CardContent>
        <Grid container spacing={2} alignItems="center" sx={{ mb: 2 }}>
          <Grid item xs={12} md={6}>
            <Typography variant="h6">
              {title}
            </Typography>
            <Typography variant="body2" color="textSecondary">
              Showing {paginatedData.length} of {filteredData.length} rows
              {searchTerm && ` (filtered from ${data.length} total)`}
            </Typography>
          </Grid>
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              size="small"
              placeholder="Search data..."
              value={searchTerm}
              onChange={(e) => {
                setSearchTerm(e.target.value);
                setPage(0); // Reset to first page when searching
              }}
              InputProps={{
                startAdornment: (
                  <InputAdornment position="start">
                    <SearchIcon />
                  </InputAdornment>
                ),
              }}
            />
          </Grid>
        </Grid>
        
        <TableContainer component={Paper} sx={{ maxHeight: 500 }}>
          <Table stickyHeader size="small">
            <TableHead>
              <TableRow>
                {showAdditionalInfo && (
                  <TableCell padding="checkbox">
                    <Typography variant="caption">Expand</Typography>
                  </TableCell>
                )}
                {columns.map((column) => (
                  <TableCell key={column}>
                    <Typography variant="subtitle2">
                      {column.replace(/_/g, ' ').toUpperCase()}
                    </Typography>
                  </TableCell>
                ))}
              </TableRow>
            </TableHead>
            <TableBody>
              {paginatedData.map((row, index) => (
                <React.Fragment key={index}>
                  <TableRow hover>
                    {showAdditionalInfo && (
                      <TableCell padding="checkbox">
                        <IconButton
                          size="small"
                          onClick={() => toggleRowExpansion(index)}
                        >
                          {expandedRows.has(index) ? <ExpandLessIcon /> : <ExpandMoreIcon />}
                        </IconButton>
                      </TableCell>
                    )}
                    {columns.map((column) => (
                      <TableCell key={column} sx={{ maxWidth: 200 }}>
                        {column === 'additional_info' ? (
                          <Chip
                            label={row[column]?.error ? 'Error' : 'Success'}
                            color={row[column]?.error ? 'error' : 'success'}
                            size="small"
                          />
                        ) : (
                          <Box sx={{ overflow: 'hidden' }}>
                            {renderCellValue(row[column], column)}
                          </Box>
                        )}
                      </TableCell>
                    ))}
                  </TableRow>
                  {showAdditionalInfo && expandedRows.has(index) && (
                    <TableRow>
                      <TableCell colSpan={columns.length + 1} sx={{ p: 0 }}>
                        <Collapse in={expandedRows.has(index)}>
                          <Box sx={{ p: 2, backgroundColor: '#f5f5f5' }}>
                            <Typography variant="subtitle2" gutterBottom>
                              Additional Information:
                            </Typography>
                            <pre style={{ 
                              fontSize: '12px', 
                              margin: 0,
                              whiteSpace: 'pre-wrap',
                              wordBreak: 'break-word'
                            }}>
                              {JSON.stringify(row.additional_info, null, 2)}
                            </pre>
                          </Box>
                        </Collapse>
                      </TableCell>
                    </TableRow>
                  )}
                </React.Fragment>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
        
        <TablePagination
          rowsPerPageOptions={[10, 25, 50, 100]}
          component="div"
          count={filteredData.length}
          rowsPerPage={rowsPerPage}
          page={page}
          onPageChange={handleChangePage}
          onRowsPerPageChange={handleChangeRowsPerPage}
        />
      </CardContent>
    </Card>
  );
}

function DataViewer({ buylistData, processedData }) {
  const [tabValue, setTabValue] = useState(0);

  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
  };

  const hasData = buylistData || processedData;

  if (!hasData) {
    return (
      <Box>
        <Typography variant="h5" gutterBottom>
          View Results
        </Typography>
        <Alert severity="info">
          No data to display. Please download and process data first.
        </Alert>
      </Box>
    );
  }

  return (
    <Box>
      <Typography variant="h5" gutterBottom>
        View Results
      </Typography>

      <Tabs value={tabValue} onChange={handleTabChange} sx={{ mb: 3 }}>
        <Tab label="Original Data" disabled={!buylistData} />
        <Tab label="Processed Data" disabled={!processedData} />
      </Tabs>

      <TabPanel value={tabValue} index={0}>
        <DataTable 
          data={buylistData?.sample_data} 
          title="Original Buylist Data"
        />
      </TabPanel>

      <TabPanel value={tabValue} index={1}>
        <DataTable 
          data={processedData?.data} 
          title="Processed Data with Additional Information"
          showAdditionalInfo={true}
        />
      </TabPanel>
    </Box>
  );
}

export default DataViewer;