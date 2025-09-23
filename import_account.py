import requests
from tokens_generate import get_valid_access_token
from dotenv import load_dotenv
import os


load_dotenv()

ORGANIZATION_ID = os.getenv("ORGANIZATION_ID")




def import_account(converted_leads):
    try:
        access_token = get_valid_access_token()
        headers = {
            "Authorization": f"Zoho-oauthtoken {access_token}",
            "Content-Type": "application/json"
        }
        response_data = []

        for lead in converted_leads:
            account_id = lead["account_id"]
            zoho_import_lead_response = requests.post(
                f"https://www.zohoapis.com/books/v3/crm/account/{account_id}/import?organization_id={ORGANIZATION_ID}",
                headers=headers
            )

            if zoho_import_lead_response.status_code not in (200, 201):
                return {
                    "status": "error",
                    "message": f"Failed to import account to Zoho Books: {zoho_import_lead_response.text}"
                }, 500

            zoho_import_lead_data = zoho_import_lead_response.json()
            customer_id = zoho_import_lead_data.get("data", {}).get("customer_id")

            if not customer_id:
                return {
                    "status": "error",
                    "message": "Failed to retrieve customer ID from Zoho Books import response"
                }, 500

            lead["zoho_books_response"] = zoho_import_lead_data
            lead["customer_id"] = customer_id
            response_data.append(lead)

        return {
            "status": "success",
            "data": response_data
        }, 200

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }, 500