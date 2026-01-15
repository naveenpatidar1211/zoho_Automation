import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


def guard_email(email):
    """Send application confirmation email to guard applicant."""
    sender_email = os.environ.get("EMAIL_SENDER")
    receiver_email = email
    app_password = os.environ.get("EMAIL_APP_PASSWORD")

    # Validate required environment variables
    if not sender_email or not app_password:
        raise ValueError("EMAIL_SENDER and EMAIL_APP_PASSWORD environment variables must be set")

    subject = "Thank You for Applying – Fast Guard Service"

    html = """
<html>
  <body style="margin:0; padding:0; font-family: Arial, Helvetica, sans-serif; background-color:#f9f9fb; color:#333333;">
    <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" style="max-width:600px; margin:auto;">
      <tr>
        <td align="center" bgcolor="#D7A631" style="padding:20px 0;">
          <h1 style="color:#000000; margin:0; font-size:22px; font-weight:normal;">Fastguard Notification</h1>
        </td>
      </tr>
      <tr>
        <td style="background:#ffffff; border-radius:0 0 8px 8px; padding:30px;">
          <p style="font-size:16px; line-height:1.5; margin-bottom:20px;">Dear Applicant,</p>

          <p style="font-size:16px; line-height:1.5; margin-bottom:20px;">
            Thank you for your interest in joining Fast Guard Service. We sincerely appreciate the time and effort you took to submit your application.
          </p>

          <p style="font-size:16px; line-height:1.5; margin-bottom:20px;">
            Please note that applications are reviewed in the order they are received. We kindly ask for your patience during this process, as there is no need to call in for status updates. If your application is selected to proceed to the next stage, a recruiter will reach out to you directly with further instructions.
          </p>

          <p style="font-size:16px; line-height:1.5; margin-bottom:30px;">
            Once again, thank you for considering Fast Guard Service as your potential employer. We value your interest and look forward to the possibility of working with you.
          </p>

          <p style="font-size:16px; line-height:1.5; margin-bottom:5px;">Best regards,</p>
          <p style="font-size:16px; line-height:1.5; font-weight:600; margin:0;">Recruitment Team</p>
          <p style="font-size:16px; line-height:1.5; margin-top:2px;">Fast Guard Service</p>
        </td>
      </tr>
    </table>
  </body>
</html>
"""

    try:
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

        print("Application confirmation email sent successfully.")
        return "success"

    except smtplib.SMTPException as e:
        print(f"Failed to send email: {str(e)}")
        raise Exception(f"Email sending failed: {str(e)}")
    except Exception as e:
        print(f"Unexpected error sending email: {str(e)}")
        raise Exception(f"Unexpected error: {str(e)}")






def reject_email(email):
    """Send application rejection email to guard applicant."""
    sender_email = os.environ.get("EMAIL_SENDER")
    receiver_email = email
    app_password = os.environ.get("EMAIL_APP_PASSWORD")

    # Validate required environment variables
    if not sender_email or not app_password:
        raise ValueError("EMAIL_SENDER and EMAIL_APP_PASSWORD environment variables must be set")

    subject = "Application Status – Fast Guard Service"

    html = """
<html>
  <body style="margin:0; padding:0; font-family: Arial, Helvetica, sans-serif; background-color:#f9f9fb; color:#333333;">
    <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" style="max-width:600px; margin:auto;">
      <tr>
        <td align="center" bgcolor="#D7A631" style="padding:20px 0;">
          <h1 style="color:#000000; margin:0; font-size:22px; font-weight:normal;">Fastguard Notification</h1>
        </td>
      </tr>
      <tr>
        <td style="background:#ffffff; border-radius:0 0 8px 8px; padding:30px;">
          <p style="font-size:16px; line-height:1.5; margin-bottom:20px;">Dear Applicant,</p>

          <p style="font-size:16px; line-height:1.5; margin-bottom:20px;">
            Thank you for taking the time to apply with Fast Guard Service and for your interest in joining our team.
          </p>

          <p style="font-size:16px; line-height:1.5; margin-bottom:20px;">
            After careful review of your application, we regret to inform you that you have not been selected to move forward to the next stage of the employment process at this time.
          </p>

          <p style="font-size:16px; line-height:1.5; margin-bottom:20px;">
            We sincerely appreciate the effort you put into your application and invite you to reapply after six (6) months should you wish to be considered for future opportunities with our company.
          </p>

          <p style="font-size:16px; line-height:1.5; margin-bottom:30px;">
            Once again, thank you for considering Fast Guard Service as a potential employer. We wish you much success in your job search and future career endeavors.
          </p>

          <p style="font-size:16px; line-height:1.5; margin-bottom:5px;">Best regards,</p>
          <p style="font-size:16px; line-height:1.5; font-weight:600; margin:0;">Recruitment Team</p>
          <p style="font-size:16px; line-height:1.5; margin-top:2px;">Fast Guard Service</p>
        </td>
      </tr>
    </table>
  </body>
</html>
"""

    try:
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

        print("Application rejection email sent successfully.")
        return "success"

    except smtplib.SMTPException as e:
        print(f"Failed to send rejection email: {str(e)}")
        raise Exception(f"Email sending failed: {str(e)}")
    except Exception as e:
        print(f"Unexpected error sending rejection email: {str(e)}")
        raise Exception(f"Unexpected error: {str(e)}")