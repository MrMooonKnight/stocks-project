"""
State Bank of Pakistan (SBP) Data Scraper
Fetches official exchange rates and MTB yields
"""
import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import date, datetime
import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class SBPScraper:
    """Scraper for SBP official exchange rates and treasury bill yields."""
    
    BASE_URL = "https://www.sbp.org.pk"
    EXCHANGE_RATES_URL = f"{BASE_URL}/ecodata/rates/m2m/m2m-current.asp"
    MTB_YIELDS_URL = f"{BASE_URL}/ecodata/index2.asp"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def fetch_exchange_rates(self) -> Dict[str, float]:
        """
        Fetch official interbank exchange rates from SBP.
        
        Returns:
            Dictionary mapping currency codes to PKR rates
        """
        try:
            logger.info("Fetching exchange rates from SBP")
            response = self.session.get(self.EXCHANGE_RATES_URL, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            exchange_rates = {}
            table = soup.find('table') or soup.find('div', {'class': 'table'})
            
            if table:
                rows = table.find_all('tr')[1:]  # Skip header
                
                for row in rows:
                    cells = row.find_all(['td', 'th'])
                    if len(cells) >= 2:
                        try:
                            currency = cells[0].get_text(strip=True)
                            rate_str = cells[1].get_text(strip=True)
                            rate = self._parse_rate(rate_str)
                            
                            # Standardize currency codes
                            currency_code = self._normalize_currency_code(currency)
                            if currency_code:
                                exchange_rates[currency_code] = rate
                        except (ValueError, IndexError) as e:
                            logger.warning(f"Error parsing exchange rate row: {e}")
                            continue
            
            logger.info(f"Fetched {len(exchange_rates)} exchange rates")
            return exchange_rates
            
        except requests.RequestException as e:
            logger.error(f"Error fetching exchange rates: {e}")
            raise
    
    def fetch_mtb_yields(self) -> Dict[str, float]:
        """
        Fetch Market Treasury Bill (MTB) yields from SBP.
        These are used as risk-free rates for Sharpe Ratio calculations.
        
        Returns:
            Dictionary with MTB yields by tenor (e.g., {'3M': 0.16, '6M': 0.17})
        """
        try:
            logger.info("Fetching MTB yields from SBP")
            response = self.session.get(self.MTB_YIELDS_URL, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            yields = {}
            # SBP website structure may vary - this is a template
            # Actual implementation would need to parse the specific table structure
            
            # Example structure (would need to be adjusted based on actual HTML):
            table = soup.find('table')
            if table:
                rows = table.find_all('tr')[1:]
                for row in rows:
                    cells = row.find_all(['td', 'th'])
                    if len(cells) >= 2:
                        try:
                            tenor = cells[0].get_text(strip=True)  # e.g., "3-Month", "6-Month"
                            yield_str = cells[1].get_text(strip=True)
                            yield_value = self._parse_percentage(yield_str)
                            
                            # Normalize tenor
                            tenor_normalized = self._normalize_tenor(tenor)
                            if tenor_normalized:
                                yields[tenor_normalized] = yield_value
                        except (ValueError, IndexError) as e:
                            logger.warning(f"Error parsing MTB yield row: {e}")
                            continue
            
            logger.info(f"Fetched {len(yields)} MTB yields")
            return yields
            
        except requests.RequestException as e:
            logger.error(f"Error fetching MTB yields: {e}")
            raise
    
    def _parse_rate(self, rate_str: str) -> float:
        """Parse exchange rate string to float."""
        if not rate_str:
            return 0.0
        
        rate_str = rate_str.replace(',', '').strip()
        try:
            return float(rate_str)
        except ValueError:
            return 0.0
    
    def _parse_percentage(self, percent_str: str) -> float:
        """Parse percentage string to float."""
        if not percent_str:
            return 0.0
        
        percent_str = percent_str.replace('%', '').replace(',', '').strip()
        try:
            return float(percent_str) / 100  # Convert to decimal
        except ValueError:
            return 0.0
    
    def _normalize_currency_code(self, currency: str) -> Optional[str]:
        """Normalize currency name to ISO code."""
        currency = currency.upper()
        
        mappings = {
            'USD': 'USD',
            'US DOLLAR': 'USD',
            'EUR': 'EUR',
            'EURO': 'EUR',
            'GBP': 'GBP',
            'BRITISH POUND': 'GBP',
            'JPY': 'JPY',
            'JAPANESE YEN': 'JPY',
            'SAR': 'SAR',
            'SAUDI RIYAL': 'SAR',
            'AED': 'AED',
            'UAE DIRHAM': 'AED',
        }
        
        for key, code in mappings.items():
            if key in currency:
                return code
        
        return None
    
    def _normalize_tenor(self, tenor: str) -> Optional[str]:
        """Normalize MTB tenor to standard format."""
        tenor = tenor.upper()
        
        if '3' in tenor and 'MONTH' in tenor:
            return '3M'
        elif '6' in tenor and 'MONTH' in tenor:
            return '6M'
        elif '12' in tenor and 'MONTH' in tenor or '1' in tenor and 'YEAR' in tenor:
            return '12M'
        
        return None



