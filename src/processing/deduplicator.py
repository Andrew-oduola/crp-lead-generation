
# import sqlite3
# import hashlib
# from pathlib import Path

# class Deduplicator:
#     """Deduplicate leads using SQLite"""
    
#     def __init__(self):
#         self.db_path = Path(__file__).parent.parent.parent / 'data' / 'leads.db'
#         self.db_path.parent.mkdir(exist_ok=True)
#         self._init_db()
    
#     def _init_db(self):
#         """Initialize SQLite database"""
#         conn = sqlite3.connect(self.db_path)
#         cursor = conn.cursor()
        
#         cursor.execute('''
#             CREATE TABLE IF NOT EXISTS seen_leads (
#                 email_hash TEXT PRIMARY KEY,
#                 company_hash TEXT,
#                 first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
#             )
#         ''')
        
#         conn.commit()
#         conn.close()
    
#     def deduplicate(self, leads):
#         """Remove duplicate leads"""
#         unique_leads = []
#         conn = sqlite3.connect(self.db_path)
#         cursor = conn.cursor()
        
#         for lead in leads:
#             email_hash = self._hash_email(lead.get('email', ''))
#             company_hash = self._hash_company(lead.get('company_name', ''))
            
#             # Check if we've seen this lead before
#             cursor.execute(
#                 'SELECT email_hash FROM seen_leads WHERE email_hash = ?',
#                 (email_hash,)
#             )
            
#             if cursor.fetchone() is None:
#                 # New lead - add to database
#                 cursor.execute(
#                     'INSERT INTO seen_leads (email_hash, company_hash) VALUES (?, ?)',
#                     (email_hash, company_hash)
#                 )
#                 unique_leads.append(lead)
        
#         conn.commit()
#         conn.close()
        
#         return unique_leads
    
#     def _hash_email(self, email):
#         """Create hash of email"""
#         return hashlib.md5(email.lower().encode()).hexdigest()
    
#     def _hash_company(self, company):
#         """Create hash of company name"""
#         return hashlib.md5(company.lower().encode()).hexdigest()


# the version aboove uses only email for deduplication but won't work with google places scraper

# import sqlite3
# import hashlib
# from pathlib import Path


# class Deduplicator:
#     """Deduplicate leads using SQLite"""
    
#     def __init__(self):
#         self.db_path = Path(__file__).parent.parent.parent / 'data' / 'leads.db'
#         self.db_path.parent.mkdir(exist_ok=True)
#         self._init_db()
    
#     def _init_db(self):
#         """Initialize SQLite database"""
#         conn = sqlite3.connect(self.db_path)
#         cursor = conn.cursor()
        
#         cursor.execute('''
#             CREATE TABLE IF NOT EXISTS seen_leads (
#                 lead_hash TEXT PRIMARY KEY,
#                 email_hash TEXT,
#                 company_hash TEXT,
#                 first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
#             )
#         ''')
        
#         conn.commit()
#         conn.close()
    
#     def deduplicate(self, leads):
#         """Remove duplicate leads based on multiple criteria"""
#         unique_leads = []
#         conn = sqlite3.connect(self.db_path)
#         cursor = conn.cursor()
        
#         for lead in leads:
#             # Create composite hash based on available data
#             lead_hash = self._create_lead_hash(lead)
            
#             # Check if we've seen this lead before
#             cursor.execute(
#                 'SELECT lead_hash FROM seen_leads WHERE lead_hash = ?',
#                 (lead_hash,)
#             )
            
#             if cursor.fetchone() is None:
#                 # New lead - add to database
#                 email_hash = self._hash_email(lead.get('email', ''))
#                 company_hash = self._hash_company(lead.get('company_name', ''))
                
#                 cursor.execute(
#                     'INSERT INTO seen_leads (lead_hash, email_hash, company_hash) VALUES (?, ?, ?)',
#                     (lead_hash, email_hash, company_hash)
#                 )
#                 unique_leads.append(lead)
        
#         conn.commit()
#         conn.close()
        
#         return unique_leads
    
#     def _create_lead_hash(self, lead):
#         """
#         Create unique hash from multiple fields
#         Uses: company name + phone + address (more reliable than just email)
#         """
#         # Collect identifying information
#         identifiers = []
        
#         # Company name (primary identifier)
#         company = lead.get('company_name', '').lower().strip()
#         if company:
#             identifiers.append(company)
        
#         # Phone number (secondary identifier)
#         phone = lead.get('phone', '').strip()
#         if phone:
#             # Normalize phone: remove spaces, dashes, parentheses
#             phone_clean = ''.join(c for c in phone if c.isdigit())
#             if phone_clean:
#                 identifiers.append(phone_clean)
        
#         # Address (tertiary identifier)
#         address = lead.get('address', '').lower().strip()
#         if address:
#             identifiers.append(address)
        
#         # Email (if available)
#         email = lead.get('email', '').lower().strip()
#         if email:
#             identifiers.append(email)
        
#         # If no identifiers, use source URL as last resort
#         if not identifiers:
#             source_url = lead.get('source_url', '').strip()
#             if source_url:
#                 identifiers.append(source_url)
        
#         # Create composite hash
#         composite_string = '|'.join(identifiers)
#         return hashlib.md5(composite_string.encode()).hexdigest()
    
#     def _hash_email(self, email):
#         """Create hash of email"""
#         if not email:
#             return ''
#         return hashlib.md5(email.lower().strip().encode()).hexdigest()
    
#     def _hash_company(self, company):
#         """Create hash of company name"""
#         if not company:
#             return ''
#         return hashlib.md5(company.lower().strip().encode()).hexdigest()



import sqlite3
import hashlib
from pathlib import Path

class Deduplicator:
    """Deduplicate leads - one email per person"""
    
    def __init__(self):
        self.db_path = Path(__file__).parent.parent.parent / 'data' / 'leads.db'
        self.db_path.parent.mkdir(exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        """Initialize SQLite database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS seen_emails (
                email_hash TEXT PRIMARY KEY,
                email TEXT,
                company_name TEXT,
                first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS seen_companies (
                company_hash TEXT PRIMARY KEY,
                company_name TEXT,
                first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def deduplicate(self, leads):
        """
        Remove duplicate leads based on email addresses
        Rules:
        - One email per person (no duplicate emails)
        - Multiple people from same company allowed (different emails)
        """
        unique_leads = []
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for lead in leads:
            # Check contacts first
            contacts = lead.get('contacts', [])
            
            if contacts:
                # Process each contact separately
                unique_contacts = []
                
                for contact in contacts:
                    email = contact.get('email', '').strip().lower()
                    
                    if not email:
                        continue
                    
                    email_hash = self._hash_text(email)
                    
                    # Check if email already seen
                    cursor.execute(
                        'SELECT email FROM seen_emails WHERE email_hash = ?',
                        (email_hash,)
                    )
                    
                    if cursor.fetchone() is None:
                        # New email - add to database
                        cursor.execute(
                            'INSERT INTO seen_emails (email_hash, email, company_name) VALUES (?, ?, ?)',
                            (email_hash, email, lead.get('company_name', ''))
                        )
                        unique_contacts.append(contact)
                
                # If we have unique contacts, add lead with those contacts
                if unique_contacts:
                    lead['contacts'] = unique_contacts
                    unique_leads.append(lead)
            
            else:
                # No contacts - check main lead email
                email = lead.get('email', '').strip().lower()
                
                if email:
                    email_hash = self._hash_text(email)
                    
                    cursor.execute(
                        'SELECT email FROM seen_emails WHERE email_hash = ?',
                        (email_hash,)
                    )
                    
                    if cursor.fetchone() is None:
                        cursor.execute(
                            'INSERT INTO seen_emails (email_hash, email, company_name) VALUES (?, ?, ?)',
                            (email_hash, email, lead.get('company_name', ''))
                        )
                        unique_leads.append(lead)
                else:
                    # No email at all - check by company+phone to avoid complete duplicates
                    composite = f"{lead.get('company_name', '')}|{lead.get('phone', '')}"
                    composite_hash = self._hash_text(composite)
                    
                    cursor.execute(
                        'SELECT company_hash FROM seen_companies WHERE company_hash = ?',
                        (composite_hash,)
                    )
                    
                    if cursor.fetchone() is None:
                        cursor.execute(
                            'INSERT INTO seen_companies (company_hash, company_name) VALUES (?, ?)',
                            (composite_hash, lead.get('company_name', ''))
                        )
                        unique_leads.append(lead)

        conn.commit()
        conn.close()

        return unique_leads

    def _hash_text(self, text):
        """Create hash of text"""
        if not text:
            return hashlib.md5(b'empty').hexdigest()
        return hashlib.md5(text.encode()).hexdigest()
