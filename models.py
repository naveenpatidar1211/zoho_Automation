from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy import Date
db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

    
class Security_guard(db.Model):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    # Contact Info
    email = db.Column(db.String(255), nullable=False)
    resume = db.Column(db.LargeBinary, nullable=False)

    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    street_address = db.Column(db.String(255), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    country = db.Column(db.String(50), nullable=False)
    state = db.Column(db.String(50), nullable=False)
    zip_code = db.Column(db.String(15), nullable=False)
    cell_phone = db.Column(db.String(25), nullable=False)

    # Referral
    referral = db.Column(db.String(100), nullable=False)

    # Additional Questions
    on_call = db.Column(db.String(3), nullable=False)       # Will store 'yes' or 'no'
    smartphone = db.Column(db.String(3), nullable=False)
    job_alerts = db.Column(db.String(3), nullable=False)
    license = db.Column(db.String(3), nullable=False)
    background = db.Column(db.String(3), nullable=False)
    transport = db.Column(db.String(3), nullable=False)
      # Yes/No

    # Privacy
    privacy_consent = db.Column(db.Boolean, nullable=False)

    # Voluntary Info
    gender = db.Column(db.String(50), nullable=False)
    ethnicity = db.Column(db.String(100), nullable=False)

    # Veteran Status
    veteran_status = db.Column(db.String(20), nullable=True)
    disability_status = db.Column(db.String(30), nullable=True)
    file_type = db.Column(db.String(100), nullable=True)
    file_name = db.Column(db.String(100), nullable=True)
    full_name = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(15), nullable=True)
    images = db.Column(JSONB, nullable=True)
    license_number = db.Column(db.String(15), nullable=True)
    expiration_date = db.Column(Date, nullable=True)
    unarmed = db.Column(db.String(3), nullable=True)
    armed = db.Column(db.String(3), nullable=True)
    notes = db.Column(db.String(255), nullable=True)
    Security_guard_license = db.Column(JSONB, nullable=True)
    driver_license = db.Column(JSONB, nullable=True)
    social_security_card = db.Column(JSONB, nullable=True)
    firewatch_certificate = db.Column(JSONB, nullable=True)
    english_language = db.Column(db.String(3), nullable=True)
    guard_badge = db.Column(JSONB, nullable=True)
    guard_id = db.Column(db.Integer, nullable=True)
   