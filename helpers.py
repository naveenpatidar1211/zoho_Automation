import os
import base64
import requests
import io
from flask import jsonify,request
import json
from compress_image import compress_base64_image
from models import Security_guard
from email.mime.text import MIMEText
import smtplib
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from tokens_generate import get_valid_access_token

import imghdr
import threading

def fix_base64_padding(s):
    return s + '=' * (-len(s) % 4)


def str_to_bool(s):
    if isinstance(s, bool):
        return s
    if s.lower() in ['true', 'yes', '1', 'on']:
        return True
    elif s.lower() in ['false', 'no', '0', 'off']:
        return False
    else:
        raise ValueError(f"Cannot convert {s} to bool")


def upload_file_threaded(file_name, file_content, mime_type, access_token, uploaded_file_ids):
    try:
        file_obj = io.BytesIO(file_content)
        file_obj.name = file_name
        files = {'file': (file_obj.name, file_obj, mime_type)}

        response = requests.post(
            'https://crm.zoho.com/crm/v2/files',
            headers={'Authorization': f'Zoho-oauthtoken {access_token}'},
            files=files
        )

        if response.status_code == 200:
            file_id = response.json()['data'][0]['details']['id']
            uploaded_file_ids.append(file_id)
            print(f"{file_name} uploaded successfully. File ID: {file_id}")
        else:
            print(f"Failed to upload {file_name}. Status: {response.status_code}, Details: {response.text}")
    except Exception as e:
        print(f"Error uploading {file_name}: {e}")


def approved(user, status, date):
    access_token = get_valid_access_token()
    print("rrrrr", access_token)

    vendor_data = {
        "data": [
            {
                "Vendor_Name": user.full_name,
                "Email": user.email,
                "Phone": user.cell_phone,
                "City": user.city,
                "Contact_Name": user.full_name,
                "Country": user.country,
                "State": user.state,
                "Street": user.street_address,
                "Zip_Code": user.zip_code,
                "Hour": user.cell_phone,
                "GL_Account": "Sub Contractor",
                "Description": "Subcontractor specializing in security services",
                "Billing_City": "San Francisco",
                "Billing_State": "CA",
                "Billing_Country": "USA",
                "Billing_Street": "123 Market St",
                "Billing_Code": "94105",
                "Category": date,
                "Owner": {
                    "id": os.environ.get("USER_ID"),
                    "full_name": os.environ.get("USER_NAME"),
                    "name": os.environ.get("USER_NAME")
                }
            }
        ],
        "skip_mandatory": False
    }

    headers = {
        "Authorization": f"Zoho-oauthtoken {access_token}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.post("https://www.zohoapis.com/crm/v2/Vendors", headers=headers, json=vendor_data)
        response.raise_for_status()

        if response.status_code != 201:
            return jsonify({'error': 'Failed to create vendor', 'details': response.text}), 500

        record_id = response.json()['data'][0]['details']['id']
        print("Vendor created successfully. Record ID:", record_id)

        uploaded_file_ids = []
        upload_threads = []

        # Upload images
        if user.images:
            for name, base64_str in user.images.items():
                try:
                    if base64_str.startswith("data:"):
                        base64_str = base64_str.split(",")[1]

                    file_bytes = base64.b64decode(fix_base64_padding(base64_str))
                    file_name = f"{name}.jpg"
                    mime_type = 'image/jpeg'

                    t = threading.Thread(
                        target=upload_file_threaded,
                        args=(file_name, file_bytes, mime_type, access_token, uploaded_file_ids)
                    )
                    t.start()
                    upload_threads.append(t)
                except Exception as e:
                    print(f"Error processing image {name}: {e}")

        # Upload resume
        if user.resume:
            t = threading.Thread(
                target=upload_file_threaded,
                args=(user.file_name, user.resume, user.file_type, access_token, uploaded_file_ids)
            )
            t.start()
            upload_threads.append(t)
        else:
            print("No resume found for user.")

        # Upload base64 documents
        for attr, prefix in [
            (user.Security_guard_license, "Security_guard_license"),
            (user.driver_license, "driver_license"),
            (user.social_security_card, "social_security_card"),
            (user.firewatch_certificate, "firewatch_certificate"),
        ]:
            if attr and 'image' in attr and attr['image']:
                try:
                    base64_str = attr['image'].split(',')[-1]
                    image_bytes = base64.b64decode(base64_str)
                    image_type = imghdr.what(None, h=image_bytes)

                    mime_map = {
                        'jpeg': 'image/jpeg',
                        'png': 'image/png',
                        'gif': 'image/gif',
                        'bmp': 'image/bmp',
                        'tiff': 'image/tiff'
                    }

                    mime_type = mime_map.get(image_type, 'application/octet-stream')
                    ext = 'jpg' if image_type == 'jpeg' else image_type or 'bin'
                    file_name = f"{prefix}.{ext}"

                    t = threading.Thread(
                        target=upload_file_threaded,
                        args=(file_name, image_bytes, mime_type, access_token, uploaded_file_ids)
                    )
                    t.start()
                    upload_threads.append(t)

                except Exception as e:
                    print(f"Error uploading {prefix}: {e}")
            else:
                print(f"No image found for {prefix}.")

        # Wait for all uploads
        for t in upload_threads:
            t.join()

        # Create notes in batches
        if uploaded_file_ids:
            max_attachments_per_note = 5
            for i in range(0, len(uploaded_file_ids), max_attachments_per_note):
                batch_ids = uploaded_file_ids[i:i + max_attachments_per_note]
                note_payload = {
                    "data": [
                        {
                            "Parent_Id": {"id": record_id},
                            "$se_module": "Vendors",
                            "Note_Title": "Uploaded Resume and Images" if i == 0 else f"Additional Attachments (batch {i // 5 + 1})",
                            "Note_Content": "This note includes file attachments.",
                            "$attachments": [{"id": fid} for fid in batch_ids]
                        }
                    ]
                }

                note_response = requests.post(
                    f'https://crm.zoho.com/crm/v9/Vendors/{record_id}/Notes',
                    headers={
                        'Authorization': f'Zoho-oauthtoken {access_token}',
                        'Content-Type': 'application/json'
                    },
                    json=note_payload
                )

                if note_response.status_code == 201:
                    print(f"Note batch {(i // 5) + 1} created successfully.")
                else:
                    return jsonify({'error': f'Failed to create note batch {(i // 5) + 1}', 'details': note_response.text}), 500

        # Final status update
        user.status = status
        print("User status updated:", user.status)
        return jsonify({'msg': 'Data inserted in Zoho CRM with file(s)'}), 200

    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP error occurred: {http_err}")
        return jsonify({'error': 'HTTP error occurred', 'details': str(http_err)}), 500
    except Exception as e:
        print(f"An error occurred: {e}")
        return jsonify({'error': 'An unexpected error occurred', 'details': str(e)}), 500




def form_submit(data,db):
    email = data.get('email')

    existing_guard = Security_guard.query.filter_by(email=email).first()
    if existing_guard:
        raise ValueError("Email is already registered.")
    first_name = data.get('first_name')
    last_name = data.get('last_name')
    street_address = data.get('street_address')
    city = data.get('city')
    country = data.get('country')
    state = data.get('state')
    zip_code = data.get('zip_code')
    cell_phone = data.get('cell_phone')
    email = data.get('email')
    images = request.form.get('images')
    referral = data.get('referral')
    on_call = data.get('on_call')
    smartphone = data.get('smartphone')
    job_alerts = data.get('job_alerts')
    license = data.get('license')
    background = data.get('background')
    transport = data.get('transport')
    privacy_consent = data.get('privacy_consent')
    privacy_consent = str_to_bool(privacy_consent)

    gender = data.get('gender')
    ethnicity = data.get('ethnicity')
    veteran_status = data.get('veteran_status')
    disability_status = data.get('disability_status')


    license_number = data.get("license_number")

    expiration_date_str = request.form.get('expiration_date')  
    expiration_date = None
    armed = data.get('armed')
    unarmed = data.get('unarmed')

    english_language = data.get('english_language')
    security_guard_license = data.get('security_guard_license')
    driver_license = data.get('driver_license')
    social_security_card = data.get('social_security_card')
    firewatch_certificate = data.get('firewatch_certificate')

    if expiration_date_str:
        try:
            expiration_date = datetime.strptime(expiration_date_str, "%Y-%m-%d").date()
            print("eeee",expiration_date)
        except ValueError:
            return jsonify({"error": "Invalid expiration_date format. Use YYYY-MM-DD"}), 400

    document_fields = [
    'security_guard_license',
    'driver_license',
    'social_security_card',
    'firewatch_certificate'
]

    # Extract, compress, and wrap each base64 image
    compressed_documents = {}

    for field in document_fields:
        raw_b64 = data.get(field)
        if raw_b64:
            compressed_b64, _ = compress_base64_image(raw_b64, quality=30)
            compressed_documents[field] = {"image": compressed_b64}
        else:
            compressed_documents[field] = None

    #add longitute and laptitude

   

    
    full_name = data.get("full_name")
    resume_file = request.files.get('resume')
    resume_data = resume_file.read() if resume_file else None
    mime_type = resume_file.mimetype if resume_file else None
    file_name = resume_file.filename if resume_file else None
    images = json.loads(images) if images else None
    print("3333333333")
    if images and isinstance(images, dict):
        print("5555555")
        for key in images:
            if isinstance(images[key], str) and images[key].startswith('data:image'):
                print("7777777")
                compressed_b64, size_kb = compress_base64_image(images[key], quality=30)
                images[key] = compressed_b64
                print(f"✅ Compressed '{key}' image size: {size_kb:.2f} KB")
    # print("dataaaaaa",images)
    
    new_guard = Security_guard(
        email=email,
        resume=resume_data,
        file_type=mime_type,
        file_name=file_name,
        first_name=first_name,
        last_name=last_name,
        street_address=street_address,
        city=city,
        country=country,
        state=state,
        zip_code=zip_code,
        cell_phone=cell_phone,
        referral=referral,
        on_call=on_call,
        smartphone=smartphone,
        job_alerts=job_alerts,
        license=license,
        background=background,
        transport=transport,
        privacy_consent=privacy_consent,
        gender=gender,
        ethnicity=ethnicity,
        veteran_status=veteran_status,
        disability_status=disability_status,
        full_name=full_name,
        images = images,
        license_number = license_number,
        expiration_date = expiration_date,
        Security_guard_license = compressed_documents['security_guard_license'],
        driver_license = compressed_documents['driver_license'],
        social_security_card = compressed_documents['social_security_card'],
        firewatch_certificate = compressed_documents['firewatch_certificate'],
        armed = armed,
        unarmed = unarmed,
        english_language = english_language,

    )

    db.session.add(new_guard)
    db.session.commit()
    inserted_id = new_guard.id
    print("data inserted")
    return inserted_id,email,full_name


def email_sender(inserted_id,email,fullname):
    sender_email = os.environ.get("EMAIL_SENDER")
    receiver_email = os.environ.get("ADMIN_EMAIL")
    app_password = os.environ.get("EMAIL_APP_PASSWORD")

    subject = "New Form Submission Received"

    # Enhanced HTML email
    html = f"""
<html>
  <body style="margin: 0; padding: 0; font-family: Arial, sans-serif; background-color: #f4f4f4;">
    <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
      <tr>
        <td align="center" style="padding: 20px 0;">
          <table border="0" cellpadding="0" cellspacing="0" width="600" style="background-color: #ffffff; border-radius: 8px; overflow: hidden; box-shadow: 0 0 5px rgba(0,0,0,0.1);">
                                                                                                                                                                                                        
            <!-- Header -->
            <tr>
              <td align="center" bgcolor="#D7A631" style="padding: 20px;">
                <h1 style="color: #000000; margin: 0;">Fastguard Notification</h1>
              </td>
            </tr>

            <!-- Body -->
            <tr>
              <td style="padding: 30px;">
                <h2 style="color: #333333;">Form Submission Alert</h2>
                <p style="font-size: 16px; color: #555555;">
                  <strong>{fullname} ({email})</strong> has successfully submitted a form.
                  It has been recorded in the database.
                </p>
                <p style="font-size: 16px; color: #555555;">
                  Please log in to the admin dashboard to <strong>approve</strong> or <strong>decline</strong> this user.
                </p>
                <p style="margin-top: 20px;">
                  <a href="https://www.securityguardbank.com/UserDetailView/{inserted_id}" style="background-color: #1a73e8; color: #ffffff; padding: 12px 20px; text-decoration: none; border-radius: 4px; display: inline-block;">
                    Go to User Detail
                  </a>
                </p>
              </td>
            </tr>

            <!-- Footer -->
            <tr>
              <td bgcolor="#f4f4f4" align="center" style="padding: 20px; font-size: 13px; color: #888888;">
                This is an automated email from <strong>Fastguard Service</strong>. Please do not reply.
              </td>
            </tr>

          </table>
        </td>
      </tr>
    </table>
  </body>
</html>
"""


    # Compose the email
    msg = MIMEMultipart("alternative")
    msg['Subject'] = subject
    msg['From'] = sender_email
    msg['To'] = receiver_email

    msg.attach(MIMEText(html, "html"))

    # Send the email
    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(sender_email, app_password)
    server.sendmail(sender_email, receiver_email, msg.as_string())
    server.quit()

    print("Structured HTML email sent to admin successfully.")
    return "success"