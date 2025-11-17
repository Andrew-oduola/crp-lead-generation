# Google Places API Scraper (Legal & Compliant)
# Requires: Google Places API key from Google Cloud Console

import requests
import time
from .base_scraper import BaseScraper

class GoogleMapsScraper(BaseScraper):
    """
    Scraper for Google Places API (Legal alternative to scraping)
    
    Setup:
    1. Go to https://console.cloud.google.com/
    2. Create a project
    3. Enable "Places API (New)" or "Places API"
    4. Create API credentials
    5. Add GOOGLE_PLACES_API_KEY to .env
    """
    
    BASE_URL = "https://maps.googleapis.com/maps/api/place"
    
    def __init__(self, config):
        super().__init__(config)
        self.api_key = config['env'].get('google_places_api_key')
        
        if not self.api_key:
            print("[WARNING] Google Places API key not found. Scraper will return 0 results.")
            print("          Add GOOGLE_PLACES_API_KEY to your .env file")
    
    def scrape(self):
        """Scrape Google Places listings"""
        if not self.api_key:
            return []
        
        leads = []
        
        for industry in self.config['scraping']['industries']:
            for state in self.config['scraping']['states']:
                # Build search query
                query = self._build_query(industry, state)
                
                print(f"   [PLACES API] Searching: {query}")
                
                # Search for places
                places = self._search_places(query, state)
                
                # Get details for each place
                for place in places:
                    try:
                        lead = self._get_place_details(place, state)
                        if lead:
                            leads.append(lead)
                    except Exception as e:
                        print(f"   [ERROR] Failed to process place: {e}")
                        continue
                
                # Rate limiting
                self.rate_limit(1, 2)
        
        return leads
    
    def _build_query(self, industry, state):
        """Build search query from industry and state"""
        # Convert industry format: property_management -> property management
        industry_clean = industry.replace('_', ' ')
        
        # Build query
        query = f"{industry_clean} companies in {state}"
        
        return query
    
    def _search_places(self, query, state):
        """Search for places using Text Search API"""
        url = f"{self.BASE_URL}/textsearch/json"
        
        params = {
            'query': query,
            'key': self.api_key,
            'type': 'establishment',
            'region': 'us'  # Bias towards US results
        }
        
        all_places = []
        
        try:
            # First request
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if data.get('status') != 'OK':
                print(f"   [WARNING] API returned status: {data.get('status')}")
                return []
            
            all_places.extend(data.get('results', []))
            
            # Handle pagination (up to 3 pages max, 60 results)
            next_page_token = data.get('next_page_token')
            pages = 1
            
            while next_page_token and pages < 3:
                # Wait for next_page_token to become valid
                time.sleep(2)
                
                response = requests.get(
                    url,
                    params={'key': self.api_key, 'pagetoken': next_page_token},
                    timeout=30
                )
                
                data = response.json()
                
                if data.get('status') == 'OK':
                    all_places.extend(data.get('results', []))
                    next_page_token = data.get('next_page_token')
                    pages += 1
                else:
                    break
            
            print(f"   [PLACES API] Found {len(all_places)} places")
            return all_places
            
        except requests.exceptions.RequestException as e:
            print(f"   [ERROR] API request failed: {e}")
            return []
    
    def _get_place_details(self, place, state):
        """Get detailed information for a place"""
        place_id = place.get('place_id')
        
        if not place_id:
            return None
        
        url = f"{self.BASE_URL}/details/json"
        
        params = {
            'place_id': place_id,
            'key': self.api_key,
            'fields': 'name,formatted_address,formatted_phone_number,website,geometry,types,user_ratings_total'
        }
        
        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if data.get('status') != 'OK':
                return None
            
            result = data.get('result', {})
            
            # Parse address components
            address_parts = self._parse_address(result.get('formatted_address', ''))
            
            # Estimate company size from ratings (very rough approximation)
            ratings = result.get('user_ratings_total', 0)
            estimated_size = self._estimate_size_from_ratings(ratings)
            
            # Build lead data
            lead_data = {
                'name': '',  # Will need to extract from website or manual entry
                'email': '',  # Will need to be scraped from website separately
                'title': '',  # Not available from Places API
                'company': result.get('name', ''),
                'size': str(estimated_size),
                'phone': result.get('formatted_phone_number', ''),
                'website': result.get('website', ''),
                'address': address_parts.get('street', ''),
                'city': address_parts.get('city', ''),
                'state': address_parts.get('state', state),
                'zip': address_parts.get('zip', ''),
                'source_url': f"https://maps.google.com/?cid={place_id}",
            }
            
            return self.build_lead(lead_data)
            
        except requests.exceptions.RequestException as e:
            print(f"   [ERROR] Failed to get place details: {e}")
            return None
    
    def _parse_address(self, formatted_address):
        """Parse formatted address into components"""
        parts = {
            'street': '',
            'city': '',
            'state': '',
            'zip': ''
        }
        
        if not formatted_address:
            return parts
        
        # Split by comma
        address_parts = [p.strip() for p in formatted_address.split(',')]
        
        if len(address_parts) >= 1:
            parts['street'] = address_parts[0]
        
        if len(address_parts) >= 2:
            parts['city'] = address_parts[1]
        
        if len(address_parts) >= 3:
            # Last part usually contains state and zip
            last_part = address_parts[-1].strip()
            
            # Try to extract state and zip (e.g., "IL 60601" or "Illinois 60601")
            import re
            match = re.search(r'([A-Z]{2})\s*(\d{5})', last_part)
            
            if match:
                parts['state'] = match.group(1)
                parts['zip'] = match.group(2)
            else:
                # Just state
                parts['state'] = last_part.split()[0] if last_part else ''
        
        return parts
    
    def _estimate_size_from_ratings(self, ratings_count):
        """
        Rough estimate of company size based on Google ratings count
        More ratings typically = larger operation
        """
        if ratings_count > 500:
            return 500  # Tier 1
        elif ratings_count > 100:
            return 200  # Tier 2
        elif ratings_count > 20:
            return 75   # Tier 3
        else:
            return 50   # Small