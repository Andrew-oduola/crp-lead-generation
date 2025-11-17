import re
import dns.resolver
import requests
from email_validator import validate_email, EmailNotValidError

class EmailVerifier:
    """Email verification with multiple modes"""
    
    DISPOSABLE_DOMAINS = [
        'tempmail.com', 'guerrillamail.com', '10minutemail.com',
        'throwaway.email', 'mailinator.com', 'sharklasers.com'
    ]
    
    def __init__(self, config):
        self.config = config
        self.mode = config['verification']['mode']
        self.api_key = config['env'].get('neverbounce_api_key')
    
    def verify_batch(self, leads):
        """Verify emails for batch of leads"""
        verified_leads = []
        
        for lead in leads:
            email = lead.get('email', '')
            
            if not email:
                lead['email_status'] = 'missing'
                verified_leads.append(lead)
                continue
            
            # Choose verification method
            if self.mode == 'basic':
                status = self.verify_basic(email)
            elif self.mode == 'api':
                status = self.verify_api(email)
            else:
                status = 'unknown'
            
            lead['email_status'] = status
            verified_leads.append(lead)
        
        return verified_leads
    
    def verify_basic(self, email):
        """Basic email verification (no API)"""
        
        # 1. Syntax validation
        if not self.is_valid_syntax(email):
            return 'invalid'
        
        # 2. Disposable domain check
        if self.is_disposable(email):
            return 'invalid'
        
        # 3. MX record check
        if not self.has_mx_record(email):
            return 'invalid'
        
        return 'valid'
    
    def is_valid_syntax(self, email):
        """Check email syntax"""
        try:
            validate_email(email, check_deliverability=False)
            return True
        except EmailNotValidError:
            return False
    
    def is_disposable(self, email):
        """Check if email is from disposable domain"""
        domain = email.split('@')[-1].lower()
        return domain in self.DISPOSABLE_DOMAINS
    
    def has_mx_record(self, email):
        """Check if domain has MX records"""
        try:
            domain = email.split('@')[-1]
            dns.resolver.resolve(domain, 'MX')
            return True
        except Exception:
            return False
    
    def verify_api(self, email):
        """Verify email using external API (NeverBounce/ZeroBounce)"""
        if not self.api_key:
            return self.verify_basic(email)
        
        try:
            # Example: NeverBounce API
            url = "https://api.neverbounce.com/v4/single/check"
            params = {
                'key': self.api_key,
                'email': email
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            # Map API response to our status
            result = data.get('result', 'unknown')
            
            if result == 'valid':
                return 'valid'
            elif result in ['catchall', 'unknown']:
                return 'catch-all'
            else:
                return 'invalid'
                
        except Exception as e:
            # Fallback to basic verification
            return self.verify_basic(email)