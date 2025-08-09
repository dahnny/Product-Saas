from celery import Celery
from app.core.celery_worker import celery_app
from app.core.config import settings
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging

logger = logging.getLogger(__name__)


@celery_app.task(
    bind=True,
    autoretry_for=(Exception,),
    retry_kwargs={'max_retries': 3, 'countdown': 60}
)
def send_email_task(self, to_email: str, subject: str, body: str, html_body: str = None):
    """
    Send email task using Celery
    """
    try:
        # Email configuration
        smtp_server = settings.EMAIL_HOST
        smtp_port = settings.EMAIL_PORT
        sender_email = settings.EMAIL_USERNAME
        sender_password = settings.EMAIL_PASSWORD
        
        # Create message
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = sender_email
        message["To"] = to_email
        
        # Create the plain-text and HTML version of your message
        text_part = MIMEText(body, "plain")
        message.attach(text_part)
        
        if html_body:
            html_part = MIMEText(html_body, "html")
            message.attach(html_part)
        
        # Create secure connection and send email
        context = ssl.create_default_context()
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls(context=context)
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, to_email, message.as_string())
        
        logger.info(f"Email sent successfully to {to_email}")
        return {"status": "success", "message": f"Email sent to {to_email}"}
        
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {str(e)}")
        raise self.retry(exc=e)


@celery_app.task
def send_password_reset_email(to_email: str, reset_token: str, user_name: str = None):
    """
    Send password reset email
    """
    subject = "Password Reset Request - SaaS API"
    
    # You can customize this URL based on your frontend
    reset_url = f"https://{settings.FRONTEND_URL}/users/reset-password?token={reset_token}"

    # Plain text version
    text_body = f"""
    Hi {user_name or 'there'},

    You requested a password reset for your SaaS API account.

    Please click on the following link to reset your password:
    {reset_url}

    If you didn't request this password reset, please ignore this email.

    This link will expire in 30 minutes.

    Best regards,
    SaaS API Team
    """
    
    # HTML version
    html_body = f"""
    <html>
    <body>
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h2 style="color: #333;">Password Reset Request</h2>
            <p>Hi {user_name or 'there'},</p>
            <p>You requested a password reset for your SaaS API account.</p>
            <p>Please click on the button below to reset your password:</p>
            <div style="text-align: center; margin: 30px 0;">
                <a href="{reset_url}" 
                   style="background-color: #007bff; color: white; padding: 12px 24px; 
                          text-decoration: none; border-radius: 4px; display: inline-block;">
                    Reset Password
                </a>
            </div>
            <p>If the button doesn't work, you can copy and paste this link into your browser:</p>
            <p><a href="{reset_url}">{reset_url}</a></p>
            <p>If you didn't request this password reset, please ignore this email.</p>
            <p><strong>This link will expire in 30 minutes.</strong></p>
            <hr style="margin: 30px 0; border: none; border-top: 1px solid #eee;">
            <p style="color: #666; font-size: 12px;">
                Best regards,<br>
                SaaS API Team
            </p>
        </div>
    </body>
    </html>
    """
    
    return send_email_task.delay(to_email, subject, text_body, html_body)


@celery_app.task
def send_welcome_email(to_email: str, user_name: str):
    """
    Send welcome email to new users
    """
    subject = "Welcome to SaaS API!"
    
    text_body = f"""
    Hi {user_name},

    Welcome to SaaS API! Your account has been successfully created.

    You can now start using our API services.

    If you have any questions, feel free to contact our support team.

    Best regards,
    SaaS API Team
    """
    
    html_body = f"""
    <html>
    <body>
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h2 style="color: #333;">Welcome to SaaS API!</h2>
            <p>Hi {user_name},</p>
            <p>Welcome to SaaS API! Your account has been successfully created.</p>
            <p>You can now start using our API services.</p>
            <div style="background-color: #f8f9fa; padding: 20px; border-radius: 4px; margin: 20px 0;">
                <h3 style="color: #333; margin-top: 0;">Getting Started</h3>
                <ul>
                    <li>Explore our API documentation</li>
                    <li>Set up your first integration</li>
                    <li>Contact support if you need help</li>
                </ul>
            </div>
            <p>If you have any questions, feel free to contact our support team.</p>
            <hr style="margin: 30px 0; border: none; border-top: 1px solid #eee;">
            <p style="color: #666; font-size: 12px;">
                Best regards,<br>
                SaaS API Team
            </p>
        </div>
    </body>
    </html>
    """
    
    return send_email_task.delay(to_email, subject, text_body, html_body)


@celery_app.task
def send_password_change_confirmation(to_email: str, user_name: str):
    """
    Send password change confirmation email
    """
    subject = "Password Changed Successfully - SaaS API"
    
    text_body = f"""
    Hi {user_name},

    Your password has been successfully changed for your SaaS API account.

    If you didn't make this change, please contact our support team immediately.

    Best regards,
    SaaS API Team
    """
    
    html_body = f"""
    <html>
    <body>
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h2 style="color: #333;">Password Changed Successfully</h2>
            <p>Hi {user_name},</p>
            <p>Your password has been successfully changed for your SaaS API account.</p>
            <div style="background-color: #d4edda; color: #155724; padding: 15px; border-radius: 4px; margin: 20px 0; border: 1px solid #c3e6cb;">
                <strong>✓ Your password has been updated</strong>
            </div>
            <p>If you didn't make this change, please contact our support team immediately.</p>
            <hr style="margin: 30px 0; border: none; border-top: 1px solid #eee;">
            <p style="color: #666; font-size: 12px;">
                Best regards,<br>
                SaaS API Team
            </p>
        </div>
    </body>
    </html>
    """
    
    return send_email_task.delay(to_email, subject, text_body, html_body)

@celery_app.task
def send_order_confirmation_email(to_email: str, order_details: dict, user_name: str):
    """
    Send order confirmation email to users
    """
    subject = "Order Confirmation - SaaS API"
    text_body = f"""
    Hi {user_name},

    Thank you for your order! Here are your order details:

    Item name: {order_details['name']}
    Quantity: {order_details['quantity']}
    Total Price: ${order_details['total_price']}

    If you have any questions, feel free to contact our support team.

    Best regards,
    SaaS API Team
    """

    html_body = f"""
    <html>
    <body>
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h2 style="color: #333;">Order Confirmation</h2>
            <p>Hi {user_name},</p>
            <p>Thank you for your order! Here are your order details:</p>
            <pre style="background-color: #f8f9fa; padding: 10px; border-radius: 4px;">
            <strong>Item Name:</strong> {order_details['name']}<br>
            <strong>Quantity:</strong> {order_details['quantity']}<br>
            <strong>Total Price:</strong> ${order_details['total_price']}
            </pre>
            <p>If you have any questions, feel free to contact our support team.</p>
            <hr style="margin: 30px 0; border: none; border-top: 1px solid #eee;">
            <p style="color: #666; font-size: 12px;">
                Best regards,<br>
                SaaS API Team
            </p>
        </div>
    </body>
    </html>
    """

    return send_email_task.delay(to_email, subject, text_body, html_body)