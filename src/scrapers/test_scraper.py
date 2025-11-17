from .base_scraper import BaseScraper

class TestScraper(BaseScraper):
    """Test scraper with sample property management leads"""
    
    def scrape(self):
        """Return sample test leads for Illinois property management"""
        leads = []
        
        # Sample companies (realistic test data)
        sample_companies = [
            {
                'name': 'John Smith',
                'email': 'jsmith@chicagopropertymgmt.com',
                'title': 'Property Manager',
                'company': 'Chicago Property Management LLC',
                'size': '250',
                'phone': '312-555-0101',
                'address': '123 N Michigan Ave',
                'city': 'Chicago',
                'state': 'IL',
                'zip': '60601',
                'website': 'https://example.com',
                'source_url': 'https://test-directory.com/listing1'
            },
            {
                'name': 'Sarah Johnson',
                'email': 'sjohnson@midwest-properties.com',
                'title': 'Regional Manager',
                'company': 'Midwest Properties Group',
                'size': '600',
                'phone': '312-555-0102',
                'address': '456 W Jackson Blvd',
                'city': 'Chicago',
                'state': 'IL',
                'zip': '60604',
                'website': 'https://example.com',
                'source_url': 'https://test-directory.com/listing2'
            },
            {
                'name': 'Michael Davis',
                'email': 'mdavis@lincolnparkapts.com',
                'title': 'Asset Manager',
                'company': 'Lincoln Park Apartments',
                'size': '120',
                'phone': '312-555-0103',
                'address': '789 N Clark St',
                'city': 'Chicago',
                'state': 'IL',
                'zip': '60614',
                'website': 'https://example.com',
                'source_url': 'https://test-directory.com/listing3'
            },
            {
                'name': 'Emily Wilson',
                'email': 'ewilson@naperville-residential.com',
                'title': 'Portfolio Manager',
                'company': 'Naperville Residential Services',
                'size': '85',
                'phone': '630-555-0104',
                'address': '321 S Washington St',
                'city': 'Naperville',
                'state': 'IL',
                'zip': '60540',
                'website': 'https://example.com',
                'source_url': 'https://test-directory.com/listing4'
            },
            {
                'name': 'Robert Martinez',
                'email': 'rmartinez@oakbrook-properties.com',
                'title': 'Operations Manager',
                'company': 'Oak Brook Properties Inc',
                'size': '450',
                'phone': '630-555-0105',
                'address': '555 Oakbrook Center',
                'city': 'Oak Brook',
                'state': 'IL',
                'zip': '60523',
                'website': 'https://example.com',
                'source_url': 'https://test-directory.com/listing5'
            }
        ]

        # Build leads from sample data
        for company_data in sample_companies:
            lead = self.build_lead(company_data)
            leads.append(lead)

        return leads
