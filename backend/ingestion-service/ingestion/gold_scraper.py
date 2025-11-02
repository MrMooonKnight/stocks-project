"""
Gold Price Scraper
Fetches local Pakistani gold rates from multiple sources
"""
import requests
from bs4 import BeautifulSoup
from datetime import date
import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class GoldPriceScraper:
    """Scraper for Pakistani gold prices from multiple sources."""
    
    # Primary API (if available)
    GOLD_API_URL = "https://api.rapidapi.com/gold-prices-pakistan"
    
    # Fallback sources
    SARMAYA_URL = "https://sarmaaya.pk/commodities/gold"
    ABBASI_URL = "https://abbasiandcompany.com/today-gold-rate-pakistan"
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def fetch_gold_prices(self) -> Dict:
        """
        Fetch current gold prices from primary source with fallback.
        
        Returns:
            Dictionary with gold prices in various units
        """
        # Try primary API first
        if self.api_key:
            try:
                prices = self._fetch_from_api()
                if prices:
                    return prices
            except Exception as e:
                logger.warning(f"Primary API failed: {e}")
        
        # Fallback to scraping
        try:
            prices = self._fetch_from_sarmaaya()
            if prices:
                return prices
        except Exception as e:
            logger.warning(f"Sarmaaya scraper failed: {e}")
        
        try:
            prices = self._fetch_from_abbasi()
            if prices:
                return prices
        except Exception as e:
            logger.warning(f"Abbasi scraper failed: {e}")
        
        logger.error("All gold price sources failed")
        return {}
    
    def _fetch_from_api(self) -> Optional[Dict]:
        """Fetch from RapidAPI Gold Prices Pakistan."""
        try:
            response = self.session.get(
                self.GOLD_API_URL,
                headers={'X-RapidAPI-Key': self.api_key},
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            
            # Parse API response (structure may vary)
            return {
                'price_24k_per_tola': data.get('24k_tola', 0),
                'price_24k_per_10g': data.get('24k_10g', 0),
                'price_24k_per_gram': data.get('24k_gram', 0),
                'price_22k_per_tola': data.get('22k_tola', 0),
                'source': 'api',
                'timestamp': date.today().isoformat(),
            }
        except Exception as e:
            logger.error(f"API fetch error: {e}")
            return None
    
    def _fetch_from_sarmaaya(self) -> Optional[Dict]:
        """Scrape from Sarmaaya.pk."""
        try:
            response = self.session.get(self.SARMAYA_URL, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find gold price table/elements (structure needs to be verified)
            prices = {}
            
            # Example parsing (would need adjustment based on actual HTML):
            price_elements = soup.find_all(['div', 'span'], {'class': ['gold-price', 'price']})
            
            for elem in price_elements:
                text = elem.get_text(strip=True)
                if '24K' in text or 'Tola' in text:
                    price = self._extract_price(text)
                    if 'tola' in text.lower():
                        prices['price_24k_per_tola'] = price
                    elif '10g' in text.lower() or '10 g' in text.lower():
                        prices['price_24k_per_10g'] = price
                    elif 'gram' in text.lower():
                        prices['price_24k_per_gram'] = price
            
            if prices:
                prices['source'] = 'sarmaaya'
                prices['timestamp'] = date.today().isoformat()
                return prices
            
            return None
            
        except Exception as e:
            logger.error(f"Sarmaaya scrape error: {e}")
            return None
    
    def _fetch_from_abbasi(self) -> Optional[Dict]:
        """Scrape from Abbasi and Company."""
        try:
            response = self.session.get(self.ABBASI_URL, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            prices = {}
            
            # Parse Abbasi website structure
            # (Implementation would need to match actual HTML structure)
            
            return None  # Placeholder
            
        except Exception as e:
            logger.error(f"Abbasi scrape error: {e}")
            return None
    
    def _extract_price(self, text: str) -> float:
        """Extract numeric price from text."""
        import re
        # Remove currency symbols and extract number
        price_match = re.search(r'[\d,]+\.?\d*', text.replace(',', ''))
        if price_match:
            try:
                return float(price_match.group())
            except ValueError:
                pass
        return 0.0



