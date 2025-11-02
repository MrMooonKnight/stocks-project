const WebSocket = require('ws');
const express = require('express');
const http = require('http');
const axios = require('axios');
require('dotenv').config();

const app = express();
const server = http.createServer(app);
const wss = new WebSocket.Server({ server });

const PORT = process.env.PORT || 8080;
const API_BASE_URL = process.env.API_BASE_URL || 'http://localhost:8000';
const PSX_API_URL = process.env.PSX_API_URL || '';
const PSX_API_KEY = process.env.PSX_API_KEY || '';

// Store active connections and their subscriptions
const clients = new Map();

// Market data cache
const marketDataCache = {
  indices: {},
  stocks: {},
  gold: {},
  forex: {},
};

/**
 * WebSocket Server
 */
wss.on('connection', (ws, req) => {
  const clientId = generateClientId();
  const subscriptions = new Set();
  
  clients.set(clientId, {
    ws,
    subscriptions,
  });

  console.log(`Client connected: ${clientId}`);

  // Handle messages from client
  ws.on('message', (message) => {
    try {
      const data = JSON.parse(message);
      handleClientMessage(clientId, data);
    } catch (error) {
      console.error('Error parsing message:', error);
      sendError(ws, 'Invalid message format');
    }
  });

  // Handle client disconnect
  ws.on('close', () => {
    console.log(`Client disconnected: ${clientId}`);
    clients.delete(clientId);
  });

  // Handle errors
  ws.on('error', (error) => {
    console.error(`WebSocket error for client ${clientId}:`, error);
  });

  // Send welcome message
  ws.send(JSON.stringify({
    type: 'connected',
    client_id: clientId,
    message: 'Connected to real-time market data service',
  }));
});

/**
 * Handle client messages (subscribe/unsubscribe)
 */
function handleClientMessage(clientId, data) {
  const client = clients.get(clientId);
  if (!client) return;

  const { action, channels } = data;

  if (action === 'subscribe') {
    if (Array.isArray(channels)) {
      channels.forEach((channel) => {
        client.subscriptions.add(channel);
        console.log(`Client ${clientId} subscribed to: ${channel}`);
      });
    }
  } else if (action === 'unsubscribe') {
    if (Array.isArray(channels)) {
      channels.forEach((channel) => {
        client.subscriptions.delete(channel);
        console.log(`Client ${clientId} unsubscribed from: ${channel}`);
      });
    }
  }
}

/**
 * Broadcast data to subscribed clients
 */
function broadcast(channel, data) {
  const message = JSON.stringify({
    channel,
    data,
  });

  clients.forEach((client, clientId) => {
    if (client.subscriptions.has(channel) && client.ws.readyState === WebSocket.OPEN) {
      try {
        client.ws.send(message);
      } catch (error) {
        console.error(`Error sending to client ${clientId}:`, error);
      }
    }
  });
}

/**
 * Fetch PSX market data
 */
async function fetchPSXData() {
  if (!PSX_API_URL || !PSX_API_KEY) {
    console.warn('PSX API credentials not configured');
    return;
  }

  try {
    // Example: Fetch KSE-100 index
    const response = await axios.get(`${PSX_API_URL}/indices/kse-100`, {
      headers: {
        'Authorization': `Bearer ${PSX_API_KEY}`,
      },
      timeout: 5000,
    });

    const indexData = response.data;
    
    // Update cache and broadcast
    marketDataCache.indices['KSE-100'] = indexData;
    broadcast('ticker:PSX:KSE-100', {
      value: indexData.current_value || indexData.price,
      change: indexData.change || 0,
      changePercent: indexData.change_percent || 0,
      timestamp: new Date().toISOString(),
    });

    // Fetch individual stock prices if needed
    // This would be done based on active subscriptions
  } catch (error) {
    console.error('Error fetching PSX data:', error.message);
  }
}

/**
 * Fetch gold prices
 */
async function fetchGoldPrices() {
  try {
    // Example: Fetch from Gold Prices Pakistan API
    const response = await axios.get('https://api.example.com/gold-prices-pakistan', {
      timeout: 5000,
    });

    const goldData = response.data;
    
    marketDataCache.gold['24K'] = goldData;
    broadcast('commodity:gold:24K', {
      price_per_tola: goldData.price_per_tola,
      price_per_10g: goldData.price_per_10g,
      price_per_gram: goldData.price_per_gram,
      timestamp: new Date().toISOString(),
    });
  } catch (error) {
    console.error('Error fetching gold prices:', error.message);
  }
}

/**
 * Periodic data updates
 */
function startDataFeeds() {
  // Update PSX data every 5 seconds during market hours
  setInterval(fetchPSXData, 5000);
  
  // Update gold prices every minute
  setInterval(fetchGoldPrices, 60000);
  
  // Initial fetch
  fetchPSXData();
  fetchGoldPrices();
}

/**
 * Generate unique client ID
 */
function generateClientId() {
  return `client_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
}

/**
 * Send error message to client
 */
function sendError(ws, message) {
  ws.send(JSON.stringify({
    type: 'error',
    message,
  }));
}

// Health check endpoint
app.get('/health', (req, res) => {
  res.json({
    status: 'ok',
    clients: clients.size,
    timestamp: new Date().toISOString(),
  });
});

// Start data feeds
startDataFeeds();

// Start server
server.listen(PORT, () => {
  console.log(`Real-time service running on port ${PORT}`);
  console.log(`WebSocket endpoint: ws://localhost:${PORT}/live`);
});



