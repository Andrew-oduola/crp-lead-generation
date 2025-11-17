import gspread
from oauth2client.service_account import ServiceAccountCredentials

class GoogleSheetsExporter:
    """Export leads to Google Sheets"""
    
    def __init__(self, config):
        self.config = config
        self.spreadsheet_id = config['export']['google_sheets']['spreadsheet_id']
        self.sheet_name = config['export']['google_sheets']['sheet_name']
        self.client = self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google Sheets API"""
        scope = [
            'https://spreadsheets.google.com/feeds',
            'https://www.googleapis.com/auth/drive'
        ]
        
        creds_file = self.config['env']['google_sheets_credentials']
        creds = ServiceAccountCredentials.from_json_keyfile_name(creds_file, scope)
        
        return gspread.authorize(creds)
    
    def append_leads(self, leads):
        """Append leads to Google Sheet"""
        
        # Open spreadsheet
        spreadsheet = self.client.open_by_key(self.spreadsheet_id)
        
        try:
            worksheet = spreadsheet.worksheet(self.sheet_name)
        except gspread.WorksheetNotFound:
            worksheet = spreadsheet.add_worksheet(
                title=self.sheet_name,
                rows=100000,
                cols=20
            )
            # Add headers
            headers = [
                'Full Name', 'Email', 'Email Status', 'Title', 'Company',
                'Company Size', 'Tier', 'Phone', 'Website', 'Address',
                'City', 'State', 'ZIP', 'Region', 'Source', 'Source URL'
            ]
            worksheet.append_row(headers)
        
        # Prepare rows
        rows = []
        for lead in leads:
            row = [
                lead.get('full_name', ''),
                lead.get('email', ''),
                lead.get('email_status', ''),
                lead.get('title', ''),
                lead.get('company_name', ''),
                str(lead.get('company_size', '')),
                lead.get('tier', ''),
                lead.get('phone', ''),
                lead.get('website', ''),
                lead.get('address', ''),
                lead.get('city', ''),
                lead.get('state', ''),
                lead.get('zip_code', ''),
                lead.get('region', ''),
                lead.get('source', ''),
                lead.get('source_url', ''),
            ]
            rows.append(row)
        
        # Batch append (more efficient)
        if rows:
            worksheet.append_rows(rows)
