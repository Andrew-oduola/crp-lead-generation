
# import sys
# from datetime import datetime
# from pathlib import Path

# from config import load_config
# from scrapers.google_maps import GoogleMapsScraper
# from scrapers.outscraper_map import OutscraperGoogleMapsScraper
# from scrapers.directory_scraper import DirectoryScraper
# from verification.email_verifier import EmailVerifier
# from processing.deduplicator import Deduplicator
# from processing.segmenter import LeadSegmenter
# from export.csv_exporter import CSVExporter
# from export.sheets_exporter import GoogleSheetsExporter
# from utils.logger import setup_logger
# from utils.notifier import send_summary


# def main():
#     """Main orchestrator for lead generation bot"""
    
#     # Setup logging
#     logger = setup_logger()
#     logger.info("=" * 60)
#     logger.info("[START] LEAD GENERATION BOT STARTED")
#     logger.info("=" * 60)
    
#     start_time = datetime.now()
    
#     try:
#         # Load configuration
#         config = load_config()
#         target = config['scraping']['weekly_target']
#         logger.info("[OK] Configuration loaded")
#         logger.info(f"   Target: {target:,} leads")
#         logger.info(f"   Industries: {', '.join(config['scraping']['industries'])}")
#         logger.info(f"   States: {', '.join(config['scraping']['states'])}")
        
#         # Initialize scrapers
#         logger.info("")
#         logger.info("[INIT] Initializing scrapers...")
#         scrapers = []
        
#         if config['scraping']['sources']['google_maps']:
#             scrapers.append(OutscraperGoogleMapsScraper(config))
#             logger.info("[OK] ✓ Google Maps scraper")
            
        
#         if config['scraping']['sources']['irem_directory']:
#             scrapers.append(DirectoryScraper(config))
#             logger.info("[OK] ✓ Directory scraper (IREM/BOMA)")
            
#         # Add test scraper for testing
#         # from scrapers.test_scraper import TestScraper
#         # scrapers.append(TestScraper(config))
#         # logger.info("   OK Test scraper (sample data)")
        
#         # Initialize processors
#         verifier = EmailVerifier(config) if config['verification']['enabled'] else None
#         deduplicator = Deduplicator()
#         segmenter = LeadSegmenter(config)
        
#         # SCRAPING PHASE
#         logger.info("")
#         logger.info("[SCRAPE] Starting scraping process...")
#         all_leads = []
        
#         for scraper in scrapers:
#             logger.info(f"[SCRAPE] Scraping from {scraper.name}...")
#             leads = scraper.scrape()
#             logger.info(f" [PROCESS]  ✓ Collected {len(leads):,} leads from {scraper.name}")
#             all_leads.extend(leads)
            
#         with open("all_leads.json", "w", encoding="utf-8") as f:
#             import json
#             json.dump(all_leads, f, ensure_ascii=False, indent=4)
        
#         logger.info(f"✅ Total scraped: {len(all_leads):,} leads")
        
#         # DEDUPLICATION PHASE
#         logger.info("")
#         logger.info("Deduplicating leads...")
#         unique_leads = deduplicator.deduplicate(all_leads)
#         duplicates = len(all_leads) - len(unique_leads)
#         logger.info(f"✅ Removed {duplicates:,} duplicates")
#         logger.info(f"   Unique leads: {len(unique_leads):,}")
        
#         # EMAIL VERIFICATION PHASE
#         if verifier:
#             logger.info("")
#             logger.info(f"[EMAIL] Verifying emails ({config['verification']['mode']} mode)...")
#             verified_leads = verifier.verify_batch(unique_leads)
            
#             # Count by status
#             statuses = {}
#             for lead in verified_leads:
#                 status = lead.get('email_status', 'unknown')
#                 statuses[status] = statuses.get(status, 0) + 1
            
#             logger.info(f"✅ Email verification complete:")
#             for status, count in statuses.items():
#                 pct = count / len(verified_leads) * 100
#                 logger.info(f"   {status}: {count:,} ({pct:.1f}%)")
            
#             # Filter to allowed statuses
#             allowed = config['verification']['allowed_statuses']
#             valid_leads = [l for l in verified_leads if l['email_status'] in allowed]
#             logger.info(f"[EXPORT] Valid for export: {len(valid_leads):,}")
#         else:
#             logger.info("")
#             logger.info("[SKIP] Email verification skipped")
#             valid_leads = unique_leads
        
#         # SEGMENTATION PHASE
#         logger.info("")
#         logger.info("Segmenting leads...")
#         segmented_leads = segmenter.segment(valid_leads)
        
#         # Count by tier
#         tiers = {}
#         for lead in segmented_leads:
#             tier = lead.get('tier', 'unknown')
#             tiers[tier] = tiers.get(tier, 0) + 1
        
#         logger.info("✅ Segmentation complete:")
#         for tier, count in sorted(tiers.items()):
#             logger.info(f"   {tier}: {count:,} leads")
        
#         # EXPORT PHASE
#         logger.info("")
#         logger.info("Exporting results...")
        
#         # Export to CSV
#         csv_exporter = CSVExporter(config)
#         csv_path = csv_exporter.export(segmented_leads)
#         logger.info(f"✅ CSV exported: {csv_path}")
        
#         # Export to Google Sheets (if enabled)
#         if config['export']['google_sheets']['enabled']:
#             try:
#                 sheets_exporter = GoogleSheetsExporter(config)
#                 sheets_exporter.append_leads(segmented_leads)
#                 logger.info("✅ Google Sheets updated")
#             except Exception as e:
#                 logger.error(f"❌ Google Sheets export failed: {e}")
#         else:
#             logger.info("[SKIP]  Google Sheets export disabled")
        
#         # COMPLETION
#         runtime = datetime.now() - start_time
#         logger.info("")
#         logger.info("=" * 60)
#         logger.info("✅ JOB COMPLETED SUCCESSFULLY")
#         logger.info("=" * 60)
#         logger.info(f"Runtime: {runtime}")
        
#         # Build stats for notification
#         stats = {
#             'total_scraped': len(all_leads),
#             'duplicates_removed': duplicates,
#             'valid_emails': len(valid_leads),
#             'validity_rate': len(valid_leads) / len(unique_leads) * 100 if unique_leads else 0,
#             'runtime': str(runtime).split('.')[0],  # Remove microseconds
#             'csv_path': csv_path,
#             'tier_breakdown': tiers
#         }
        
#         # Send notification
#         if config['notifications']['email']['enabled'] or config['notifications']['slack']['enabled']:
#             logger.info("")
#             logger.info("Sending notifications...")
#             send_summary(config, stats, logger)
        
#         return 0
        
#     except Exception as e:
#         logger.error("")
#         logger.error("=" * 60)
#         logger.error("❌ FATAL ERROR")
#         logger.error("=" * 60)
#         logger.error(f"Error: {str(e)}", exc_info=True)
#         return 1


# if __name__ == "__main__":
#     sys.exit(main())


import sys
from datetime import datetime
from pathlib import Path

from config import load_config
from scrapers.outscraper_map import OutscraperCPRScraper
from verification.email_verifier import EmailVerifier
from processing.deduplicator import Deduplicator
from export.csv_exporter import CSVExporter
from utils.logger import setup_logger


def main():
    """CPR Lead Generation - Main orchestrator"""
    
    logger = setup_logger()
    logger.info("=" * 60)
    logger.info("[START] CPR LEAD GENERATION BOT")
    logger.info("=" * 60)
    
    start_time = datetime.now()
    
    try:
        # Load configuration
        config = load_config()
        target = config['scraping']['weekly_target']
        
        logger.info("[OK] Configuration loaded")
        logger.info(f"   Target: {target:,} leads")
        logger.info(f"   Industries: {len(config['scraping']['industries'])}")
        logger.info(f"   ZIP codes: {len(config['scraping']['zip_codes'])}")
        logger.info(f"   Max queries: {len(config['scraping']['industries']) * len(config['scraping']['zip_codes'])}")
        
        # Initialize scraper
        logger.info("")
        logger.info("[INIT] Initializing Outscraper CPR scraper...")
        scraper = OutscraperCPRScraper(config)
        
        # Initialize processors
        verifier = EmailVerifier(config) if config['verification']['enabled'] else None
        deduplicator = Deduplicator()
        
        # SCRAPING PHASE
        logger.info("")
        logger.info("[SCRAPE] Starting CPR lead scraping...")
        logger.info("   This will take several hours for 300k leads")
        logger.info("")
        
        all_leads = scraper.scrape()
        
        logger.info("")
        logger.info(f"[OK] Total scraped: {len(all_leads):,} leads")
        
        # DEDUPLICATION PHASE
        logger.info("")
        logger.info("[DEDUPE] Removing duplicate emails...")
        unique_leads = deduplicator.deduplicate(all_leads)
        duplicates = len(all_leads) - len(unique_leads)
        
        logger.info(f"[OK] Removed {duplicates:,} duplicate emails")
        logger.info(f"   Unique contacts: {len(unique_leads):,}")
        
        # EMAIL VERIFICATION PHASE
        if verifier:
            logger.info("")
            logger.info("[EMAIL] Verifying emails...")
            verified_leads = verifier.verify_batch(unique_leads)
            
            # Count by status
            statuses = {}
            for lead in verified_leads:
                status = lead.get('email_status', 'unknown')
                statuses[status] = statuses.get(status, 0) + 1
            
            logger.info("[OK] Email verification complete:")
            for status, count in statuses.items():
                pct = count / len(verified_leads) * 100
                logger.info(f"   {status}: {count:,} ({pct:.1f}%)")
            
            # Filter to allowed statuses
            allowed = config['verification']['allowed_statuses']
            valid_leads = [l for l in verified_leads if l['email_status'] in allowed]
            logger.info(f"[OK] Valid for export: {len(valid_leads):,}")
        else:
            valid_leads = unique_leads
        
        # EXPORT PHASE
        logger.info("")
        logger.info("[EXPORT] Exporting to CSV...")
        
        csv_exporter = CSVExporter(config)
        csv_path = csv_exporter.export(valid_leads)
        
        logger.info(f"[OK] CSV exported: {csv_path}")
        
        # COMPLETION
        runtime = datetime.now() - start_time
        logger.info("")
        logger.info("=" * 60)
        logger.info("[SUCCESS] CPR LEAD GENERATION COMPLETE")
        logger.info("=" * 60)
        logger.info(f"Runtime: {runtime}")
        logger.info(f"Total leads: {len(valid_leads):,}")
        logger.info(f"Output: {csv_path}")
        logger.info("")
        logger.info("Next steps:")
        logger.info("1. Review the CSV file")
        logger.info("2. Import to your email marketing tool")
        logger.info("3. Start your CPR outreach campaign")
        
        return 0
        
    except Exception as e:
        logger.error("")
        logger.error("=" * 60)
        logger.error("[ERROR] FATAL ERROR")
        logger.error("=" * 60)
        logger.error(f"Error: {str(e)}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())