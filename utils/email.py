"""
Email sending utilities using Flask-Mail.
"""
from flask import render_template, current_app
from flask_mail import Message
from extensions import mail

def send_email(to, subject, template, **kwargs):
    """
    Send an email using a template.
    """
    msg = Message(subject, recipients=[to])
    msg.html = render_template(template, **kwargs)
    try:
        mail.send(msg)
    except Exception as e:
        current_app.logger.error(f"Email sending failed: {e}")
        # In production, we might want to queue emails, but for MVP we'll just log