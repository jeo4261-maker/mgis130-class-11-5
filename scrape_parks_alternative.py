#!/usr/bin/env python3
"""
National Parks Alternative Scraper
Scrapes from Wikipedia (no API key required) and outputs to Google Sheets

Requirements:
    pip install requests beautifulsoup4 gspread google-auth google-auth-oauthlib google-auth-httplib2 lxml
"""

import requests
from bs4 import BeautifulSoup
import time
import json
from datetime import datetime
from typing import Dict, List, Optional
import re
import gspread
from google.oauth2.service_account import Credentials

# Configuration
RATE_LIMIT_DELAY = 5  # seconds between requests
GOOGLE_SHEET_ID = "1pZuRSn9_rENytK0qH7ZylEB2Nj9Reu3nDCzvYKcpBmk"
WIKIPEDIA_URL = "https://en.wikipedia.org/wiki/List_of_national_parks_of_the_United_States"

# NPS park codes (4-letter codes for each park)
PARK_CODES = {
    'Acadia': 'acad',
    'Arches': 'arch',
    'Badlands': 'badl',
    'Big Bend': 'bibe',
    'Biscayne': 'bisc',
    'Black Canyon of the Gunnison': 'blca',
    'Bryce Canyon': 'brca',
    'Canyonlands': 'cany',
    'Capitol Reef': 'care',
    'Carlsbad Caverns': 'cave',
    'Channel Islands': 'chis',
    'Congaree': 'cong',
    'Crater Lake': 'crla',
    'Cuyahoga Valley': 'cuva',
    'Death Valley': 'deva',
    'Denali': 'dena',
    'Dry Tortugas': 'drto',
    'Everglades': 'ever',
    'Gates of the Arctic': 'gaar',
    'Gateway Arch': 'jeff',
    'Glacier': 'glac',
    'Glacier Bay': 'glba',
    'Grand Canyon': 'grca',
    'Grand Teton': 'grte',
    'Great Basin': 'grba',
    'Great Sand Dunes': 'grsa',
    'Great Smoky Mountains': 'grsm',
    'Guadalupe Mountains': 'gumo',
    'Haleakalā': 'hale',
    'Hawaiʻi Volcanoes': 'havo',
    'Hot Springs': 'hosp',
    'Indiana Dunes': 'indu',
    'Isle Royale': 'isro',
    'Joshua Tree': 'jotr',
    'Katmai': 'katm',
    'Kenai Fjords': 'kefj',
    'Kings Canyon': 'seki',
    'Kobuk Valley': 'kova',
    'Lake Clark': 'lacl',
    'Lassen Volcanic': 'lavo',
    'Mammoth Cave': 'maca',
    'Mesa Verde': 'meve',
    'Mount Rainier': 'mora',
    'New River Gorge': 'neri',
    'North Cascades': 'noca',
    'Olympic': 'olym',
    'Petrified Forest': 'pefo',
    'Pinnacles': 'pinn',
    'Redwood': 'redw',
    'Rocky Mountain': 'romo',
    'Saguaro': 'sagu',
    'Sequoia': 'seki',
    'Shenandoah': 'shen',
    'Theodore Roosevelt': 'thro',
    'Virgin Islands': 'viis',
    'Voyageurs': 'voya',
    'White Sands': 'whsa',
    'Wind Cave': 'wica',
    'Wrangell–St. Elias': 'wrst',
    'Yellowstone': 'yell',
    'Yosemite': 'yose',
    'Zion': 'zion',
}

# Google Sheets scope
SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive'
]


class WikipediaParkscraper:
    """Scraper for National Park data from Wikipedia"""

    def __init__(self):
        """Initialize the scraper"""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Educational Research Project; Python Scraper)'
        })
        self.parks_data = []

    def fetch_wikipedia_page(self) -> Optional[BeautifulSoup]:
        """
        Fetch the Wikipedia page with national parks list

        Returns:
            BeautifulSoup object or None if failed
        """
        print(f"Fetching data from Wikipedia...")

        try:
            response = self.session.get(WIKIPEDIA_URL)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            print("✓ Successfully fetched Wikipedia page")
            return soup
        except requests.exceptions.RequestException as e:
            print(f"✗ Error fetching Wikipedia page: {e}")
            return None

    def parse_parks_table(self, soup: BeautifulSoup) -> List[Dict]:
        """
        Parse the national parks table from Wikipedia

        Args:
            soup: BeautifulSoup object

        Returns:
            List of park data dictionaries
        """
        parks = []

        # Find the main table with park data
        # Wikipedia typically has a sortable table with class "wikitable"
        tables = soup.find_all('table', {'class': 'wikitable'})

        for table in tables:
            # Check if this is the parks table (should have columns like Name, Location, etc.)
            headers = [th.get_text(strip=True) for th in table.find_all('th')]

            if any('Name' in h for h in headers):
                rows = table.find_all('tr')[1:]  # Skip header row

                for row in rows:
                    cells = row.find_all(['td', 'th'])
                    if len(cells) < 3:
                        continue

                    # Extract data from cells
                    try:
                        park_data = self.extract_park_from_row(cells)
                        if park_data:
                            parks.append(park_data)
                    except Exception as e:
                        print(f"  Warning: Error parsing row: {e}")
                        continue

        return parks

    def extract_park_from_row(self, cells) -> Optional[Dict]:
        """
        Extract park information from a table row

        Args:
            cells: List of table cells

        Returns:
            Dictionary with park data or None
        """
        # Try to extract park name (usually first cell)
        park_name = cells[0].get_text(strip=True)

        # Clean up park name (remove references like [1], [2])
        park_name = re.sub(r'\[\d+\]', '', park_name)

        # Skip if not a real park name
        if not park_name or len(park_name) < 3:
            return None

        # Extract location (state)
        location = cells[1].get_text(strip=True) if len(cells) > 1 else 'N/A'
        location = re.sub(r'\[\d+\]', '', location)

        # Extract date established
        established = 'N/A'
        if len(cells) > 2:
            date_text = cells[2].get_text(strip=True)
            # Try to extract year (4 digits)
            years = re.findall(r'\b(18\d{2}|19\d{2}|20\d{2})\b', date_text)
            if years:
                established = years[0]

        # Extract area/size
        size = 'N/A'
        if len(cells) > 3:
            area_text = cells[3].get_text(strip=True)
            # Clean up the area text
            size = re.sub(r'\[\d+\]', '', area_text)

        # Extract description (often in a later cell or from linked article)
        description = ''
        if len(cells) > 4:
            description = cells[4].get_text(strip=True)
            description = re.sub(r'\[\d+\]', '', description)

        # If no description in table, we'll fetch it from the park's page
        if not description or len(description) < 50:
            description = self.fetch_park_description(park_name)

        # Get park code for NPSHistory.com URL
        park_code = self.get_park_code(park_name)

        return {
            'Park Name': park_name,
            'State(s)': location,
            'Established Year': established,
            'Size': size,
            'Description': description[:500] + '...' if len(description) > 500 else description,
            'Wikipedia URL': f"https://en.wikipedia.org/wiki/{park_name.replace(' ', '_')}_National_Park",
            'NPSHistory.com URL': f"https://npshistory.com/publications/{park_code}/brochures/index.html",
            'NPS.gov URL': f"https://www.nps.gov/{park_code}/index.htm",
            'Park Code': park_code.upper(),
            'Scraped Date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

    def get_park_code(self, park_name: str) -> str:
        """
        Get the 4-letter park code for a park name

        Args:
            park_name: Full park name

        Returns:
            4-letter park code
        """
        # Try exact match first
        if park_name in PARK_CODES:
            return PARK_CODES[park_name]

        # Try fuzzy match (remove "National Park" and match)
        clean_name = park_name.replace(' National Park', '').strip()
        for name, code in PARK_CODES.items():
            if clean_name.lower() in name.lower() or name.lower() in clean_name.lower():
                return code

        # Generate default code (first 4 letters or first 2 of each word)
        words = clean_name.split()
        if len(words) == 1:
            return words[0][:4].lower()
        else:
            return ''.join(w[:2] for w in words[:2]).lower()

    def fetch_park_description(self, park_name: str) -> str:
        """
        Fetch detailed description from park's Wikipedia page

        Args:
            park_name: Name of the park

        Returns:
            Description text
        """
        try:
            url = f"https://en.wikipedia.org/wiki/{park_name.replace(' ', '_')}_National_Park"
            response = self.session.get(url, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Get first paragraph(s) from the article
            content = soup.find('div', {'class': 'mw-parser-output'})
            if content:
                paragraphs = content.find_all('p', recursive=False)
                for p in paragraphs:
                    text = p.get_text(strip=True)
                    # Skip short paragraphs and coordinate lines
                    if len(text) > 100 and not text.startswith('Coordinates:'):
                        return text

            return 'Description not available'

        except Exception as e:
            return f'Description not available'

    def scrape_all_parks(self) -> List[Dict]:
        """
        Scrape all national parks with rate limiting

        Returns:
            List of park data dictionaries
        """
        soup = self.fetch_wikipedia_page()
        if not soup:
            return []

        print("\nParsing parks data...")
        parks = self.parse_parks_table(soup)

        if not parks:
            print("✗ No parks found in table")
            return []

        print(f"Found {len(parks)} parks in table")
        print(f"\nFetching detailed descriptions with {RATE_LIMIT_DELAY}s delay...")

        # The parks list already has basic info, we might want to fetch more details
        for i, park in enumerate(parks, 1):
            print(f"Processing {i}/{len(parks)}: {park['Park Name']}...")

            # Rate limiting
            if i < len(parks):
                time.sleep(RATE_LIMIT_DELAY)

        self.parks_data = parks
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
        except FileNotFoundError:
            print(f"✗ Credentials file not found: {self.credentials_file}")
            print("\nTo set up Google Sheets authentication:")
            print("1. Go to https://console.cloud.google.com/")
            print("2. Create a new project or select existing one")
            print("3. Enable Google Sheets API and Google Drive API")
            print("4. Create Service Account credentials")
            print("5. Download JSON key file and save as 'credentials.json'")
            print("6. Share your Google Sheet with the service account email")
            return False
        except Exception as e:
            print(f"✗ Authentication failed: {e}")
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
                print("\n⚠ Skipping Google Sheets export (authentication failed)")
                print("  Data has been saved to JSON file instead")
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
                row = [str(park.get(header, '')) for header in headers]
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
            print("  Data has been saved to JSON file instead")
            return False


def main():
    """Main execution function"""
    print("=" * 70)
    print("National Parks Alternative Scraper (Wikipedia)")
    print("=" * 70)
    print()
    print("This scraper does NOT require an NPS API key!")
    print("Data source: Wikipedia")
    print()

    # Initialize scraper
    scraper = WikipediaParkscraper()

    # Scrape data
    parks_data = scraper.scrape_all_parks()

    if not parks_data:
        print("\n✗ No data scraped. Exiting.")
        return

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
    print()
    print("Note: To update the Google Sheet, you need to set up credentials.json")
    print("See README.md for instructions.")


if __name__ == "__main__":
    main()
