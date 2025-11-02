"""
MUFAP Data Scraper
Fetches daily NAV and performance data from MUFAP website
"""
import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import date, datetime
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


class MUFAPScraper:
    """Scraper for MUFAP mutual fund data."""
    
    BASE_URL = "https://www.mufap.com.pk"
    NAV_URL = f"{BASE_URL}/Industry/IndustryStatDaily?tab=3"
    PERFORMANCE_URL = f"{BASE_URL}/Industry/IndustryStatDaily?tab=1"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def fetch_nav_data(self, target_date: date = None) -> List[Dict]:
        """
        Fetch NAV (Net Asset Value) data for all mutual funds.
        
        Args:
            target_date: Date to fetch data for (defaults to today)
        
        Returns:
            List of dictionaries containing NAV data
        """
        if target_date is None:
            target_date = date.today()
        
        try:
            logger.info(f"Fetching NAV data for {target_date}")
            response = self.session.get(self.NAV_URL, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find the NAV table (structure may vary)
            nav_data = []
            table = soup.find('table', {'class': 'table'}) or soup.find('table')
            
            if not table:
                logger.warning("No NAV table found on page")
                return nav_data
            
            rows = table.find_all('tr')[1:]  # Skip header row
            
            for row in rows:
                cells = row.find_all(['td', 'th'])
                if len(cells) >= 3:
                    try:
                        fund_name = cells[0].get_text(strip=True)
                        nav = self._parse_nav(cells[1].get_text(strip=True))
                        date_str = cells[2].get_text(strip=True) if len(cells) > 2 else target_date.isoformat()
                        
                        nav_data.append({
                            'fund_name': fund_name,
                            'nav': nav,
                            'nav_date': self._parse_date(date_str) or target_date,
                            'source_date': target_date,
                        })
                    except (ValueError, IndexError) as e:
                        logger.warning(f"Error parsing row: {e}")
                        continue
            
            logger.info(f"Fetched {len(nav_data)} NAV records")
            return nav_data
            
        except requests.RequestException as e:
            logger.error(f"Error fetching NAV data: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in fetch_nav_data: {e}")
            raise
    
    def fetch_performance_summary(self) -> List[Dict]:
        """
        Fetch performance summary data for mutual funds.
        
        Returns:
            List of dictionaries containing performance data
        """
        try:
            logger.info("Fetching performance summary data")
            response = self.session.get(self.PERFORMANCE_URL, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            performance_data = []
            table = soup.find('table') or soup.find('div', {'class': 'table-responsive'})
            
            if table:
                rows = table.find_all('tr')[1:]
                
                for row in rows:
                    cells = row.find_all(['td', 'th'])
                    if len(cells) >= 5:
                        try:
                            performance_data.append({
                                'fund_name': cells[0].get_text(strip=True),
                                'ytd_return': self._parse_percentage(cells[1].get_text(strip=True)),
                                '1_year_return': self._parse_percentage(cells[2].get_text(strip=True)),
                                '3_year_return': self._parse_percentage(cells[3].get_text(strip=True)),
                                '5_year_return': self._parse_percentage(cells[4].get_text(strip=True)),
                            })
                        except (ValueError, IndexError) as e:
                            logger.warning(f"Error parsing performance row: {e}")
                            continue
            
            logger.info(f"Fetched {len(performance_data)} performance records")
            return performance_data
            
        except requests.RequestException as e:
            logger.error(f"Error fetching performance data: {e}")
            raise
    
    def _parse_nav(self, nav_str: str) -> float:
        """Parse NAV string to float."""
        if not nav_str:
            return 0.0
        
        # Remove currency symbols and commas
        nav_str = nav_str.replace('Rs.', '').replace(',', '').strip()
        try:
            return float(nav_str)
        except ValueError:
            return 0.0
    
    def _parse_percentage(self, percent_str: str) -> float:
        """Parse percentage string to float."""
        if not percent_str:
            return 0.0
        
        percent_str = percent_str.replace('%', '').replace(',', '').strip()
        try:
            return float(percent_str)
        except ValueError:
            return 0.0
    
    def _parse_date(self, date_str: str) -> date:
        """Parse date string to date object."""
        try:
            # Try various date formats
            formats = ['%Y-%m-%d', '%d-%m-%Y', '%d/%m/%Y', '%m/%d/%Y']
            for fmt in formats:
                try:
                    return datetime.strptime(date_str, fmt).date()
                except ValueError:
                    continue
            return None
        except Exception:
            return None



