import React, { useState } from 'react';
import {
  Container,
  Typography,
  Paper,
  Box,
  AppBar,
  Toolbar,
} from '@mui/material';
import ProcessingPipeline from './components/ProcessingPipeline';

function App() {
  const [buylistData, setBuylistData] = useState(null);
  const [processedData, setProcessedData] = useState(null);

  return (
    <div>
      <AppBar position="static">
        <Toolbar>
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            MTG Buylist Enhancement Pipeline
          </Typography>
        </Toolbar>
      </AppBar>

      <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
        <Paper elevation={3} sx={{ p: 3 }}>
          <Typography variant="h4" gutterBottom align="center">
            Sequential Data Processing Workflow
          </Typography>
          <Typography variant="body1" color="textSecondary" align="center" sx={{ mb: 4 }}>
            8-step pipeline to enhance Card Kingdom buylist data with MTGJSON information
          </Typography>
          
          <ProcessingPipeline 
            buylistData={buylistData}
            onBuylistDataChanged={setBuylistData}
            processedData={processedData}
            onProcessedDataChanged={setProcessedData}
          />
        </Paper>
      </Container>
    </div>
  );
}

export default App;