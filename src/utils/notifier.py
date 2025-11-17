import smtplib
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def send_summary(config, stats, logger):
    """Send job completion summary via email/Slack"""
    
    # Build summary message
    message = f"""
Lead Generation Bot - Weekly Scrape Complete ✅


📊 Summary:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• Total scraped: {stats['total_scraped']:,}
• Duplicates removed: {stats['duplicates_removed']:,}
• Valid emails: {stats['valid_emails']:,}
• Validity rate: {stats['validity_rate']:.1f}%
• Runtime: {stats['runtime']}

📁 Output:
• CSV: {stats['csv_path']}
• Google Sheets: {'Updated' if config['export']['google_sheets']['enabled'] else 'Disabled'}

⏰ Next run: Next Monday, 2:00 AM UTC
"""
    
    # Send email
    if config['notifications']['email']['enabled']:
        try:
            send_email(config, message, logger)
            logger.info("📧 Email notification sent")
        except Exception as e:
            logger.error(f"❌ Email failed: {e}")
    
    # Send Slack
    if config['notifications']['slack']['enabled']:
        try:
            send_slack(config, message, logger)
            logger.info("💬 Slack notification sent")
        except Exception as e:
            logger.error(f"❌ Slack failed: {e}")

def send_email(config, message, logger):
    """Send email via SMTP"""
    env = config['env']
    
    msg = MIMEMultipart()
    msg['From'] = env['smtp_user']
    msg['To'] = config['notifications']['email']['to']
    msg['Subject'] = "Lead Gen Bot - Weekly Scrape Complete"
    
    msg.attach(MIMEText(message, 'plain'))
    
    with smtplib.SMTP(env['smtp_host'], env['smtp_port']) as server:
        server.starttls()
        server.login(env['smtp_user'], env['smtp_password'])
        server.send_message(msg)

def send_slack(config, message, logger):
    """Send Slack notification"""
    webhook_url = config['env']['slack_webhook']
    
    payload = {
        "text": message,
        "username": "Lead Gen Bot"
    }
    
    response = requests.post(webhook_url, json=payload)
    response.raise_for_status()