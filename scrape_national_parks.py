#!/usr/bin/env python3
"""
National Parks Data Scraper
Scrapes data from the official NPS API and outputs to Google Sheets

Requirements:
    pip install requests gspread google-auth google-auth-oauthlib google-auth-httplib2
"""

import requests
import time
import json
from datetime import datetime
from typing import Dict, List, Optional
import gspread
from google.oauth2.service_account import Credentials

# Configuration
NPS_API_KEY = "YOUR_NPS_API_KEY_HERE"  # Get free key from https://www.nps.gov/subjects/developer/get-started.htm
NPS_API_BASE_URL = "https://developer.nps.gov/api/v1"
RATE_LIMIT_DELAY = 5  # seconds between requests
GOOGLE_SHEET_ID = "1pZuRSn9_rENytK0qH7ZylEB2Nj9Reu3nDCzvYKcpBmk"

# Google Sheets scope
SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive'
]


class NationalParkScraper:
    """Scraper for National Park Service data"""

    def __init__(self, api_key: str):
        """
        Initialize the scraper

        Args:
            api_key: NPS API key
        """
        self.api_key = api_key
        self.session = requests.Session()
        self.parks_data = []

    def get_all_parks(self) -> List[Dict]:
        """
        Fetch all national parks from the NPS API

        Returns:
            List of park data dictionaries
        """
        print("Fetching national parks from NPS API...")

        url = f"{NPS_API_BASE_URL}/parks"
        params = {
            'api_key': self.api_key,
            'limit': 500,  # Get all parks in one request
            'parkCode': '',  # Empty to get all
        }

        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            data = response.json()

            # Filter only National Parks (not monuments, historic sites, etc.)
            all_parks = data.get('data', [])
            national_parks = [
                park for park in all_parks
                if 'National Park' in park.get('designation', '') and
                   park.get('designation', '') == 'National Park'
            ]

            print(f"Found {len(national_parks)} National Parks")
            return national_parks

        except requests.exceptions.RequestException as e:
            print(f"Error fetching parks: {e}")
            return []

    def extract_park_info(self, park: Dict) -> Dict:
        """
        Extract required information from park data

        Args:
            park: Raw park data from API

        Returns:
            Formatted park information dictionary
        """
        # Extract state(s)
        states = park.get('states', 'N/A')

        # Extract establishment year - try to parse from description or other fields
        established_year = 'N/A'
        designation_date = park.get('designation', '')

        # Try to extract year from various description fields
        description = park.get('description', '')
        if 'established' in description.lower():
            # Try to find a year (4 digits starting with 18 or 19 or 20)
            import re
            years = re.findall(r'\b(18\d{2}|19\d{2}|20\d{2})\b', description)
            if years:
                established_year = years[0]

        # Extract size/area - try to find acreage in description
        size = 'N/A'
        if 'acres' in description.lower():
            import re
            acres = re.findall(r'([\d,]+)\s*acres', description, re.IGNORECASE)
            if acres:
                size = f"{acres[0]} acres"

        # Build source URLs
        park_code = park.get('parkCode', '').lower()
        nps_url = park.get('url', 'N/A')
        npshistory_url = f"https://npshistory.com/publications/{park_code}/brochures/index.html"

        return {
            'Park Name': park.get('fullName', 'N/A'),
            'State(s)': states,
            'Established Year': established_year,
            'Size': size,
            'Description': description[:500] + '...' if len(description) > 500 else description,
            'NPS Official URL': nps_url,
            'NPSHistory.com URL': npshistory_url,
            'Park Code': park.get('parkCode', 'N/A'),
            'Scraped Date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

    def scrape_all_parks(self) -> List[Dict]:
        """
        Scrape all national parks with rate limiting

        Returns:
            List of formatted park data
        """
        parks = self.get_all_parks()

        print(f"\nProcessing {len(parks)} parks with {RATE_LIMIT_DELAY}s delay between requests...")

        for i, park in enumerate(parks, 1):
            print(f"Processing {i}/{len(parks)}: {park.get('fullName', 'Unknown')}...")

            park_info = self.extract_park_info(park)
            self.parks_data.append(park_info)

            # Rate limiting - delay between requests
            if i < len(parks):  # Don't delay after last park
                time.sleep(RATE_LIMIT_DELAY)

        print(f"\n✓ Successfully processed {len(self.parks_data)} parks")
        return self.parks_data

    def save_to_json(self, filename: str = 'national_parks_data.json'):
        """Save scraped data to JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.parks_data, f, indent=2, ensure_ascii=False)
        print(f"✓ Data saved to {filename}")


class GoogleSheetsExporter:
    """Export data to Google Sheets"""

    def __init__(self, credentials_file: str = 'credentials.json'):
        """
        Initialize Google Sheets client

        Args:
            credentials_file: Path to Google service account credentials JSON
        """
        self.credentials_file = credentials_file
        self.client = None

    def authenticate(self):
        """Authenticate with Google Sheets API"""
        try:
            creds = Credentials.from_service_account_file(
                self.credentials_file,
                scopes=SCOPES
            )
            self.client = gspread.authorize(creds)
            print("✓ Successfully authenticated with Google Sheets")
            return True
        except Exception as e:
            print(f"✗ Authentication failed: {e}")
            print("\nTo set up Google Sheets authentication:")
            print("1. Go to https://console.cloud.google.com/")
            print("2. Create a new project or select existing one")
            print("3. Enable Google Sheets API and Google Drive API")
            print("4. Create Service Account credentials")
            print("5. Download JSON key file and save as 'credentials.json'")
            print("6. Share your Google Sheet with the service account email")
            return False

    def export_to_sheet(self, data: List[Dict], sheet_id: str):
        """
        Export data to Google Sheet

        Args:
            data: List of park data dictionaries
            sheet_id: Google Sheets ID
        """
        if not self.client:
            if not self.authenticate():
                return False

        try:
            # Open the spreadsheet
            sheet = self.client.open_by_key(sheet_id)

            # Use first worksheet or create new one
            try:
                worksheet = sheet.worksheet('National Parks Data')
            except:
                worksheet = sheet.add_worksheet(
                    title='National Parks Data',
                    rows=100,
                    cols=20
                )

            # Clear existing data
            worksheet.clear()

            # Prepare data for bulk update
            if not data:
                print("No data to export")
                return False

            # Headers
            headers = list(data[0].keys())

            # Convert data to rows
            rows = [headers]
            for park in data:
                row = [park.get(header, '') for header in headers]
                rows.append(row)

            # Update sheet
            worksheet.update('A1', rows)

            # Format header row
            worksheet.format('A1:Z1', {
                'textFormat': {'bold': True},
                'backgroundColor': {'red': 0.2, 'green': 0.6, 'blue': 0.9}
            })

            print(f"✓ Successfully exported {len(data)} parks to Google Sheets")
            print(f"   View at: https://docs.google.com/spreadsheets/d/{sheet_id}/edit")
            return True

        except Exception as e:
            print(f"✗ Error exporting to Google Sheets: {e}")
            return False


def main():
    """Main execution function"""
    print("=" * 70)
    print("National Parks Data Scraper")
    print("=" * 70)
    print()

    # Check if API key is set
    if NPS_API_KEY == "YOUR_NPS_API_KEY_HERE":
        print("⚠ WARNING: NPS API key not set!")
        print("\nTo get a free API key:")
        print("1. Visit: https://www.nps.gov/subjects/developer/get-started.htm")
        print("2. Sign up for an API key (it's free!)")
        print("3. Replace 'YOUR_NPS_API_KEY_HERE' in this script with your key")
        print("\nContinuing anyway (may fail)...")
        print()

    # Initialize scraper
    scraper = NationalParkScraper(NPS_API_KEY)

    # Scrape data
    parks_data = scraper.scrape_all_parks()

    # Save to JSON backup
    scraper.save_to_json()

    # Export to Google Sheets
    print("\n" + "=" * 70)
    print("Exporting to Google Sheets")
    print("=" * 70)
    print()

    exporter = GoogleSheetsExporter()
    exporter.export_to_sheet(parks_data, GOOGLE_SHEET_ID)

    print("\n" + "=" * 70)
    print("Scraping Complete!")
    print("=" * 70)
    print(f"Total parks processed: {len(parks_data)}")
    print(f"Data saved to: national_parks_data.json")
    print(f"Google Sheet: https://docs.google.com/spreadsheets/d/{GOOGLE_SHEET_ID}/edit")


if __name__ == "__main__":
    main()
