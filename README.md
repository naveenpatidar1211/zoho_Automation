# Zoho Automation for Fast Guard Service

A Flask-based web application that automates business processes for Fast Guard Service, integrating with Zoho CRM for lead management, estimate creation, invoicing, and email notifications.

## Features

- **Lead Management**: Convert web form submissions into Zoho CRM leads
- **Estimate Generation**: Automatically create and send estimates to clients
- **Invoice Management**: Generate and send invoices through Zoho CRM
- **Security Guard Database**: Manage security guard profiles and pricing
- **Email Notifications**: Automated email responses for applicants and admin notifications
- **Image Processing**: Compress and process uploaded images
- **JWT Authentication**: Secure API endpoints with JWT tokens
- **Background Scheduling**: Automated tasks using APScheduler

## Prerequisites

- Python 3.8+
- PostgreSQL database
- Zoho CRM account with API access
- Gmail account for email notifications (with app password)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd zoho_Automation
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
   - Copy `.env.example` to `.env`
   - Fill in all required environment variables (see Configuration section)

4. Set up the database:
```bash
flask db init
flask db migrate
flask db upgrade
```

## Configuration

Create a `.env` file in the root directory with the following variables:

```env
# User Configuration
USER_EMAIL=your_email@example.com
USER_NAME=Your Name
USER_ID=your_zoho_user_id
ORGANIZATION_ID=your_zoho_organization_id
SALESPERSON_ID=your_zoho_salesperson_id

# Application Settings
PORT=5000
SCHEDULER_INTERVAL_MINUTES=2

# Zoho CRM API Credentials
ZOHO_CLIENT_ID=your_zoho_client_id
ZOHO_CLIENT_SECRET=your_zoho_client_secret

# Email Configuration
EMAIL_SENDER=your_email@gmail.com
EMAIL_APP_PASSWORD=your_gmail_app_password
ADMIN_EMAIL=admin@example.com

# Database Configuration
DB_USER=your_db_username
DB_PASSWORD=your_db_password
DB_HOST=your_db_host
DB_PORT=5432
DB_NAME=your_database_name

# JWT Configuration
JWT_SECRET_KEY=your_secure_jwt_secret_key
```

### Getting Zoho API Credentials

1. Go to [Zoho Developer Console](https://api-console.zoho.com/)
2. Create a new application
3. Get your Client ID and Client Secret
4. Set up OAuth redirect URIs

### Setting up Gmail App Password

1. Enable 2-factor authentication on your Gmail account
2. Go to Google Account settings > Security > App passwords
3. Generate an app password for this application
4. Use the app password (not your regular password) in the EMAIL_APP_PASSWORD variable

## Usage

### Running the Application

```bash
python main.py
```

The application will start on the port specified in your `.env` file (default: 5000).

### API Endpoints

#### Authentication
- `POST /signup` - User registration
- `POST /login` - User login
- `POST /reset-password` - Password reset

#### Lead Management
- `POST /submit_lead` - Submit a new lead to Zoho CRM
- `POST /trigger_invoices` - Generate invoices for approved estimates

#### Security Guard Management
- `POST /submit` - Submit security guard application
- `GET /guard` - Get guard details
- `DELETE /delete_guard` - Delete guard record
- `GET /all-security-guards` - List all security guards
- `GET /guards_status` - Get guard approval status
- `POST /approve_status` - Approve/reject guard applications
- `PUT /update_notes` - Update guard notes

#### Pricing
- `GET /get-guard-price` - Get current guard pricing
- `PUT /update-guard-price` - Update guard pricing

## Project Structure

```
zoho_Automation/
├── main.py                 # Flask application and API routes
├── models.py              # Database models
├── tokens_generate.py     # Zoho API token management
├── store_lead.py          # Lead storage logic
├── convert_lead.py        # Lead conversion logic
├── create_estimate.py     # Estimate creation
├── send_estimate.py       # Estimate sending
├── send_invoices.py       # Invoice generation
├── email_helpers.py       # Email notification functions
├── helpers.py             # Utility functions
├── image_processing.py    # Image compression utilities
├── compress_image.py      # Image compression logic
├── calculate_total_cost.py # Cost calculation utilities
├── data.json              # Configuration data
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (not in repo)
└── README.md             # This file
```

## Security Notes

- Never commit the `.env` file to version control
- Use strong, unique passwords for all services
- Regularly rotate API keys and tokens
- Enable 2FA wherever possible
- The application uses JWT for API authentication

## Development

### Database Migrations

```bash
flask db migrate -m "Migration message"
flask db upgrade
```

### Testing Email Functionality

The application includes automated email sending for:
- Guard application confirmations
- Rejection notifications
- Admin notifications for new submissions

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is proprietary software for Fast Guard Service.