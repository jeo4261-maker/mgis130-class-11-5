# Competitive Intelligence Dashboard

A professional business intelligence dashboard that tracks real-time stock performance for major technology companies. Built for deployment on Vercel with serverless architecture.

## 🎯 Business Purpose

This dashboard helps business professionals and analysts quickly assess competitive positioning by comparing stock performance across major technology companies including Apple, Microsoft, Google, Meta, and Amazon. The export functionality allows data to be easily integrated into reports and presentations.

## ✨ Features

- **Real-time Stock Data**: Fetches current stock prices from API Ninjas
- **Professional Design**: High-contrast, accessible design suitable for business presentations
- **Interactive Dashboard**: Clean table view with highest/lowest price highlighting
- **Data Export**: Download data as CSV for use in reports and spreadsheets
- **Responsive Layout**: Works seamlessly on desktop, tablet, and mobile devices
- **Loading States**: Clear feedback during data fetching
- **Error Handling**: Graceful error handling with user-friendly messages
- **WCAG AA Compliant**: Meets accessibility standards for color contrast

## 🏗️ Architecture

### Project Structure

```
├── api/
│   └── stocks.js          # Serverless function for API calls
├── index.html             # Frontend dashboard
├── package.json           # Project configuration
├── vercel.json            # Vercel deployment config
├── .env.example           # Environment variable template
└── README.md              # This file
```

### Technology Stack

- **Frontend**: Vanilla JavaScript, HTML5, CSS3
- **Backend**: Vercel Serverless Functions (Node.js)
- **API**: API Ninjas Stock Price API
- **Deployment**: Vercel Platform

## 🚀 Deployment Instructions

### Prerequisites

1. A [Vercel account](https://vercel.com/signup) (free tier available)
2. An API key from [API Ninjas](https://api-ninjas.com/) (free tier available)

### Step 1: Get API Ninjas API Key

1. Visit [https://api-ninjas.com/](https://api-ninjas.com/)
2. Sign up for a free account
3. Navigate to your profile to find your API key
4. Copy the API key for use in deployment

### Step 2: Deploy to Vercel

#### Option A: Deploy via Vercel Dashboard (Recommended)

1. Push this repository to GitHub
2. Visit [https://vercel.com/new](https://vercel.com/new)
3. Import your GitHub repository
4. Configure the project:
   - **Framework Preset**: Other
   - **Root Directory**: `./`
   - **Build Command**: (leave empty)
   - **Output Directory**: (leave empty)
5. Add Environment Variable:
   - **Key**: `API_KEY`
   - **Value**: Your API Ninjas API key
6. Click "Deploy"
7. Wait for deployment to complete (usually 30-60 seconds)
8. Visit your deployed dashboard at the provided URL

#### Option B: Deploy via Vercel CLI

1. Install Vercel CLI:
   ```bash
   npm install -g vercel
   ```

2. Login to Vercel:
   ```bash
   vercel login
   ```

3. Deploy the project:
   ```bash
   vercel
   ```

4. Follow the prompts and add your API key when requested

5. For production deployment:
   ```bash
   vercel --prod
   ```

### Step 3: Configure Environment Variables

If you didn't add the API key during deployment:

1. Go to your project in the Vercel dashboard
2. Navigate to Settings → Environment Variables
3. Add a new variable:
   - **Key**: `API_KEY`
   - **Value**: Your API Ninjas API key
   - **Environments**: Production, Preview, Development
4. Redeploy the project for changes to take effect

## 🧪 Local Development

### Setup

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd mgis130-class-11-5
   ```

2. Create a `.env` file:
   ```bash
   cp .env.example .env
   ```

3. Add your API key to `.env`:
   ```
   API_KEY=your_actual_api_key_here
   ```

4. Install Vercel CLI (if not already installed):
   ```bash
   npm install -g vercel
   ```

5. Run the development server:
   ```bash
   vercel dev
   ```

6. Open your browser to `http://localhost:3000`

## 📊 Tracked Companies

The dashboard tracks the following technology sector leaders:

| Company | Ticker | Full Name |
|---------|--------|-----------|
| Apple | AAPL | Apple Inc. |
| Microsoft | MSFT | Microsoft Corporation |
| Google | GOOGL | Alphabet Inc. (Google) |
| Meta | META | Meta Platforms Inc. |
| Amazon | AMZN | Amazon.com Inc. |

## 🎨 Design Features

- **High Contrast Colors**: Professional color scheme optimized for presentations
- **Responsive Tables**: Automatically adapts to screen size
- **Smooth Animations**: Subtle fade-in effects for data updates
- **Price Indicators**: Visual highlighting of highest (green ▲) and lowest (red ▼) prices
- **Loading States**: Clear spinner and status messages
- **Error Recovery**: User-friendly error messages with retry options

## 🔒 Security Features

- **Environment Variables**: API keys stored securely in environment variables
- **Serverless Architecture**: No exposed credentials in frontend code
- **CORS Configuration**: Proper cross-origin resource sharing setup
- **Error Handling**: Graceful degradation on API failures

## 📈 API Endpoint

### GET `/api/stocks`

Returns current stock prices for all tracked companies.

**Response Format:**
```json
{
  "success": true,
  "data": [
    {
      "ticker": "AAPL",
      "companyName": "Apple Inc.",
      "currentPrice": 178.45,
      "timestamp": "2025-01-15T10:30:00.000Z"
    }
  ],
  "timestamp": "2025-01-15T10:30:00.000Z",
  "count": 5
}
```

## 🛠️ Customization

### Adding More Companies

Edit `api/stocks.js` and add entries to the `COMPANIES` array:

```javascript
const COMPANIES = [
  { ticker: 'AAPL', name: 'Apple Inc.' },
  { ticker: 'TSLA', name: 'Tesla Inc.' },  // Add new company
  // ... more companies
];
```

### Changing Colors

Edit the CSS variables in `index.html`:

```css
:root {
  --primary-dark: #1a1a2e;
  --accent-blue: #0f4c81;
  --success-green: #00c853;
  --error-red: #ff1744;
}
```

## 📝 License

MIT License - Feel free to use this dashboard for business or personal purposes.

## 🤝 Support

For issues or questions:
- Check the API Ninjas [documentation](https://api-ninjas.com/api/stockprice)
- Review Vercel [deployment docs](https://vercel.com/docs)
- Verify your API key is correctly configured

## 🌟 Future Enhancements

Potential features for future development:
- Historical price charts
- Price change calculations (day/week/month)
- Email alerts for price thresholds
- Additional market metrics (volume, market cap)
- Custom company selection
- Dark/light theme toggle
