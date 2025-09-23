from datetime import datetime
import requests
from tokens_generate import get_valid_access_token
from dotenv import load_dotenv
import os


load_dotenv()

ORGANIZATION_ID = os.getenv("ORGANIZATION_ID")
USER_ID =  os.getenv("USER_ID")
USER_NAME = os.getenv("USER_NAME")



def create_estimate(lead_data_list, imported_leads):
    try:
        access_token = get_valid_access_token()
        
        headers = {
            "Authorization": f"Zoho-oauthtoken {access_token}",
            "Content-Type": "application/json"
        }
        response_data = []

        for lead_data, imported_lead in zip(lead_data_list, imported_leads):
            cost_details = imported_lead["cost_details"]

            #print("cost_detailscost_details",cost_details)
            customer_id = imported_lead["customer_id"]
            deal_id = imported_lead["deal_id"]  # From convert_lead

            start_date = datetime.strptime(lead_data["Start_date"], "%Y-%m-%d")
            end_date = datetime.strptime(lead_data["End_date"], "%Y-%m-%d")
            count = cost_details.get("Count")
            #print(count)
            num_guards = int(lead_data.get("Number_of_Guards", 1))
            service_type = lead_data.get("Services_Needed_New", ["Unarmed Security"])[0]

            start_time = datetime.strptime(lead_data["Start_time"], "%H:%M")
            end_time = datetime.strptime(lead_data.get("End_time", lead_data["Start_time"]), "%H:%M")
            start_time_str = start_time.strftime("%I:%M %p").lstrip("0")
            end_time_str = end_time.strftime("%I:%M %p").lstrip("0")
            start_date_str = start_date.strftime("%d-%m-%Y")
            end_date_str = end_date.strftime("%d-%m-%Y")

            if lead_data.get('is_24/7'):
                description = (
                    f"Number of Guards: {num_guards} {service_type}\n\n"
                    f"Total Days: {count} Day\n\n"
                    f"Start Date: {start_date_str}\n"
                    f"End Date: {end_date_str}\n\n"
                    f"Start Time: {start_time_str}\n"
                    f"End Time: {end_time_str}\n\n"
                    f"Available status : The guard will be available 24/7\n\n"
                    f"Total Hours: {cost_details['Total_Hours']} Hours\n\n"
                    f"Duties: \n{lead_data.get('Description', '')}"
                    
                )
            else:

                description = (
                    f"Number of Guards: {num_guards} {service_type}\n\n"
                    f"Total Days: {count} Day\n\n"
                    f"Start Date: {start_date_str}\n"
                    f"End Date: {end_date_str}\n\n"
                    f"Start Time: {start_time_str}\n"
                    f"End Time: {end_time_str}\n\n"
                    f"Available status : The guard will be available per day\n\n"
                    f"Total Hours: {cost_details['Total_Hours']} Hours\n\n"
                    f"Duties: \n{lead_data.get('Description', '')}"
                    
                )

            # Extract tax-related fields from cost_details
            tax_id = cost_details.get("tax_id", "")
            tax_exemption_code = cost_details.get("tax_exemption_code", "")
            tax_authority_name = cost_details.get("tax_authority_name", "")
            tax_amount = cost_details.get("tax_amount", 0)

            # Construct taxes array (only include if tax applies)
            taxes = []
            if tax_id and float(tax_amount) > 0:
                taxes.append({
                    "tax_id": tax_id,
                    "tax_amount": str(tax_amount)  # Convert to string for Zoho Books
                })

            zoho_books_estimate_payload = {
                "adjustment": "",
                "crm_owner_id": USER_ID,
                "customer_id": customer_id,
                "date": lead_data.get("Start_date", "2025-04-26"),
                "discount": "",
                "discount_type": "entity_level",
                "expiry_date": "",
                "is_discount_before_tax": True,
                "is_inclusive_tax": False,
                "line_items": [
                    {
                        "description": description,
                        "discount": "0%",
                        "item_custom_fields": [
                            {"label": "Duration", "value": "Daily"},
                            {"label": "Count", "value": str(count)},
                            {"label": "Hourly Rate", "value": str(cost_details["Hourly_Rate"])},
                            {"label": "Number of guards", "value": str(num_guards)}
                        ],
                        "item_order": 0,
                        "quantity": str(cost_details["Total_Hours"]),
                        "rate": str(cost_details["Hourly_Rate"]),
                        "tags": [],
                        "tax_exemption_code": tax_exemption_code,
                        "tax_id": tax_id
                    }
                ],
                "notes": (
                    "We’re thrilled to introduce a referral program that rewards you for recommending our services. "
                    "For every referral that turns into a 40-hour contract or more, you’ll receive 8 free hours of security service "
                    "or a 5% cash reward. Would you like to participate and start saving on your security needs while helping others?\"\n\n"
                    "For a limited time, we're providing a FREE 4G security camera with any service of 40 hours or more; "
                    "Would you like to learn more about how this can protect your property and save you time and money? "
                    "Let’s schedule a quick call to discuss your specific needs."
                ),
                "salesperson_name": USER_NAME,
                "tax_id": tax_id,
                "tax_exemption_code": tax_exemption_code,
                "tax_authority_name": tax_authority_name,
                "tax_authority_id": "1630049000000191198" if tax_id else "",  # Set only if tax applies
                "template_id": "1630049000000017003",
                "terms": (
                    "Any changes to the agreed scope of work may result in additional charges.\n\n"
                    "If a no-show occurs, you will receive a full refund.\n\n"
                    "However, if you cancel or reschedule without insurance, a 30% cancellation fee will apply.\n\n"
                    "Add Insurance to Your Invoice\n\n"
                    "Would you like to enhance your peace of mind with our optional insurance? Here's what it includes:\n\n"
                    "Refund Flexibility\n\n"
                    "Instead of receiving in-store credit for unused services, you’ll be eligible for a full refund of the unused portion of\n"
                    "your invoice.\n\n"
                    "Additional Insured Status\n\n"
                    "Your business or entity will be added as an Additional Insured on our $5,000,000 liability insurance policy, "
                    "ensuring extra protection during your service period.\n\n"
                    "No Credit Card Fees\n\n"
                    "Opting for this insurance also waives all credit card processing fees associated with your invoice.\n\n"
                    "How It Works:\n\n"
                    "Simply check the \"Add Insurance\" box on your invoice to unlock these exclusive benefits. "
                    "Whether you're safeguarding\nyour investment or boosting liability coverage, this option provides added security and convenience.\n\n"
                    "Let us know if you'd like to take advantage of this valuable service!\n\n\n"
                    "Estimate does not secure services!, Please call or email () if you would like to move forward.\n"
                    "FEEL FREE TO CONTACT US AT 844.254.8273\n"
                    "** There is 3.5% fee for credit card payments.  This fee is equivalent to what we pay to accept credit cards.\n"
                    "** Please note that there is no fee for using a debit card.\n"
                    "- FGS has a minimum of 6 hours per shift per guard for Service Nationwide.  "
                    "All of our Services are billed in advance before service is rendered via Credit Card or Debit Card. "
                    "REFUND time frame is 7 - 10 business days.\n\n"
                    "- The following Federal Holidays are billed at time and a half:  New Years\n"
                    "Day, Easter, Memorial Day, Independence Day, Labor Day, Veterans Day, Thanksgivings Day, & Christmas Day\n"
                ),

                "zcrm_potential_id": deal_id,
                "payment_options": {
                    "payment_gateways": [{"gateway_name": "authorize_net"}]
                },
                "taxes": taxes,
                "tax_override": False,
                "currency_id": "1630049000000000097"
            }

            #print("zoho_books_estimate_payloadzoho_books_estimate_payload",zoho_books_estimate_payload)

            zoho_books_estimate_response = requests.post(
                f"https://www.zohoapis.com/books/v3/estimates?organization_id={ORGANIZATION_ID}",
                headers=headers,
                json=zoho_books_estimate_payload
            )

            if zoho_books_estimate_response.status_code not in (200, 201):
                return {
                    "status": "error",
                    "message": f"Failed to create estimate in Zoho Books: {zoho_books_estimate_response.text}"
                }, 500

            zoho_books_estimate_data = zoho_books_estimate_response.json()
            estimate_id = zoho_books_estimate_data.get("estimate", {}).get("estimate_id")
            estimate_number = zoho_books_estimate_data.get("estimate", {}).get("estimate_number")
            estimate_url = zoho_books_estimate_data.get("estimate", {}).get("estimate_url")

            if not estimate_id or not estimate_number or not estimate_url:
                return {
                    "status": "error",
                    "message": "Failed to retrieve estimate details from Zoho Books response"
                }, 500

            imported_lead["zoho_books_estimate_response"] = zoho_books_estimate_data
            imported_lead["estimate_id"] = estimate_id
            imported_lead["estimate_number"] = estimate_number
            imported_lead["estimate_url"] = estimate_url
            response_data.append(imported_lead)

        return {
            "status": "success",
            "data": response_data
        }, 200

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }, 500













from datetime import datetime
import requests
from tokens_generate import get_valid_access_token
from dotenv import load_dotenv
import os


load_dotenv()

ORGANIZATION_ID = os.getenv("ORGANIZATION_ID")
USER_ID =  os.getenv("USER_ID")
USER_NAME = os.getenv("USER_NAME")



def create_estimate(lead_data_list, imported_leads):
    try:
        access_token = get_valid_access_token()
        # access_token = "1000.4e43d804693b0f5f270888091fc80a91.ac2b86c08588623b474a2774cbd9526b"
        headers = {
            "Authorization": f"Zoho-oauthtoken {access_token}",
            "Content-Type": "application/json"
        }
        response_data = []

        for lead_data, imported_lead in zip(lead_data_list, imported_leads):
            cost_details = imported_lead["cost_details"]

            #print("cost_detailscost_details",cost_details)
            customer_id = imported_lead["customer_id"]
            deal_id = imported_lead["deal_id"]  # From convert_lead

            if lead_data.get('is_24/7'):
                try:
                    
                    start_time = datetime.strptime(lead_data["Start_time"], "%H:%M")
                    end_time = datetime.strptime(lead_data.get("End_time", lead_data["Start_time"]), "%H:%M")
                except ValueError:
                    return {
                        "status": "error",
                        "message": "Invalid time format. Use HH:MM."
                    }, 400

                start_date = datetime.strptime(lead_data["Start_date"], "%Y-%m-%d")
                print("sssssss",start_date)
                end_date = datetime.strptime(lead_data["End_date"], "%Y-%m-%d")
                count = cost_details.get("Count")
                num_guards = int(lead_data.get("Number_of_Guards", 1))
                service_type = lead_data.get("Services_Needed_New", ["Unarmed Security"])[0]

                start_time_str = start_time.strftime("%I:%M %p").lstrip("0")
                end_time_str = end_time.strftime("%I:%M %p").lstrip("0")
                start_date_str = start_date.strftime("%d-%m-%Y")
                end_date_str = end_date.strftime("%d-%m-%Y")

                
                print("lead take =======",lead_data.get('is_24/7'))
                
                print("lead take =======",lead_data.get('is_24/7'))
                description = (
                    f"Number of Guards: {num_guards} {service_type}\n\n"
                    f"How many Days: {count} Day\n\n"
                    f"Start Date: {start_date_str}\n"
                    f"End Date: {end_date_str}\n\n"
                    f"Start Time: {start_time_str}\n"
                    f"End Time: {end_time_str}\n\n"
                    f"Available status : The guard will be available 24/7\n\n"
                    f"Total Hours: {cost_details['Total_Hours']} Hours\n\n"
                    f"Duties: \n{lead_data.get('Description', '')}"
                    
                )
            else:
                if lead_data["include_weekends"]:

                    if lead_data["only_weekends"]:
                        if lead_data["saturday"] and lead_data["sunday"]:
                            try:
                                
                                start_time_saturday = datetime.strptime(lead_data["start_time_saturday"], "%H:%M")
                                end_time_saturday = datetime.strptime(lead_data.get("end_time_saturday"), "%H:%M")
                                start_time_sunday = datetime.strptime(lead_data["start_time_sunday"], "%H:%M")
                                end_time_sunday = datetime.strptime(lead_data.get("end_time_sunday"), "%H:%M")
                                print("tehere2333")
                            except ValueError:
                                return {
                                    "status": "error",
                                    "message": "Invalid time format. Use HH:MM."
                                }, 400

                            start_date = datetime.strptime(lead_data["Start_date"], "%Y-%m-%d")
                            end_date = datetime.strptime(lead_data["End_date"], "%Y-%m-%d")
                            count = lead_data.get("weekdays_count") + lead_data.get("weekends_count")
                            num_guards = int(lead_data.get("Number_of_Guards", 1))
                            service_type = lead_data.get("Services_Needed_New", ["Unarmed Security"])[0]

                            saturday_start_time_str = start_time_saturday.strftime("%I:%M %p").lstrip("0")
                            saturday_end_time_str = end_time_saturday.strftime("%I:%M %p").lstrip("0")
                            sunday_start_time_str = start_time_sunday.strftime("%I:%M %p").lstrip("0")
                            sunday_end_time_str = end_time_sunday.strftime("%I:%M %p").lstrip("0")
                            start_date_str = start_date.strftime("%d-%m-%Y")
                            end_date_str = end_date.strftime("%d-%m-%Y")
                            
                            days_and_hours = (
                                f"Start Date: {start_date_str}\n"
                                f"End Date: {end_date_str}\n\n"
                                f"Start Time Saturday:{saturday_start_time_str}\n"
                                f"End Time Saturday:{saturday_end_time_str}\n"
                                f"Start Time Sunday:{sunday_start_time_str}\n"
                                f"End Time Sunday:{sunday_end_time_str}\n"
                            )
                            
                            description = (
                                f"Number of Guards: {num_guards} {service_type}\n\n"
                                f"How many Days: {count} Day\n\n"
                                f"Start Date: {start_date_str}\n"
                                f"End Date: {end_date_str}\n\n"
                                f"Start Time Saturday:{saturday_start_time_str}\n"
                                f"End Time Saturday:{saturday_end_time_str}\n"
                                f"Start Time Sunday:{sunday_start_time_str}\n"
                                f"End Time Sunday:{sunday_end_time_str}\n"
                                f"Available status : The guard will be available for weekends\n\n"
                                f"Total Hours: {cost_details['Total_Hours']} Hours\n\n"
                                f"Duties: \n{lead_data.get('Description', '')}"
                                
                            )
                        elif lead_data["saturday"]:
                            try:
                                
                                start_time_saturday = datetime.strptime(lead_data["start_time_saturday"], "%H:%M")
                                end_time_saturday = datetime.strptime(lead_data.get("end_time_saturday"), "%H:%M")
                                print("in saturday111111")
                            except ValueError:
                                return {
                                    "status": "error",
                                    "message": "Invalid time format. Use HH:MM."
                                }, 400

                            start_date = datetime.strptime(lead_data["Start_date"], "%Y-%m-%d")
                            end_date = datetime.strptime(lead_data["End_date"], "%Y-%m-%d")
                            count = lead_data.get("weekdays_count") + lead_data.get("weekends_count")
                            num_guards = int(lead_data.get("Number_of_Guards", 1))
                            service_type = lead_data.get("Services_Needed_New", ["Unarmed Security"])[0]

                            saturday_start_time_str = start_time_saturday.strftime("%I:%M %p").lstrip("0")
                            saturday_end_time_str = end_time_saturday.strftime("%I:%M %p").lstrip("0")
                            start_date_str = start_date.strftime("%d-%m-%Y")
                            end_date_str = end_date.strftime("%d-%m-%Y")
                            
                            days_and_hours = (
                                f"Start Date: {start_date_str}\n"
                                f"End Date: {end_date_str}\n\n"
                                f"Start Time Saturday:{saturday_start_time_str}\n"
                                f"End Time Saturday:{saturday_end_time_str}\n"
                                
                            )
                            
                            description = (
                                f"Number of Guards: {num_guards} {service_type}\n\n"
                                f"How many Days: {count} Day\n\n"
                                f"Start Date: {start_date_str}\n"
                                f"End Date: {end_date_str}\n\n"
                                f"Start Time Saturday:{saturday_start_time_str}\n"
                                f"End Time Saturday:{saturday_end_time_str}\n"
                                f"Available status : The guard will be available for Saturday\n\n"
                                f"Total Hours: {cost_details['Total_Hours']} Hours\n\n"
                                f"Duties: \n{lead_data.get('Description', '')}"
                                
                            )

                        else:
                            try:
                                
                               
                                start_time_sunday = datetime.strptime(lead_data["start_time_sunday"], "%H:%M")
                                end_time_sunday = datetime.strptime(lead_data.get("end_time_sunday"), "%H:%M")
                                print("only sundayy")
                            except ValueError:
                                return {
                                    "status": "error",
                                    "message": "Invalid time format. Use HH:MM."
                                }, 400

                            start_date = datetime.strptime(lead_data["Start_date"], "%Y-%m-%d")
                            end_date = datetime.strptime(lead_data["End_date"], "%Y-%m-%d")
                            count = lead_data.get("weekdays_count") + lead_data.get("weekends_count")
                            num_guards = int(lead_data.get("Number_of_Guards", 1))
                            service_type = lead_data.get("Services_Needed_New", ["Unarmed Security"])[0]

                           
                            sunday_start_time_str = start_time_sunday.strftime("%I:%M %p").lstrip("0")
                            sunday_end_time_str = end_time_sunday.strftime("%I:%M %p").lstrip("0")
                            start_date_str = start_date.strftime("%d-%m-%Y")
                            end_date_str = end_date.strftime("%d-%m-%Y")
                            
                            days_and_hours = (
                                f"Start Date: {start_date_str}\n"
                                f"End Date: {end_date_str}\n\n"
                                f"Start Time Sunday:{sunday_start_time_str}\n"
                                f"End Time Sunday:{sunday_end_time_str}\n"
                            )
                            
                            description = (
                                f"Number of Guards: {num_guards} {service_type}\n\n"
                                f"How many Days: {count} Day\n\n"
                                f"Start Date: {start_date_str}\n"
                                f"End Date: {end_date_str}\n\n"
                                f"Start Time Sunday:{sunday_start_time_str}\n"
                                f"End Time Sunday:{sunday_end_time_str}\n"
                                f"Available status : The guard will be available for Sunday\n\n"
                                f"Total Hours: {cost_details['Total_Hours']} Hours\n\n"
                                f"Duties: \n{lead_data.get('Description', '')}"
                                
                            )


                    else:
                        if lead_data["saturday"] and lead_data["sunday"]:
                            try:
                                start_time_weekdays = datetime.strptime(lead_data["start_time_weekdays"], "%H:%M")
                                end_time_weekdays = datetime.strptime(lead_data.get("end_time_weekdays"), "%H:%M")
                                start_time_saturday = datetime.strptime(lead_data["start_time_saturday"], "%H:%M")
                                end_time_saturday = datetime.strptime(lead_data.get("end_time_saturday"), "%H:%M")
                                start_time_sunday = datetime.strptime(lead_data["start_time_sunday"], "%H:%M")
                                end_time_sunday = datetime.strptime(lead_data.get("end_time_sunday"), "%H:%M")
                                print("2 both")
                            except ValueError:
                                return {
                                    "status": "error",
                                    "message": "Invalid time format. Use HH:MM."
                                }, 400

                            start_date = datetime.strptime(lead_data["Start_date"], "%Y-%m-%d")
                            end_date = datetime.strptime(lead_data["End_date"], "%Y-%m-%d")
                            count = lead_data.get("weekdays_count") + lead_data.get("weekends_count")
                            num_guards = int(lead_data.get("Number_of_Guards", 1))
                            service_type = lead_data.get("Services_Needed_New", ["Unarmed Security"])[0]

                            weekday_start_time_str = start_time_weekdays.strftime("%I:%M %p").lstrip("0")
                            weekday_end_time_str = end_time_weekdays.strftime("%I:%M %p").lstrip("0")

                            saturday_start_time_str = start_time_saturday.strftime("%I:%M %p").lstrip("0")
                            saturday_end_time_str = end_time_saturday.strftime("%I:%M %p").lstrip("0")
                            sunday_start_time_str = start_time_sunday.strftime("%I:%M %p").lstrip("0")
                            sunday_end_time_str = end_time_sunday.strftime("%I:%M %p").lstrip("0")
                            start_date_str = start_date.strftime("%d-%m-%Y")
                            end_date_str = end_date.strftime("%d-%m-%Y")
                            
                            days_and_hours = (
                                f"Start Date: {start_date_str}\n"
                                f"End Date: {end_date_str}\n\n"
                                f"Start Time Weekdays: {weekday_start_time_str}\n"
                                f"End Time Weekdays: {weekday_end_time_str}\n"
                                f"Start Time Saturday:{saturday_start_time_str}\n"
                                f"End Time Saturday:{saturday_end_time_str}\n"
                                f"Start Time Sunday:{sunday_start_time_str}\n"
                                f"End Time Sunday:{sunday_end_time_str}\n"
                            )
                            
                            description = (
                                f"Number of Guards: {num_guards} {service_type}\n\n"
                                f"How many Days: {count} Day\n\n"
                                f"Start Date: {start_date_str}\n"
                                f"End Date: {end_date_str}\n\n"
                                f"Start Time Weekdays: {weekday_start_time_str}\n"
                                f"End Time Weekdays: {weekday_end_time_str}\n"
                                f"Start Time Saturday:{saturday_start_time_str}\n"
                                f"End Time Saturday:{saturday_end_time_str}\n"
                                f"Start Time Sunday:{sunday_start_time_str}\n"
                                f"End Time Sunday:{sunday_end_time_str}"
                                f"Available status : The guard will be available per day\n\n"
                                f"Total Hours: {cost_details['Total_Hours']} Hours\n\n"
                                f"Duties: \n{lead_data.get('Description', '')}"
                                
                            )
                        elif lead_data["saturday"]:
                            try:
                                start_time_weekdays = datetime.strptime(lead_data["start_time_weekdays"], "%H:%M")
                                end_time_weekdays = datetime.strptime(lead_data.get("end_time_weekdays"), "%H:%M")
                                start_time_saturday = datetime.strptime(lead_data["start_time_saturday"], "%H:%M")
                                end_time_saturday = datetime.strptime(lead_data.get("end_time_saturday"), "%H:%M")
                                print("2 saturday")
                            except ValueError:
                                return {
                                    "status": "error",
                                    "message": "Invalid time format. Use HH:MM."
                                }, 400

                            start_date = datetime.strptime(lead_data["Start_date"], "%Y-%m-%d")
                            end_date = datetime.strptime(lead_data["End_date"], "%Y-%m-%d")
                            count = lead_data.get("weekdays_count") + lead_data.get("weekends_count")
                            num_guards = int(lead_data.get("Number_of_Guards", 1))
                            service_type = lead_data.get("Services_Needed_New", ["Unarmed Security"])[0]

                            weekday_start_time_str = start_time_weekdays.strftime("%I:%M %p").lstrip("0")
                            weekday_end_time_str = end_time_weekdays.strftime("%I:%M %p").lstrip("0")

                            saturday_start_time_str = start_time_saturday.strftime("%I:%M %p").lstrip("0")
                            saturday_end_time_str = end_time_saturday.strftime("%I:%M %p").lstrip("0")
                            start_date_str = start_date.strftime("%d-%m-%Y")
                            end_date_str = end_date.strftime("%d-%m-%Y")
                            
                            days_and_hours = (
                                f"Start Date: {start_date_str}\n"
                                f"End Date: {end_date_str}\n\n"
                                f"Start Time Weekdays: {weekday_start_time_str}\n"
                                f"End Time Weekdays: {weekday_end_time_str}\n"
                                f"Start Time Saturday:{saturday_start_time_str}\n"
                                f"End Time Saturday:{saturday_end_time_str}\n"
                                
                            )
                            
                            description = (
                                f"Number of Guards: {num_guards} {service_type}\n\n"
                                f"How many Days: {count} Day\n\n"
                                f"Start Date: {start_date_str}\n"
                                f"End Date: {end_date_str}\n\n"
                                f"Start Time Weekdays: {weekday_start_time_str}\n"
                                f"End Time Weekdays: {weekday_end_time_str}\n"
                                f"Start Time Saturday:{saturday_start_time_str}\n"
                                f"End Time Saturday:{saturday_end_time_str}\n"
                                f"Available status : The guard will be available for weekdays and Saturday\n\n"
                                f"Total Hours: {cost_details['Total_Hours']} Hours\n\n"
                                f"Duties: \n{lead_data.get('Description', '')}"
                                
                            )

                        else:
                            try:
                                start_time_weekdays = datetime.strptime(lead_data["start_time_weekdays"], "%H:%M")
                                end_time_weekdays = datetime.strptime(lead_data.get("end_time_weekdays"), "%H:%M")
                               
                                start_time_sunday = datetime.strptime(lead_data["start_time_sunday"], "%H:%M")
                                end_time_sunday = datetime.strptime(lead_data.get("end_time_sunday"), "%H:%M")
                                print("2 sunday")
                            except ValueError:
                                return {
                                    "status": "error",
                                    "message": "Invalid time format. Use HH:MM."
                                }, 400

                            start_date = datetime.strptime(lead_data["Start_date"], "%Y-%m-%d")
                            end_date = datetime.strptime(lead_data["End_date"], "%Y-%m-%d")
                            count = lead_data.get("weekdays_count") + lead_data.get("weekends_count")
                            num_guards = int(lead_data.get("Number_of_Guards", 1))
                            service_type = lead_data.get("Services_Needed_New", ["Unarmed Security"])[0]

                            weekday_start_time_str = start_time_weekdays.strftime("%I:%M %p").lstrip("0")
                            weekday_end_time_str = end_time_weekdays.strftime("%I:%M %p").lstrip("0")

                            weekday_start_time_str = start_time_weekdays.strftime("%I:%M %p").lstrip("0")
                            weekday_end_time_str = end_time_weekdays.strftime("%I:%M %p").lstrip("0")

                           
                            sunday_start_time_str = start_time_sunday.strftime("%I:%M %p").lstrip("0")
                            sunday_end_time_str = end_time_sunday.strftime("%I:%M %p").lstrip("0")
                            start_date_str = start_date.strftime("%d-%m-%Y")
                            end_date_str = end_date.strftime("%d-%m-%Y")
                            
                            days_and_hours = (
                                f"Start Date: {start_date_str}\n"
                                f"End Date: {end_date_str}\n\n"
                                f"Start Time Weekdays: {weekday_start_time_str}\n"
                                f"End Time Weekdays: {weekday_end_time_str}\n"
                                f"Start Time Sunday:{sunday_start_time_str}\n"
                                f"End Time Sunday:{sunday_end_time_str}"
                            )
                            
                            description = (
                                f"Number of Guards: {num_guards} {service_type}\n\n"
                                f"How many Days: {count} Day\n\n"
                                f"Start Date: {start_date_str}\n"
                                f"End Date: {end_date_str}\n\n"
                                f"Start Time Weekdays: {weekday_start_time_str}\n"
                                f"End Time Weekdays: {weekday_end_time_str}\n"
                                f"Start Time Sunday:{sunday_start_time_str}\n"
                                f"End Time Sunday:{sunday_end_time_str}\n"
                                f"Available status : The guard will be available for weekdays and Sunday\n\n"
                                f"Total Hours: {cost_details['Total_Hours']} Hours\n\n"
                                f"Duties: \n{lead_data.get('Description', '')}"
                                
                            )
                    
                   

                    
                else:
                    try:
                        
                        start_time_weekdays = datetime.strptime(lead_data["start_time_weekdays"], "%H:%M")
                        end_time_weekdays = datetime.strptime(lead_data.get("end_time_weekdays"), "%H:%M")
                        
                        
                    except ValueError:
                        return {
                            "status": "error",
                            "message": "Invalid time format. Use HH:MM."
                        }, 400
                    start_date = datetime.strptime(lead_data["Start_date"], "%Y-%m-%d")
                    end_date = datetime.strptime(lead_data["End_date"], "%Y-%m-%d")
                    count = lead_data.get("weekdays_count")
                    num_guards = int(lead_data.get("Number_of_Guards", 1))
                    service_type = lead_data.get("Services_Needed_New", ["Unarmed Security"])[0]

                    weekday_start_time_str = start_time_weekdays.strftime("%I:%M %p").lstrip("0")
                    weekday_end_time_str = end_time_weekdays.strftime("%I:%M %p").lstrip("0")
                    start_date_str = start_date.strftime("%d-%m-%Y")
                    end_date_str = end_date.strftime("%d-%m-%Y")
                    
                    description = (
                        f"Number of Guards: {num_guards} {service_type}\n\n"
                        f"How many Days: {count} Day\n\n"
                        f"Start Date: {start_date_str}\n"
                        f"End Date: {end_date_str}\n\n"
                        f"Start Time Weekdays: {weekday_start_time_str}\n"
                        f"End Time Weekdays: {weekday_end_time_str}\n\n"
                        f"Available status : The guard will be available for weekdays\n\n"
                        f"Total Hours: {cost_details['Total_Hours']} Hours\n\n"
                        f"Duties: \n{lead_data.get('Description', '')}"
                        
                    )

            # Extract tax-related fields from cost_details
            tax_id = cost_details.get("tax_id", "")
            tax_exemption_code = cost_details.get("tax_exemption_code", "")
            tax_authority_name = cost_details.get("tax_authority_name", "")
            tax_amount = cost_details.get("tax_amount", 0)

            # Construct taxes array (only include if tax applies)
            taxes = []
            if tax_id and float(tax_amount) > 0:
                taxes.append({
                    "tax_id": tax_id,
                    "tax_amount": str(tax_amount)  # Convert to string for Zoho Books
                })

            zoho_books_estimate_payload = {
                "adjustment": "",
                "crm_owner_id": USER_ID,
                "customer_id": customer_id,
                "date": lead_data.get("Start_date", "2025-04-26"),
                "discount": "",
                "discount_type": "entity_level",
                "expiry_date": "",
                "is_discount_before_tax": True,
                "is_inclusive_tax": False,
                "line_items": [
                    {
                        "description": description,
                        "discount": "0%",
                        "item_custom_fields": [
                            {"label": "Duration", "value": "Daily"},
                            {"label": "Count", "value": str(count)},
                            {"label": "Hourly Rate", "value": str(cost_details["Hourly_Rate"])},
                            {"label": "Number of guards", "value": str(num_guards)}
                        ],
                        "item_order": 0,
                        "quantity": str(cost_details["Total_Hours"]),
                        "rate": str(cost_details["Hourly_Rate"]),
                        "tags": [],
                        "tax_exemption_code": tax_exemption_code,
                        "tax_id": tax_id
                    }
                ],
                "notes": (
                    "We’re thrilled to introduce a referral program that rewards you for recommending our services. "
                    "For every referral that turns into a 40-hour contract or more, you’ll receive 8 free hours of security service "
                    "or a 5% cash reward. Would you like to participate and start saving on your security needs while helping others?\"\n\n"
                    "For a limited time, we're providing a FREE 4G security camera with any service of 40 hours or more; "
                    "Would you like to learn more about how this can protect your property and save you time and money? "
                    "Let’s schedule a quick call to discuss your specific needs."
                ),
                "salesperson_name": USER_NAME,
                "tax_id": tax_id,
                "tax_exemption_code": tax_exemption_code,
                "tax_authority_name": tax_authority_name,
                "tax_authority_id": "1630049000000191198" if tax_id else "",  # Set only if tax applies
                "template_id": "1630049000000017003",
                "terms": (
                    "Any changes to the agreed scope of work may result in additional charges.\n\n"
                    "If a no-show occurs, you will receive a full refund.\n\n"
                    "However, if you cancel or reschedule without insurance, a 30% cancellation fee will apply.\n\n"
                    "Add Insurance to Your Invoice\n\n"
                    "Would you like to enhance your peace of mind with our optional insurance? Here's what it includes:\n\n"
                    "Refund Flexibility\n\n"
                    "Instead of receiving in-store credit for unused services, you’ll be eligible for a full refund of the unused portion of\n"
                    "your invoice.\n\n"
                    "Additional Insured Status\n\n"
                    "Your business or entity will be added as an Additional Insured on our $5,000,000 liability insurance policy, "
                    "ensuring extra protection during your service period.\n\n"
                    "No Credit Card Fees\n\n"
                    "Opting for this insurance also waives all credit card processing fees associated with your invoice.\n\n"
                    "How It Works:\n\n"
                    "Simply check the \"Add Insurance\" box on your invoice to unlock these exclusive benefits. "
                    "Whether you're safeguarding\nyour investment or boosting liability coverage, this option provides added security and convenience.\n\n"
                    "Let us know if you'd like to take advantage of this valuable service!\n\n\n"
                    "Estimate does not secure services!, Please call or email () if you would like to move forward.\n"
                    "FEEL FREE TO CONTACT US AT 844.254.8273\n"
                    "** There is 3.5% fee for credit card payments.  This fee is equivalent to what we pay to accept credit cards.\n"
                    "** Please note that there is no fee for using a debit card.\n"
                    "- FGS has a minimum of 6 hours per shift per guard for Service Nationwide.  "
                    "All of our Services are billed in advance before service is rendered via Credit Card or Debit Card. "
                    "REFUND time frame is 7 - 10 business days.\n\n"
                    "- The following Federal Holidays are billed at time and a half:  New Years\n"
                    "Day, Easter, Memorial Day, Independence Day, Labor Day, Veterans Day, Thanksgivings Day, & Christmas Day\n"
                ),

                "zcrm_potential_id": deal_id,
                "payment_options": {
                    "payment_gateways": [{"gateway_name": "authorize_net"}]
                },
                "taxes": taxes,
                "tax_override": False,
                "currency_id": "1630049000000000097"
            }

            #print("zoho_books_estimate_payloadzoho_books_estimate_payload",zoho_books_estimate_payload)

            zoho_books_estimate_response = requests.post(
                f"https://www.zohoapis.com/books/v3/estimates?organization_id={ORGANIZATION_ID}",
                headers=headers,
                json=zoho_books_estimate_payload
            )

            if zoho_books_estimate_response.status_code not in (200, 201):
                return {
                    "status": "error",
                    "message": f"Failed to create estimate in Zoho Books: {zoho_books_estimate_response.text}"
                }, 500

            zoho_books_estimate_data = zoho_books_estimate_response.json()
            estimate_id = zoho_books_estimate_data.get("estimate", {}).get("estimate_id")
            estimate_number = zoho_books_estimate_data.get("estimate", {}).get("estimate_number")
            estimate_url = zoho_books_estimate_data.get("estimate", {}).get("estimate_url")

            if not estimate_id or not estimate_number or not estimate_url:
                return {
                    "status": "error",
                    "message": "Failed to retrieve estimate details from Zoho Books response"
                }, 500

            imported_lead["zoho_books_estimate_response"] = zoho_books_estimate_data
            imported_lead["estimate_id"] = estimate_id
            imported_lead["estimate_number"] = estimate_number
            imported_lead["estimate_url"] = estimate_url
            response_data.append(imported_lead)

        return {
            "status": "success",
            "data": response_data
        }, 200

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }, 500