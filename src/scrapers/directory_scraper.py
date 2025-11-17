import requests
from bs4 import BeautifulSoup
from .base_scraper import BaseScraper

class DirectoryScraper(BaseScraper):
    """
    Scraper for industry directories (IREM, BOMA)
    """
    
    IREM_URL = "https://www.irem.org/find-a-company"
    
    def scrape(self):
        """Scrape directory listings"""
        leads = []
        
        # Check which directories are enabled
        if self.config['scraping']['sources'].get('irem_directory'):
            leads.extend(self.scrape_irem())
        
        if self.config['scraping']['sources'].get('boma_directory'):
            leads.extend(self.scrape_boma())
        
        return leads
    
    def scrape_irem(self):
        """Scrape IREM directory"""
        leads = []
        
        for state in self.config['scraping']['states']:
            try:
                # Example implementation (adjust based on actual site structure)
                params = {'state': state}
                response = requests.get(self.IREM_URL, params=params, timeout=30)
                
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Parse listings (adjust selectors based on actual HTML)
                    listings = soup.find_all('div', class_='company-listing')
                    
                    for listing in listings:
                        lead = self.parse_irem_listing(listing)
                        if lead:
                            leads.append(lead)
                
                self.rate_limit()
                
            except Exception as e:
                print(f"Error scraping IREM for {state}: {e}")
        
        return leads
    
    def parse_irem_listing(self, listing):
        """Parse individual IREM listing"""
        try:
            data = {
                'company': listing.find('h3', class_='company-name').text,
                'address': listing.find('div', class_='address').text,
                'phone': listing.find('a', class_='phone').text,
                'website': listing.find('a', class_='website')['href'],
                'source_url': self.IREM_URL,
            }
            
            # Extract email if available
            email_tag = listing.find('a', href=lambda x: x and 'mailto:' in x)
            if email_tag:
                data['email'] = email_tag['href'].replace('mailto:', '')
            
            return self.build_lead(data)
            
        except Exception as e:
            return None
    
    def scrape_boma(self):
        """Scrape BOMA directory"""
        # Similar implementation for BOMA
        return []