import requests
from tokens_generate import get_valid_access_token
from datetime import datetime
import calendar


def convert_lead(lead_data_list, stored_leads):
    try:
        access_token = get_valid_access_token()
        headers = {
            "Authorization": f"Zoho-oauthtoken {access_token}",
            "Content-Type": "application/json"
        }
        response_data = []

        for lead_data, stored_lead in zip(lead_data_list, stored_leads):
            lead_id = stored_lead["data"]["id"]
            end_date = lead_data.get("End_date")  # Default if missing
            try:
                end_date_dt = datetime.strptime(end_date, "%Y-%m-%d")
            except ValueError:
                return {
                    "status": "error",
                    "message": "Invalid End_date format. Expected YYYY-MM-DD"
                }, 400

            year = end_date_dt.year
            month = end_date_dt.month
            last_day = calendar.monthrange(year, month)[1]
            closing_date = datetime(year, month, last_day).strftime("%Y-%m-%d")

            # Construct payload for lead conversion
            
            zoho_convert_payload = {
    "data": [
        {
            "Deals": {
                "Services_Needed_New": lead_data.get("Services_Needed_New"),
                "Deal_Name": lead_data.get("Company"),
                "Closing_Date": closing_date,
                "Layout": {
                    "id": "3616237000000091023" 
                },
                "Stage": "Proposal/Price Quote",
                "skip_mandatory": False
            }
        }
    ]
}

            


            #print("zoho_convert_payload",zoho_convert_payload)

            zoho_convert_lead_response = requests.post(
                f"https://www.zohoapis.com/crm/v7/Leads/{lead_id}/actions/convert",
                headers=headers,
                json=zoho_convert_payload
            )



            if zoho_convert_lead_response.status_code not in (200, 201):
                return {
                    "status": "error",
                    "message": f"Failed to convert lead in Zoho CRM: {zoho_convert_lead_response.text}"
                }, 500

            zoho_convert_data = zoho_convert_lead_response.json()
            account_id = None
            contact_id = None
            deal_id = None
            for record in zoho_convert_data.get("data", []):
                if record.get("code") == "SUCCESS":
                    if record["details"].get("Accounts"):
                        account_id = record["details"]["Accounts"]["id"]
                    if record["details"].get("Contacts"):
                        contact_id = record["details"]["Contacts"]["id"]
                    if record["details"].get("Deals"):
                        deal_id = record["details"]["Deals"]["id"]
                    break

            if not account_id or not contact_id or not deal_id:
                return {
                    "status": "error",
                    "message": "Failed to retrieve account, contact, or deal ID from Zoho CRM conversion response"
                }, 500

            stored_lead["zoho_convert_response"] = zoho_convert_data
            stored_lead["account_id"] = account_id
            stored_lead["contact_id"] = contact_id
            stored_lead["deal_id"] = deal_id
            response_data.append(stored_lead)

        return {
            "status": "success",
            "data": response_data
        }, 200

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }, 500