import csv
from pathlib import Path
from datetime import datetime

class CSVExporter:
    """Export CPR leads to CSV in client's required format"""
    
    def __init__(self, config):
        self.config = config
        self.output_dir = Path(config['export']['csv']['path'])
        self.output_dir.mkdir(exist_ok=True)
    
    def export(self, leads):
        """
        Export leads to CSV
        Format: company_name, email, contact_name, title, phone, 
                website, address, city, state, zip
        """
        
        # Generate filename
        date_str = datetime.now().strftime('%Y_%m_%d')
        filename = self.config['export']['csv']['filename_format'].format(date=date_str)
        filepath = self.output_dir / filename
        
        # Define CSV headers (EXACT format client requested)
        headers = [
            'company_name',
            'email',
            'contact_name',
            'title',
            'phone',
            'website',
            'address',
            'city',
            'state',
            'zip'
        ]
        
        # Prepare rows
        rows = []
        
        for lead in leads:
            company_info = {
                'company_name': lead.get('company_name', ''),
                'website': lead.get('website', ''),
                'address': lead.get('address', ''),
                'city': lead.get('city', ''),
                'state': lead.get('state', ''),
                'zip': lead.get('zip_code', '')
            }
            
            contacts = lead.get('contacts', [])
            
            if contacts:
                # Export one row per contact
                for contact in contacts:
                    phone = contact.get('phones', [])
                    phone_str = phone[0] if phone else lead.get('phone', '')
                    
                    row = {
                        **company_info,
                        'email': contact.get('email', ''),
                        'contact_name': contact.get('full_name', ''),
                        'title': contact.get('title', ''),
                        'phone': phone_str
                    }
                    rows.append(row)
            else:
                # No contacts - use lead-level data
                row = {
                    **company_info,
                    'email': lead.get('email', ''),
                    'contact_name': lead.get('full_name', ''),
                    'title': lead.get('title', ''),
                    'phone': lead.get('phone', '')
                }
                rows.append(row)
        
        # Write CSV
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=headers, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(rows)
        
        print(f"\n[EXPORT] CSV file created: {filepath}")
        print(f"[EXPORT] Total rows exported: {len(rows)}")
        
        return str(filepath)
