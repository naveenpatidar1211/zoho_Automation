import os
from flask import Flask, request, jsonify
from store_lead import store_lead
from convert_lead import convert_lead
from import_account import import_account
from create_estimate import create_estimate
from send_estimate import send_estimate
from send_invoices import send_invoices
from apscheduler.schedulers.background import BackgroundScheduler
from dotenv import load_dotenv
from flask_cors import CORS
import os

from compress_image import compress_base64_image

from flask import Flask, request, jsonify
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import tempfile
import os
import base64
from io import BytesIO

from sqlalchemy import or_




import json
from flask_jwt_extended import JWTManager
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager, create_access_token
from werkzeug.security import check_password_hash
from datetime import timedelta, datetime, timezone
import psycopg2.extras
from models import db,User,Security_guard  # Assuming `db = SQLAlchemy()` is defined here
from werkzeug.security import generate_password_hash
import requests
import base64
from flask import jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask_cors import CORS
 # You need to define this or use SQLAlchemy directly
import io
from helpers import approved,form_submit,email_sender
from image_processing import generate_fastguard_id
from email_helpers import guard_email,reject_email


app = Flask(__name__)
app.config['MAX_FORM_MEMORY_SIZE'] = 50 * 1024 * 1024   # 50 MB in RAM
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024     # 50 MB total request size

# Database config
DB_USER = os.environ.get("DB_USER")
DB_PASSWORD = os.environ.get("DB_PASSWORD")
DB_HOST = os.environ.get("DB_HOST")
DB_PORT = os.environ.get("DB_PORT")
DB_NAME = os.environ.get("DB_NAME")
app.config['SQLALCHEMY_DATABASE_URI'] = f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# JWT config
app.config["JWT_SECRET_KEY"] = os.environ.get("JWT_SECRET_KEY")
app.config["JWT_REFRESH_TOKEN_EXPIRES"] = timedelta(days=30)
jwt = JWTManager(app)




# Initialize DB and migration
db.init_app(app)
migrate = Migrate(app, db)

with app.app_context():
    db.create_all()






# Load environment variables
load_dotenv()

CORS(app)

SCHEDULER_INTERVAL_MINUTES = int(os.getenv('SCHEDULER_INTERVAL_MINUTES', 5))

@app.route('/submit_lead', methods=['POST'])
def submit_lead():
    print("hello")
    try:
        json_data = request.get_json()
        print(json_data)
        if not json_data or "data" not in json_data:
            return jsonify({"status": "error", "message": "'data' key missing."}), 400

        lead_data_list = json_data["data"]
        all_step_responses = []

        store_result, store_status = store_lead(lead_data_list)
        if store_status != 200:
            return jsonify(store_result), store_status
        stored_leads = store_result["data"]
#       total = stored_leads[0]['cost_details']['Total']
        all_step_responses.append({"step": "store_lead", "response": store_result})
        #total = stored_leads[0]['cost_details']['Total']
#       print("aayaaaaa",total)

        if stored_leads[0]['cost_details']['Total'] < 300:
           return jsonify({"message": "Form not submitted quotation should be greater than $300."}), 200
        convert_result, convert_status = convert_lead(lead_data_list, stored_leads)
        if convert_status != 200:
            return jsonify(convert_result), convert_status
        converted_leads = convert_result["data"]
        all_step_responses.append({"step": "convert_lead", "response": convert_result})

        import_result, import_status = import_account(converted_leads)
        if import_status != 200:
            return jsonify(import_result), import_status
        imported_leads = import_result["data"]
        all_step_responses.append({"step": "import_account", "response": import_result})

        estimate_result, estimate_status = create_estimate(lead_data_list, imported_leads)
        if estimate_status != 200:
            return jsonify(estimate_result), estimate_status
        estimated_leads = estimate_result["data"]
        all_step_responses.append({"step": "create_estimate", "response": estimate_result})

        send_result, send_status = send_estimate(lead_data_list, estimated_leads)
        if send_status != 200:
            return jsonify(send_result), send_status
        all_step_responses.append({"step": "send_estimate", "response": send_result})

        return jsonify({
            "status": "success",
            "message": "Form Submited Successfully Check Your Mail",
            "skip_mandatory": False
        }), 200

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/trigger_invoices', methods=['POST'])
def trigger_invoices():
    """Manually trigger the send_invoices function."""
    try:
        result, status = send_invoices()
        return jsonify(result), status
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    


@app.route('/fastguard_id', methods=['POST'])
def process_passport():
    try:
        passport_file = request.files['passport_image']
        name = request.form['name']
        fire_text = request.form['badge']
        date_new = request.form['date_new']
        expiry_new = request.form['expiry_new']
        email = request.form['email']   

       
        max_guard_id = db.session.query(db.func.max(Security_guard.guard_id)) \
                                 .filter_by(status='approved').scalar()

        if max_guard_id is None:
            new_guard_id = 1   # start from 001 if no records
        else:
            new_guard_id = int(max_guard_id) + 1

       
        formatted_guard_id = str(new_guard_id).zfill(3)

        # Save passport temporarily
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".jpg")
        passport_path = temp_file.name
        passport_file.save(passport_path)
        temp_file.close()

        img_base64 = generate_fastguard_id(
            passport_path,
            name,
            fire_text,
            date_new,
            expiry_new,
            formatted_guard_id   
        )
        compressed_b64, _ = compress_base64_image(img_base64, quality=30)
        os.remove(passport_path)

        
        guard = Security_guard.query.filter_by(email=email).first()
        if not guard:
            return jsonify({"status": "error", "message": "Guard not found"}), 404

        
        guard.guard_badge = compressed_b64
        guard.guard_id = formatted_guard_id

        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "Guard updated successfully",
            "assigned_id": formatted_guard_id,
            "email": email,
            "guard_badge": compressed_b64
        })

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500




@app.route("/signup", methods=["POST"])
def signup():
    try:
        data = request.get_json()
        username = data.get("username")
        password = data.get("password")

        if not username or not password:
            return jsonify({"msg": "Email and password are required"}), 400

        
        if User.query.filter_by(username=username).first():
            return jsonify({"msg": "Email already registered"}), 409

        
        hashed_password = generate_password_hash(password)

       
        new_user = User(username=username, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()

        return jsonify({"msg": "User created successfully"}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500



@app.route("/login", methods=["POST"])
def login():
    try:
        username = request.json.get("username")
        password = request.json.get("password")

        if not username or not password:
            return jsonify({"msg": "Missing username or password"}), 400

        user = User.query.filter_by(username=username).first()

        if user is None or not check_password_hash(user.password, password):
            return jsonify({"msg": "invalid username or password"}), 400

        expires_delta = timedelta(days=30)
        access_token = create_access_token(identity=user.username, expires_delta=expires_delta)
        expires_at = datetime.now(timezone.utc) + expires_delta

        return jsonify(
            access_token=access_token,
            expires_at=expires_at.isoformat()
        ), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500




@app.route('/submit', methods=['POST'])
def submit():
    try:
        data = request.form

        inserted_id,email,fullname = form_submit(data,db)

        checked = email_sender(inserted_id,email,fullname)
        print("checked",checked)
        check = guard_email(email)
        print("checkkkkkk",check)
        return jsonify({'msg': 'data inserted'}), 201
    except ValueError as ve:
        return jsonify({'error': str(ve)}), 400

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/delete_guard', methods=['DELETE'])
@jwt_required()
def delete_guard_by_id():
    guard_id = request.args.get('id', type=int)

    if guard_id is None:
        return jsonify({'error': 'Guard ID is required as a query parameter'}), 400

    try:
        guard = Security_guard.query.get(guard_id)
        if not guard:
            return jsonify({'error': f'Security guard with ID {guard_id} not found'}), 404

        db.session.delete(guard)
        db.session.commit()
        return jsonify({'msg': f'Security guard with ID {guard_id} deleted successfully'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/guard', methods=['GET'])
@jwt_required()
def get_resume_base64():
    try:
        current_user = get_jwt_identity()
        user_id = request.args.get('id')

        if not user_id or not user_id.isdigit():
            return jsonify({'error': 'Invalid or missing user ID'}), 400

        record = Security_guard.query.get(int(user_id))

        if not record:
            return jsonify({'error': 'No record found'}), 404

        data = {
            'id': record.id,
            'email': record.email,
            'first_name': record.first_name,
            'last_name': record.last_name,
            'full_name': record.full_name,
            'street_address': record.street_address,
            'city': record.city,
            'country': record.country,
            'state': record.state,
            'zip_code': record.zip_code,
            'cell_phone': record.cell_phone,
            'referral': record.referral,
            'on_call': record.on_call,
            'smartphone': record.smartphone,
            'job_alerts': record.job_alerts,
            'license': record.license,
            'background': record.background,
            'transport': record.transport,
            'privacy_consent': record.privacy_consent,
            'gender': record.gender,
            'ethnicity': record.ethnicity,
            'veteran_status': record.veteran_status,
            'disability_status': record.disability_status,
            'file_type': record.file_type,
            'file_name': record.file_name,
            'license_number': record.license_number,
            'expiration_date': record.expiration_date,
            'status': record.status,
            'unarmed': record.unarmed,
            'armed': record.armed,
            'notes': record.notes,
            'security_guard_license': record.Security_guard_license,
            'driver_license': record.driver_license,
            'social_security_card': record.social_security_card,
            'firewatch_certificate': record.firewatch_certificate,
            'english_language': record.english_language,
            'guard_badge': record.guard_badge

        }

        if record.images:
            data['images'] = [{k: v} for k, v in record.images.items()]

        if record.resume:
            data['resume'] = base64.b64encode(record.resume).decode('utf-8')

        return jsonify({'data': data}), 200

    except Exception as e:
        return jsonify({'error': 'An error occurred', 'message': str(e)}), 500

@app.route('/all-security-guards', methods=['GET'])
@jwt_required()
def get_all_guards():
    try:
        current_user = get_jwt_identity()

        records = Security_guard.query.with_entities(
            Security_guard.id,
            Security_guard.email,
            Security_guard.first_name,
            Security_guard.last_name,
            Security_guard.full_name,
            Security_guard.street_address,
            Security_guard.city,
            Security_guard.country,
            Security_guard.state,
            Security_guard.zip_code,
            Security_guard.cell_phone,
            Security_guard.referral,
            Security_guard.on_call,
            Security_guard.smartphone,
            Security_guard.job_alerts,
            Security_guard.license,
            Security_guard.background,
            Security_guard.transport,
            Security_guard.privacy_consent,
            Security_guard.gender,
            Security_guard.ethnicity,
            Security_guard.veteran_status,
            Security_guard.disability_status,
            Security_guard.file_type,
            Security_guard.file_name,
            Security_guard.license_number,
            Security_guard.expiration_date,
            Security_guard.status
        ).filter(Security_guard.status == None).all()

        if not records:
            return jsonify({'msg': 'no data found'}), 404

        result = [dict(zip([
            'id', 'email', 'first_name', 'last_name', 'full_name', 'street_address', 'city', 'country', 'state',
            'zip_code', 'cell_phone', 'referral', 'on_call', 'smartphone', 'job_alerts', 'license', 'background',
            'transport', 'privacy_consent', 'gender', 'ethnicity', 'veteran_status', 'disability_status',
            'file_type', 'file_name', 'license_number', 'expiration_date', 'status'
        ], record)) for record in records]

        return jsonify({'data': result}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500





@app.route("/reset-password", methods=["POST"])
def forgot_password():
    try:
        data = request.json
        username = data.get("username")
        old_password = data.get("old_password")
        new_password = data.get("new_password")

        if not username or not old_password or not new_password:
            return jsonify({"msg": "Missing fields"}), 400

        user = User.query.filter_by(username=username).first()

        if not user or not check_password_hash(user.password, old_password):
            return jsonify({"msg": "Invalid username or old password"}), 401

        user.password = generate_password_hash(new_password)
        db.session.commit()

        return jsonify({"msg": "Password updated successfully"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500





@app.route('/approve_status', methods=['POST'])
@jwt_required()
def approve_status():
    try:
        current_user = get_jwt_identity()

        data = request.get_json()
        status = data.get('status')
        user_id = data.get('id')
        date = data.get('date')
        
        user = Security_guard.query.get(user_id)
        print("user",user.first_name)
        email = user.email

        if not user:
            return jsonify({'error': 'No record found'}), 404

        if status == 'approved':
            update = approved(user,status,date)
            db.session.commit()
            return update
        else:
            reject_email(email)   
            print("reject email success")
        user.status = status
        db.session.commit()

        return jsonify({'msg':'Not approved'}),200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500



@app.route('/update_notes', methods=['PUT'])
@jwt_required()
def update_notes():
    data = request.get_json()

    user_id = data.get('id')
    notes = data.get('notes')

    user = Security_guard.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    user.notes = notes
    db.session.commit()
    return jsonify({'message': 'notes updated successfully'})



@app.route('/guards_status', methods=['GET'])
@jwt_required()
def guards_status():
    try:
        # current_user = get_jwt_identity()
        status = request.args.get('status')
        name = request.args.get('name')
        page = int(request.args.get('page', 1))  
        per_page = 10  

        if not status:
            return jsonify({'error': 'Status parameter is required'}), 400

        # Base query with status
        query = Security_guard.query.filter_by(status=status)

        # Apply optional filters
        if name:
            query = query.filter(
                or_(
                    Security_guard.full_name.ilike(f"%{name}%"),
                    Security_guard.email.ilike(f"%{name}%")
                )
            )

        records = query.offset((page - 1) * per_page).limit(per_page).all()

        result = []
        for record in records:
            data = {
                'id': record.id,
                'email': record.email,
                'first_name': record.first_name,
                'last_name': record.last_name,
                'full_name': record.full_name,
                'street_address': record.street_address,
                'city': record.city,
                'country': record.country,
                'state': record.state,
                'zip_code': record.zip_code,
                'cell_phone': record.cell_phone,
                'referral': record.referral,
                'on_call': record.on_call,
                'smartphone': record.smartphone,
                'job_alerts': record.job_alerts,
                'license': record.license,
                'background': record.background,
                'transport': record.transport,
                'privacy_consent': record.privacy_consent,
                'gender': record.gender,
                'ethnicity': record.ethnicity,
                'veteran_status': record.veteran_status,
                'disability_status': record.disability_status,
                'file_type': record.file_type,
                'file_name': record.file_name,
                'license_number': record.license_number,
                'expiration_date': record.expiration_date,
                'status': record.status
            }
            result.append(data)

        if not result:
            return jsonify({'msg': 'No Data Found'}), 200

        return jsonify({
            'page': page,
            'per_page': per_page,
            'total': query.count(),
            'data': result
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


JSON_FILE = r"data.json"

@app.route('/get-guard-price', methods=['GET'])
@jwt_required()
def get_json():
    
    with open('data.json', "r") as f:
        data = json.load(f)
    
    return jsonify(data)


@app.route('/update-guard-price', methods=['PUT'])
@jwt_required()
def update_json():
    new_data = request.get_json()

    if not new_data:
        return jsonify({"error": "No data provided"}), 400

    with open(JSON_FILE, "w") as f:
        json.dump(new_data, f, indent=4)

    return jsonify({"message": "JSON updated successfully", "data": new_data})


if __name__ == '__main__':
    app.run(debug=False, port=5000)