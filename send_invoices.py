import requests
from datetime import datetime
from tokens_generate import get_valid_access_token
from dotenv import load_dotenv
import os

load_dotenv()
ORGANIZATION_ID = os.getenv("ORGANIZATION_ID")
SALESPERSON_ID = os.getenv("SALESPERSON_ID")

INVOICES_API_URL = f"https://www.zohoapis.com/books/v3/invoices?organization_id={ORGANIZATION_ID}&status=draft&salesperson_id={SALESPERSON_ID}"

def get_invoice_email_details(invoice_id, access_token):
    """Fetch email details for a specific invoice."""
    try:
        headers = {
            "Authorization": f"Zoho-oauthtoken {access_token}",
            "Content-Type": "application/json"
        }
        url = f"https://www.zohoapis.com/books/v3/invoices/{invoice_id}/email?organization_id={ORGANIZATION_ID}"
        response = requests.get(url, headers=headers)
        
        if response.status_code != 200:
            print(f"[ERROR] Failed to fetch email details for invoice_id={invoice_id}: {response.text}")
            return None
        
        return response.json().get("data", {})
    except Exception as e:
        print(f"[ERROR] Exception fetching email details for invoice_id={invoice_id}: {str(e)}")
        return None

def send_invoices():
    """Fetch draft invoices and send them to customers."""
    try:
        access_token = get_valid_access_token()
        
        headers = {
            "Authorization": f"Zoho-oauthtoken {access_token}",
            "Content-Type": "application/json"
        }

        response_data = []
        page = 1
        has_more_page = True

        while has_more_page:
            url = f"{INVOICES_API_URL}&page={page}"
            response = requests.get(url, headers=headers)
            if response.status_code != 200:
                print(f"[ERROR] Failed to fetch invoices (page {page}): {response.text}")
                return {
                    "status": "error",
                    "message": f"Failed to fetch invoices: {response.text}"
                }, 500

            invoices_data = response.json()
            invoices = invoices_data.get("invoices", [])
            page_context = invoices_data.get("page_context", {})

            if not invoices:
                print("No draft invoices found.")
                return {
                    "status": "success",
                    "message": "No draft invoices to send."
                }, 200

            for invoice in invoices:
                invoice_id = invoice["invoice_id"]
                invoice_number = invoice["invoice_number"]
                customer_name = invoice["customer_name"]
                total = invoice["total"]
                date = invoice["date"]

                email_details = get_invoice_email_details(invoice_id, access_token)
                if not email_details:
                    print(f"[WARNING] Skipping invoice_id={invoice_id} - no email details")
                    response_data.append({
                        "invoice_id": invoice_id,
                        "status": "skipped",
                        "message": "Could not fetch email details"
                    })
                    continue

                to_emails = [contact["email"] for contact in email_details.get("to_contacts", []) if contact.get("email")]
                cc_emails = [cc["email"] for cc in email_details.get("cc_mails_list", [])]
                subject = email_details.get("subject", f"Invoice #{invoice_number} from Fast Guard Service")
                body = email_details.get("body", "")
                attach_pdf = email_details.get("attach_pdf", True)
                file_name = email_details.get("file_name", f"{invoice_number}.pdf")

                if not to_emails:
                    print(f"[WARNING] No recipient emails for invoice_id={invoice_id}, customer={customer_name}")
                    response_data.append({
                        "invoice_id": invoice_id,
                        "status": "skipped",
                        "message": "No recipient emails provided"
                    })
                    continue

                formatted_date = datetime.strptime(date, "%Y-%m-%d").strftime("%m.%d.%Y")

                email_payload = {
                    "send_from_org_email_id": email_details.get("from_emails", [{}])[0].get("is_org_email_id", True),
                    "to_mail_ids": to_emails,
                    "subject": subject,
                    "body": body,
                    "attach_pdf": attach_pdf,
                    "file_name": file_name
                }

                print(f"[INFO] Sending invoice {invoice_number} to {', '.join(to_emails)}")

                email_response = requests.post(
                    f"https://www.zohoapis.com/books/v3/invoices/{invoice_id}/email?organization_id={ORGANIZATION_ID}",
                    headers=headers,
                    json=email_payload
                )

                if email_response.status_code not in (200, 201):
                    print(f"[ERROR] Failed to send invoice_id={invoice_id}: {email_response.text}")
                    response_data.append({
                        "invoice_id": invoice_id,
                        "status": "error",
                        "message": f"Failed to send invoice: {email_response.text}"
                    })
                    continue

                print(f"[SUCCESS] Sent invoice_id={invoice_id} to {', '.join(to_emails)}")
                response_data.append({
                    "invoice_id": invoice_id,
                    "status": "success",
                    "message": f"Invoice sent to {', '.join(to_emails)}"
                })

            has_more_page = page_context.get("has_more_page", False)
            page += 1

        return {
            "status": "success",
            "data": response_data
        }, 200

    except Exception as e:
        print(f"[ERROR] Unexpected error: {str(e)}")
        return {
            "status": "error",
            "message": str(e)
        }, 500