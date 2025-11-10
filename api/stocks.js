/**
 * Serverless Function: Stock Price API
 *
 * Fetches real-time stock prices for major technology companies
 * from API Ninjas Stock Price endpoint.
 *
 * Deployment: Vercel Serverless Function
 * Environment Variable Required: API_KEY
 */

// Define the companies we're tracking
const COMPANIES = [
  { ticker: 'AAPL', name: 'Apple Inc.' },
  { ticker: 'MSFT', name: 'Microsoft Corporation' },
  { ticker: 'GOOGL', name: 'Alphabet Inc. (Google)' },
  { ticker: 'META', name: 'Meta Platforms Inc.' },
  { ticker: 'AMZN', name: 'Amazon.com Inc.' }
];

/**
 * Fetches stock price for a single ticker from API Ninjas
 * @param {string} ticker - Stock ticker symbol
 * @param {string} apiKey - API Ninjas API key
 * @returns {Promise<Object>} Stock price data
 */
async function fetchStockPrice(ticker, apiKey) {
  const url = `https://api.api-ninjas.com/v1/stockprice?ticker=${ticker}`;

  const response = await fetch(url, {
    headers: {
      'X-Api-Key': apiKey
    }
  });

  if (!response.ok) {
    throw new Error(`API returned status ${response.status} for ticker ${ticker}`);
  }

  const data = await response.json();
  return data;
}

/**
 * Main serverless function handler
 * Fetches all stock prices and returns formatted data
 */
export default async function handler(req, res) {
  // Set CORS headers for cross-origin requests
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');

  // Handle preflight OPTIONS request
  if (req.method === 'OPTIONS') {
    return res.status(200).end();
  }

  // Only allow GET requests
  if (req.method !== 'GET') {
    return res.status(405).json({
      error: 'Method not allowed',
      message: 'This endpoint only accepts GET requests'
    });
  }

  try {
    // Validate API key is configured
    const apiKey = process.env.API_KEY;
    if (!apiKey) {
      console.error('API_KEY environment variable is not configured');
      return res.status(500).json({
        error: 'Configuration error',
        message: 'API key is not configured on the server'
      });
    }

    // Fetch all stock prices in parallel for better performance
    const stockPromises = COMPANIES.map(async (company) => {
      try {
        const priceData = await fetchStockPrice(company.ticker, apiKey);

        return {
          ticker: company.ticker,
          companyName: company.name,
          currentPrice: priceData.price || null,
          timestamp: new Date().toISOString()
        };
      } catch (error) {
        // Log individual ticker errors but don't fail the entire request
        console.error(`Error fetching ${company.ticker}:`, error.message);

        return {
          ticker: company.ticker,
          companyName: company.name,
          currentPrice: null,
          error: `Failed to fetch data: ${error.message}`,
          timestamp: new Date().toISOString()
        };
      }
    });

    // Wait for all requests to complete
    const stockData = await Promise.all(stockPromises);

    // Return successful response with stock data
    return res.status(200).json({
      success: true,
      data: stockData,
      timestamp: new Date().toISOString(),
      count: stockData.length
    });

  } catch (error) {
    // Handle unexpected errors
    console.error('Unexpected error in stocks API:', error);

    return res.status(500).json({
      success: false,
      error: 'Internal server error',
      message: 'An unexpected error occurred while fetching stock data',
      timestamp: new Date().toISOString()
    });
  }
}
