import yaml
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def load_config():
    """Load configuration from config.yaml"""
    config_path = Path(__file__).parent.parent / 'config.yaml'
    
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    # Inject environment variables
    config['env'] = {
        'google_sheets_credentials': os.getenv('GOOGLE_SHEETS_CREDENTIALS_JSON'),
        'neverbounce_api_key': os.getenv('NEVERBOUNCE_API_KEY'),
        'zerobounce_api_key': os.getenv('ZEROBOUNCE_API_KEY'),
        'proxy_url': os.getenv('PROXY_URL'),
        'proxy_enabled': os.getenv('PROXY_ENABLED', 'false').lower() == 'true',
        'smtp_host': os.getenv('SMTP_HOST'),
        'smtp_port': int(os.getenv('SMTP_PORT', 587)),
        'smtp_user': os.getenv('SMTP_USER'),
        'smtp_password': os.getenv('SMTP_PASSWORD'),
        'slack_webhook': os.getenv('SLACK_WEBHOOK_URL'),
        'google_places_api_key': os.getenv('GOOGLE_PLACES_API_KEY'),
        'outscraper_api_key': os.getenv('OUTSCRAPER_API_KEY'),

    }
    
    # For debugging purposes, print the loaded config (can be removed later)
    print(config)
    
    return config

