# from .base_scraper import BaseScraper
# from outscraper import ApiClient
# import time


# class OutscraperGoogleMapsScraper(BaseScraper):
#     """
#     Outscraper API scraper - Uses official Outscraper Python SDK
#     """

#     def __init__(self, config):
#         super().__init__(config)
#         self.api_key = config['env'].get('outscraper_api_key')
#         if not self.api_key:
#             print("[WARNING] Outscraper API key not found.")
#             print("          Sign up at https://outscraper.com/ and add to .env")

#         self.api_client = ApiClient(api_key=self.api_key) if self.api_key else None

#     def scrape(self):
#         """Scrape data using Outscraper Python SDK"""
#         if not self.api_client:
#             print("[ERROR] Outscraper client not initialized (missing API key)")
#             return []

#         leads = []

#         for industry in self.config['scraping']['industries']:
#             for state in self.config['scraping']['states']:
#                 query = f"{industry.replace('_', ' ')}, USA"
#                 # print(f"   [OUTSCRAPER] Searching: {query}")

#                 try:
#                     results = self.api_client.google_maps_search(
#                         f"{industry.replace('_', ' ')} companies in {state}, USA",
#                         limit=10
#                     )
#                     print(f"{industry.replace('_', ' ')} companies in {state}, USA")
                    
#                     for result in results[0]:
#                         website = result.get("site", "")
#                         contacts = self.enrich_contacts(website)
#                         result["contacts"] = contacts

#                     with open("outscraper_results.json", "w", encoding="utf-8") as f:
#                         import json
#                         json.dump(results, f, ensure_ascii=False, indent=4)

#                     # Unwrap nested list if present
#                     if isinstance(results, list) and len(results) > 0 and isinstance(results[0], list):
#                         print("   [OUTSCRAPER] Unwrapping nested results list" )
#                         results = results[0]

#                     print(f"Results type: {type(results)}, length: {len(results) if results else 'N/A'}")

#                     if isinstance(results, list):
#                         print(f"   [OK] Received {len(results)} results")
#                         for result in results:
#                             lead = self._parse_outscraper_result(result, state)
#                             if lead:
#                                 leads.append(lead)
#                     else:
#                         print(f"   [WARNING] Unexpected result type: {type(results)}")
#                 except Exception as e:
#                     print(f"   [ERROR] API request failed: {e}")

#                 self.rate_limit(2, 3)

#         return leads

#     def enrich_contacts(self, website_url):
#         """Fetch and structure contact information (name, email, phone, title)."""
#         if not website_url:
#             return []

#         try:
#             response = self.api_client.emails_and_contacts([website_url])
#             if not response or not isinstance(response, list):
#                 return []

#             contacts_data = response[0].get("emails", [])
#             contacts = []

#             for contact in contacts_data:
#                 email = contact.get("value")
#                 full_name = contact.get("full_name", "")
#                 title = contact.get("title", "")
#                 phone_numbers = contact.get("phone_numbers", [])

#                 contacts.append({
#                     "email": email,
#                     "full_name": full_name,
#                     "title": title,
#                     "phones": phone_numbers
#                 })

#             return contacts

#         except Exception as e:
#             print(f"[ERROR] Contact enrichment failed for {website_url}: {e}")
#             return []

#     def _parse_outscraper_result(self, result, state):
#         """Parse Outscraper API result into lead data"""

#         if not isinstance(result, dict):
#             return None

#         company = result.get('name')
#         if not company:
#             return None

#         email = result.get('email', '')
#         phone = result.get('phone', '')
#         website = result.get('site', '')
#         address = result.get('full_address', '')
#         contacts = result.get('contacts', [])
#         city = result.get('city', '')
#         state_value = result.get('state') or state
#         postal_code = result.get('postal_code', '')
#         reviews = result.get('reviews', 0)
#         estimated_size = self._estimate_size_from_reviews(reviews)

#         lead_data = {
#             'name': result.get('owner_title') or '',
#             'email': email or '',
#             'title': '',
#             'company': company or '',
#             'size': str(estimated_size) or '',
#             'phone': phone or '',
#             'contacts': contacts,
#             'website': website or '',
#             'address': address or '',
#             'city': city or '',
#             'state': state_value or '',
#             'zip': postal_code or '',
#             'source_url': result.get('location_link') or '',
#         }

#         return self.build_lead(lead_data)

#     def _estimate_size_from_reviews(self, reviews_count):
#         """Estimate company size based on number of reviews"""
#         if reviews_count > 1000:
#             return 500
#         elif reviews_count > 200:
#             return 200
#         elif reviews_count > 50:
#             return 75
#         else:
#             return 50

from .base_scraper import BaseScraper
from outscraper import ApiClient
import time


class OutscraperCPRScraper(BaseScraper):
    """
    CPR Lead Generation using Outscraper API
    Includes contact enrichment to get emails
    """

    def __init__(self, config):
        super().__init__(config)
        self.api_key = config['env'].get('outscraper_api_key')
        if not self.api_key:
            print("[ERROR] Outscraper API key required for CPR scraping")
            return
        
        self.api_client = ApiClient(api_key=self.api_key)
        self.zip_codes = config['scraping']['zip_codes']
        self.industries = config['scraping']['industries']

    def scrape(self):
        """Scrape CPR leads by industry and ZIP code"""
        if not self.api_client:
            return []

        all_leads = []
        total_queries = len(self.industries) * len(self.zip_codes)
        current_query = 0

        print(f"\n[CPR SCRAPER] Starting scrape:")
        print(f"   Industries: {len(self.industries)}")
        print(f"   ZIP codes: {len(self.zip_codes)}")
        print(f"   Total queries: {total_queries}")
        print("")

        for industry in self.industries:
            for zip_code in self.zip_codes:
                current_query += 1
                
                # Build search query
                query = f"{industry} in {zip_code}"
                
                print(f"[{current_query}/{total_queries}] Searching: {query}")
                
                try:
                    # Search Google Maps via Outscraper
                    results = self.api_client.google_maps_search(
                        query=query,
                        limit=50,  # Get up to 50 results per query
                        language='en',
                        region='us'
                    )
                    
                    # Unwrap nested list if present
                    if isinstance(results, list) and len(results) > 0:
                        if isinstance(results[0], list):
                            results = results[0]
                    
                    if not results:
                        print(f"   [WARNING] No results for {query}")
                        continue
                    
                    print(f"   [OK] Found {len(results)} businesses")
                    
                    # Process each result
                    for result in results:
                        # Get basic company data
                        lead = self._parse_result(result, zip_code)
                        
                        if not lead:
                            continue
                        
                        # Enrich with contacts if website available
                        if lead['website']:
                            contacts = self._get_contacts(lead['website'])
                            lead['contacts'] = contacts
                            
                            if contacts:
                                print(f"      [CONTACTS] Found {len(contacts)} contacts for {lead['company_name'][:40]}")
                        
                        all_leads.append(lead)
                    
                    # Rate limiting
                    self.rate_limit(1, 2)
                    
                except Exception as e:
                    print(f"   [ERROR] Failed to process {query}: {e}")
                    continue

        print(f"\n[CPR SCRAPER] Complete: {len(all_leads)} total leads collected")
        return all_leads

    def _parse_result(self, result, zip_code):
        """Parse Outscraper result into lead format"""
        
        if not isinstance(result, dict):
            return None
        
        company_name = result.get('name')
        if not company_name:
            return None
        
        # Extract all relevant data
        lead_data = {
            'company': company_name,
            'website': result.get('site', ''),
            'phone': result.get('phone', ''),
            'address': result.get('street') or result.get('full_address', ''),
            'city': result.get('city', ''),
            'state': result.get('state', 'IL'),
            'zip': result.get('postal_code', zip_code),
            'name': result.get('owner_title', ''),  # May be empty
            'email': '',  # Will be filled by contact enrichment
            'title': '',  # Will be filled by contact enrichment
            'size': '',
            'source_url': result.get('location_link', ''),
            'contacts': []  # Will be populated by enrichment
        }
        
        return self.build_lead(lead_data)

    def _get_contacts(self, website):
        """
        Get contact information from website using Outscraper
        Returns list of contacts with emails, names, titles
        """
        if not website:
            return []
        
        try:
            # Call Outscraper emails_and_contacts API
            response = self.api_client.emails_and_contacts(
                [website]
            )
            
            if not response or not isinstance(response, list) or len(response) == 0:
                return []
            
            # Extract contacts
            contacts_data = response[0]
            
            if not isinstance(contacts_data, dict):
                return []
            
            emails_list = contacts_data.get('emails', [])
            
            contacts = []
            
            for email_data in emails_list:
                # Filter by job title (owners, directors, managers, HR, admins)
                title = email_data.get('title', '').lower()
                
                # Check if title matches target roles
                target_keywords = [
                    'owner', 'director', 'manager', 'administrator', 
                    'hr', 'human resources', 'operations', 'facility',
                    'executive', 'ceo', 'president', 'vp', 'vice president'
                ]
                
                is_target_role = any(keyword in title for keyword in target_keywords)
                
                # If no title, still include (might be owner)
                if not title:
                    is_target_role = True
                
                if is_target_role or not title:
                    contact = {
                        'email': email_data.get('value', ''),
                        'full_name': email_data.get('full_name', ''),
                        'title': email_data.get('title', ''),
                        'phones': email_data.get('phone_numbers', [])
                    }
                    
                    # Only add if has email
                    if contact['email']:
                        contacts.append(contact)
            
            return contacts
            
        except Exception as e:
            print(f"      [ERROR] Contact enrichment failed: {e}")
            return []

