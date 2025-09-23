import requests
from tokens_generate import get_valid_access_token
from dotenv import load_dotenv
import os

load_dotenv()
ORGANIZATION_ID = os.getenv("ORGANIZATION_ID")

def get_estimate_email_details(estimate_id, access_token):
    try:
        headers = {"Authorization": f"Zoho-oauthtoken {access_token}", "Content-Type": "application/json"}
        url = f"https://www.zohoapis.com/books/v3/estimates/{estimate_id}/email?organization_id={ORGANIZATION_ID}"
        response = requests.get(url, headers=headers)
        if response.status_code != 200:
            return None
        return response.json().get("data", {})
    except Exception as e:
        return None

def send_estimate(lead_data_list, estimated_leads):
    try:
        # access_token = get_valid_access_token()
        access_token = "1000.4945f7d9cb0f2cfc7ffb47b3033eeaf5.c5a4dd3f5591cc976a3792c763b37c29"
        headers = {"Authorization": f"Zoho-oauthtoken {access_token}", "Content-Type": "application/json"}
        response_data = []

        for lead_data, estimated_lead in zip(lead_data_list, estimated_leads):
            estimate_id = estimated_lead["estimate_id"]
            estimate_number = estimated_lead["estimate_number"]
            estimate_data = estimated_lead["zoho_books_estimate_response"]["estimate"]
            customer_name = estimate_data.get("customer_name")

            email_details = get_estimate_email_details(estimate_id, access_token)
            if not email_details:
                response_data.append({
                    "estimate_id": estimate_id,
                    "status": "skipped",
                    "message": "Could not fetch email details"
                })
                continue

            to_emails = [contact["email"] for contact in email_details.get("to_contacts", []) if contact.get("email")]
            if not to_emails:
                recipient_email = lead_data.get("Email", "") or next(
                    (cp.get("email") for cp in estimate_data.get("contact_persons_details", []) if cp.get("email")), "")
                if recipient_email:
                    to_emails = [recipient_email]
                else:
                    response_data.append({
                        "estimate_id": estimate_id,
                        "status": "skipped",
                        "message": "No valid recipient email found"
                    })
                    continue

            email_payload = {
                "send_from_org_email_id": email_details.get("from_emails", [{}])[0].get("is_org_email_id", True),
                "to_mail_ids": to_emails,
                "subject": email_details.get("subject", f"Estimate #{estimate_number} is awaiting your approval"),
                "body": email_details.get("body", ""),
                "attach_pdf": email_details.get("attach_pdf", True),
                "file_name": email_details.get("file_name", f"{estimate_number}.pdf")
            }

            zoho_books_email_response = requests.post(
                f"https://www.zohoapis.com/books/v3/estimates/{estimate_id}/email?organization_id={ORGANIZATION_ID}",
                headers=headers,
                json=email_payload
            )

            if zoho_books_email_response.status_code not in (200, 201):
                response_data.append({
                    "estimate_id": estimate_id,
                    "status": "error",
                    "message": f"Failed to send estimate: {zoho_books_email_response.text}"
                })
                continue

            estimated_lead["zoho_books_email_response"] = zoho_books_email_response.json()
            response_data.append({
                "estimate_id": estimate_id,
                "status": "success",
                "message": f"Estimate sent to {', '.join(to_emails)}",
                "zoho_books_email_response": zoho_books_email_response.json()
            })

        return {"status": "success", "data": response_data}, 200

    except Exception as e:
        return {"status": "error", "message": str(e)}, 500