from outscraper import ApiClient
import pprint

api_key = "c2MjYWVjYTk5ZGMwZTI0NDdiNWFjZTBkOTdlODRhOTdkY2F8NmQzNmIwNjIzMQ"
if not api_key:
    print("[WARNING] Outscraper API key not found.")
    print("          Sign up at https://outscraper.com/ and add to .env")

api_client = ApiClient(api_key=api_key) if api_key else None

# results = api_client.google_maps_search(
#     f"resurants companies in LA, USA",
#     limit=10
# )

results = api_client.emails_and_contacts(['https://cornerstonerestaurants.com'])

print(f"Results type: {type(results)}, length: {len(results) if results else 'N/A'}")
# pprint.pprint(results)
# print(f"Results type: {type(results)}, length: {len(results) if results else 'N/A'}")

# export to json
with open("email_contacts.json", "w", encoding="utf-8") as f:
    import json
    json.dump(results, f, ensure_ascii=False, indent=4)