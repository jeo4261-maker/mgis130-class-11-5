#!/bin/bash
# Quick start script for National Parks Scraper

echo "=========================================="
echo "National Parks Data Scraper"
echo "=========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

# Check if requirements are installed
if ! python -c "import requests" 2>/dev/null; then
    echo "Installing requirements..."
    pip install -r requirements.txt
fi

echo ""
echo "=========================================="
echo "Choose a scraper:"
echo "=========================================="
echo "1) NPS API Scraper (requires API key)"
echo "2) Wikipedia Scraper (no API key needed) - RECOMMENDED"
echo ""
read -p "Enter choice (1 or 2): " choice

case $choice in
    1)
        echo ""
        echo "Running NPS API scraper..."
        python scrape_national_parks.py
        ;;
    2)
        echo ""
        echo "Running Wikipedia scraper..."
        python scrape_parks_alternative.py
        ;;
    *)
        echo "Invalid choice. Running Wikipedia scraper (default)..."
        python scrape_parks_alternative.py
        ;;
esac

echo ""
echo "=========================================="
echo "Done!"
echo "=========================================="
