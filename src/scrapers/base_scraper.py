
from abc import ABC, abstractmethod
import time
import random


class BaseScraper(ABC):
    """Abstract base class for all scrapers"""
    
    def __init__(self, config):
        self.config = config
        self.name = self.__class__.__name__
        self.leads = []

    @abstractmethod
    def scrape(self):
        """Implement scraping logic in subclass"""
        pass
    
    def rate_limit(self, min_delay=1, max_delay=3):
        """Random delay to avoid rate limiting"""
        time.sleep(random.uniform(min_delay, max_delay))
    
    def build_lead(self, data):
        """Build standardized lead object with None-safe string handling"""

        def clean(value):
            return str(value or "").strip()

        return {
            'full_name': clean(data.get('name')),
            'email': clean(data.get('email')).lower(),
            'title': clean(data.get('title')),
            'company_name': clean(data.get('company')),
            'company_size': clean(data.get('size')),
            'website': clean(data.get('website')),
            'phone': clean(data.get('phone')),
            'contacts': data.get('contacts', []) or [],
            'address': clean(data.get('address')),
            'city': clean(data.get('city')),
            'state': clean(data.get('state')),
            'zip_code': clean(data.get('zip')),
            'source': self.name,
            'source_url': clean(data.get('source_url')),
        }
