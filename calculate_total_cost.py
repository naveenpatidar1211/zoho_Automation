
from datetime import datetime, timedelta
import json

# Load pricing data

def calculate_total_cost(lead_data):
    with open('data.json', 'r') as f:
        PRICING_DATA = json.load(f)

    state = lead_data.get("Service_State2", "")
    security_type = lead_data.get("Services_Needed_New", ["Unarmed Security"])[0]
    num_guards = int(lead_data.get("Number_of_Guards", 1))

    # Dates
    start_date = datetime.strptime(lead_data["Start_date"], "%Y-%m-%d")
    end_date = datetime.strptime(lead_data["End_date"], "%Y-%m-%d")
    count = (end_date - start_date).days + 1

    # Determine hourly rate
    base_hourly_rate = 0
    for territory in PRICING_DATA.values():
        if state in territory:
            pricing = territory[state]
            security_type_map = {
                "Unarmed Security": "Unarmed Security",
                "Armed Security": "Armed Security",
                "Fire Watch Guard": "Fire Watch Guard",
                "Body Guard Unarmed": "Body Guard Unarmed",
                "Body Guard Armed": "Body Guard Armed",
                "Body Guard with Suit": "Body Guard with Suit",
                "Employee Termination": "Employee Termination"
            }
            pricing_key = security_type_map.get(security_type, "")
            if pricing_key and pricing_key in pricing:
                base_hourly_rate = pricing[pricing_key]
                if isinstance(base_hourly_rate, str) and '-' in base_hourly_rate:
                    base_hourly_rate = float(base_hourly_rate.split('-')[0].replace('$', '').strip())
                elif isinstance(base_hourly_rate, str):
                    base_hourly_rate = float(base_hourly_rate.replace('$', '').strip())
                break

    # Calculate total hours
    is_247 = lead_data.get("is_24/7", False)
    is_per_day = lead_data.get("is_per_day", False)


    total_hours = 0
    daily_hours = 0
    count = 0
    print("44444",is_247)
    print("56666666666666",is_per_day)
    if is_247:
        start_time_str = lead_data["Start_time"]
        end_time_str = lead_data.get("End_time", start_time_str)
        start_datetime_str = f"{lead_data['Start_date']} {start_time_str}"
        end_datetime_str = f"{lead_data['End_date']} {end_time_str}"

        try:
            start_datetime = datetime.strptime(start_datetime_str, "%Y-%m-%d %H:%M")
            end_datetime = datetime.strptime(end_datetime_str, "%Y-%m-%d %H:%M")
        except ValueError:
            raise ValueError("Invalid time format. Expected format: HH:MM")

        time_diff = end_datetime - start_datetime
        total_hours = time_diff.total_seconds() / 3600
        count = time_diff.days
        daily_hours = 24

    elif is_per_day:
        start_date = datetime.strptime(lead_data["Start_date"], "%Y-%m-%d")
        end_date = datetime.strptime(lead_data["End_date"], "%Y-%m-%d")
        total_hours = lead_data["total_hours"]

    else:
        start_date = datetime.strptime(lead_data["Start_date"], "%Y-%m-%d")
        end_date = datetime.strptime(lead_data["End_date"], "%Y-%m-%d")
        count = (end_date - start_date).days + 1

        dummy_date = datetime(2000, 1, 1)
        try:
            start_time = datetime.strptime(lead_data["Start_time"], "%H:%M")
            end_time = datetime.strptime(lead_data.get("End_time", lead_data["Start_time"]), "%H:%M")
        except ValueError:
            raise ValueError("Invalid time format. Expected HH:MM.")

        start_dt = dummy_date.replace(hour=start_time.hour, minute=start_time.minute)
        end_dt = dummy_date.replace(hour=end_time.hour, minute=end_time.minute)

        if end_dt <= start_dt:
            end_dt += timedelta(days=1)

        daily_hours = round((end_dt - start_dt).total_seconds() / 3600, 2)
        total_hours = daily_hours * count

    # Total calculation
    total_hours *= num_guards
    subtotal = round(base_hourly_rate * total_hours, 2)
    tax_amount = round(subtotal * 0.12, 2)
    total = round(subtotal + tax_amount, 2)

    # Construct response
    cost_details = {
        "Count": count,
        "Daily_Hours": daily_hours,
        "Hourly_Rate": base_hourly_rate,
        "No_of_Guards": num_guards,
        "Subtotal": subtotal,
        "Insurance (12%)": tax_amount,
        "Total": total,
        "Total_Hours": total_hours
    }

    # if state == "Florida":
    cost_details.update({
        "tax_exemption_code": "",
        "tax_id": "1630049000043704037",
        "tax_amount": str(tax_amount)
    })
    # # else:
    #     cost_details.update({
    #         "tax_exemption_code": "OUT OF STATE",
    #         "tax_authority_name": "IRS",
    #         "tax_id": ""
    #     })

    return cost_details