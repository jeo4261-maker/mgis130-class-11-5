# National Parks Data Scraper

A Python script to scrape comprehensive data about all 63 U.S. National Parks and export to Google Sheets.

## Features

- ✅ Scrapes data from official NPS API
- ✅ Extracts: Park name, state, established year, size, description
- ✅ Respects rate limiting (5-second delays between requests)
- ✅ Includes source URLs (NPS official site + NPSHistory.com)
- ✅ Exports to Google Sheets
- ✅ Saves local JSON backup

## Data Collected

For each of the 63 National Parks:
1. **Park Name** - Official full name
2. **State(s)** - Location
3. **Established Year** - When designated as National Park
4. **Size** - Acreage/area
5. **Description** - Park overview
6. **Source URLs** - Links to NPS.gov and NPSHistory.com

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Get NPS API Key (Free)

1. Visit: https://www.nps.gov/subjects/developer/get-started.htm
2. Sign up for a free API key
3. Open `scrape_national_parks.py` and replace `YOUR_NPS_API_KEY_HERE` with your key

### 3. Set Up Google Sheets Authentication

#### Option A: Use Service Account (Recommended for automation)

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable these APIs:
   - Google Sheets API
   - Google Drive API
4. Create Service Account:
   - Go to "IAM & Admin" > "Service Accounts"
   - Click "Create Service Account"
   - Name it (e.g., "national-parks-scraper")
   - Grant it "Editor" role
   - Click "Done"
5. Create Key:
   - Click on the service account you just created
   - Go to "Keys" tab
   - Click "Add Key" > "Create new key"
   - Choose "JSON"
   - Download and save as `credentials.json` in this directory
6. Share your Google Sheet:
   - Open your Google Sheet
   - Click "Share"
   - Add the service account email (found in credentials.json: `client_email`)
   - Give it "Editor" permissions

#### Option B: Use OAuth (For personal use)

See: https://docs.gspread.org/en/latest/oauth2.html

### 4. Run the Scraper

```bash
python scrape_national_parks.py
```

Or use the alternative scraper (no API key needed):

```bash
python scrape_parks_alternative.py
```

## Alternative Scraper

The `scrape_parks_alternative.py` script:
- Does **NOT** require an NPS API key
- Scrapes from publicly available Wikipedia data
- Still respects rate limiting
- Same Google Sheets output

This is useful if you want to get started quickly without API setup.

## Output

### Google Sheets
Data is exported to: https://docs.google.com/spreadsheets/d/1pZuRSn9_rENytK0qH7ZylEB2Nj9Reu3nDCzvYKcpBmk/edit

### Local JSON
Backup saved to: `national_parks_data.json`

## Rate Limiting

The scraper respects the data source with:
- 5-second delays between each park request
- Proper error handling
- Retry logic for failed requests

## Troubleshooting

### "403 Forbidden" errors
- Check your API key is valid
- Ensure you haven't exceeded rate limits
- Try the alternative scraper

### Google Sheets authentication errors
- Verify `credentials.json` is in the same directory
- Check the service account email has access to the sheet
- Ensure Google Sheets API is enabled in Cloud Console

### "No parks found"
- Verify your API key is correct
- Check internet connection
- Try the alternative scraper

## Files

- `scrape_national_parks.py` - Main scraper using NPS API
- `scrape_parks_alternative.py` - Alternative scraper (no API key)
- `requirements.txt` - Python dependencies
- `README.md` - This file
- `credentials.json` - Google Sheets credentials (create this)
- `national_parks_data.json` - Output data (generated)

## Resources

- [NPS API Documentation](https://www.nps.gov/subjects/developer/api-documentation.htm)
- [Google Sheets API](https://developers.google.com/sheets/api)
- [NPSHistory.com](https://npshistory.com/)
- [National Parks List](https://www.nps.gov/index/parks.htm)

## Notes

**About NPSHistory.com:**
The npshistory.com website blocks automated scraping (returns 403 errors). The script includes NPSHistory.com URLs in the output for manual reference, but cannot automatically scrape from that site. The URL pattern is:
```
https://npshistory.com/publications/[park-code]/brochures/index.html
```

Example: https://npshistory.com/publications/noca/brochures/index.html (North Cascades)

**Park Codes:**
Each park has a 4-letter code (e.g., YELL = Yellowstone, GRCA = Grand Canyon, NOCA = North Cascades)

## License

This is educational/research software. Please respect the National Park Service API terms of use and rate limits.
