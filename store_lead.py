



from datetime import datetime
import requests
from tokens_generate import get_valid_access_token
from calculate_total_cost import calculate_total_cost
from dotenv import load_dotenv
import os


# Load environment variables from .env file
load_dotenv()

# Access environment variables
USER_EMAIL = os.getenv("USER_EMAIL")
USER_NAME = os.getenv("USER_NAME")
USER_ID = os.getenv("USER_ID")






def store_lead(lead_data_list):
    try:
        response_data = []
        access_token = get_valid_access_token()
        
        headers = {
            "Authorization": f"Zoho-oauthtoken {access_token}",
            "Content-Type": "application/json"
        }

        for lead_data in lead_data_list:
            cost_details = calculate_total_cost(lead_data)
            if lead_data.get('is_24/7'):
                try:
                    print("herettttt")
                    start_time = datetime.strptime(lead_data["Start_time"], "%H:%M")
                    end_time = datetime.strptime(lead_data.get("End_time", lead_data["Start_time"]), "%H:%M")
                except ValueError:
                    return {
                        "status": "error",
                        "message": "Invalid time format. Use HH:MM."
                    }, 400

                start_date = datetime.strptime(lead_data["Start_date"], "%Y-%m-%d")
                end_date = datetime.strptime(lead_data["End_date"], "%Y-%m-%d")
                count = cost_details.get("Count")
                num_guards = int(lead_data.get("Number_of_Guards", 1))
                service_type = lead_data.get("Services_Needed_New", ["Unarmed Security"])[0]

                start_time_str = start_time.strftime("%I:%M %p").lstrip("0")
                end_time_str = end_time.strftime("%I:%M %p").lstrip("0")
                start_date_str = start_date.strftime("%d-%m-%Y")
                end_date_str = end_date.strftime("%d-%m-%Y")

                days_and_hours = (
                    f"Start Date: {start_date_str}\n"
                    f"End Date: {end_date_str}\n\n"
                    f"Start Time: {start_time_str}\n"
                    f"End Time: {end_time_str}"
                )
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
                    
                    days_and_hours = (
                        f"Start Date: {start_date_str}\n"
                        f"End Date: {end_date_str}\n\n"
                        f"Start Time Weekdays: {weekday_start_time_str}\n"
                        f"End Time Weekdays: {weekday_end_time_str}\n"
                        
                    )
                    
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
                    
            zoho_lead = {
                "Lead_Source": "Web Form",
                "Email_Opt_Out": False,
                "$zia_owner_assignment": "owner_recommendation_unavailable",
                "Billing_State1": lead_data.get("Billing_State1", ""),
                "City": lead_data.get("City", ""),
                "Company": lead_data.get("Company", ""),
                "Country": lead_data.get("Country", ""),
                "Currency": lead_data.get("Currency", "USD"),
                "Days_and_hours": days_and_hours,
                "Description": description,
                "Email": lead_data.get("Email", ""),
                "First_Name": lead_data.get("First_Name", ""),
                "Last_Name": lead_data.get("Last_Name", ""),
                "Layout": {"id": "3616237000000091055"},
                "Lead_Status": "Contacted by Email",
                "Location_Business_Name": lead_data.get("Location_Business_Name", ""),
                "Mobile": lead_data.get("Mobile", ""),
                "Number_of_Guards": lead_data.get("Number_of_Guards", "1"),
                "Owner": {
                    "id": USER_ID,
                    "full_name": USER_EMAIL,
                    "name": USER_NAME
                },
                "Service_City": lead_data.get("Service_City", ""),
                "Service_Loc_Business_Name": lead_data.get("Service_Loc_Business_Name", ""),
                "Service_Needed1": "-None-",
                "Service_State2": lead_data.get("Service_State2", ""),
                "Service_Street_1": lead_data.get("Service_Street_1", ""),
                "Service_Zip_Code": lead_data.get("Service_Zip_Code", ""),
                "Services_Needed_New": lead_data.get("Services_Needed_New", ["Unarmed Security"]),
                "Street": lead_data.get("Street", ""),
                "Zip_Code": lead_data.get("Zip_Code", ""),
                "gotoconnectmessagingsmstextingextension__Goto_Opt_Out": False,
                "zia_suggested_users": {}
            }

            zoho_lead_payload = {
                "data": [zoho_lead],
                "skip_mandatory": False
            }

            zoho_create_lead_response = requests.post(
                "https://www.zohoapis.com/crm/v7/Leads",
                headers=headers,
                json=zoho_lead_payload
            )

            if zoho_create_lead_response.status_code not in (200, 201):
                return {
                    "status": "error",
                    "message": f"Failed to save lead to Zoho CRM: {zoho_create_lead_response.text}"
                }, 500

            zoho_create_data = zoho_create_lead_response.json()
            lead_id = None
            for record in zoho_create_data.get("data", []):
                if record.get("code") == "SUCCESS":
                    lead_id = record["details"]["id"]
                    break

            if not lead_id:
                return {
                    "status": "error",
                    "message": "Failed to retrieve lead ID from Zoho CRM response"
                }, 500

            zoho_lead["id"] = lead_id

        
            response_data.append({
                "data": zoho_lead,
                "cost_details": cost_details,
                "create_lead_response": zoho_create_data
            })

        return {
            "status": "success",
            "data": response_data
        }, 200

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }, 500