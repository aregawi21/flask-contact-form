from flask import Flask, render_template, request, flash, redirect, url_for
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SESSION_SECRET', 'dev-secret-key-change-in-production')

def send_email(name, email, subject, message):
    smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    smtp_port = int(os.getenv('SMTP_PORT', '587'))
    sender_email = os.getenv('SENDER_EMAIL')
    sender_password = os.getenv('SENDER_PASSWORD')
    receiver_email = os.getenv('RECEIVER_EMAIL')
    
    if not all([sender_email, sender_password, receiver_email]):
        raise ValueError("Email configuration is incomplete. Please set SENDER_EMAIL, SENDER_PASSWORD, and RECEIVER_EMAIL in .env file")
    
    assert sender_email is not None
    assert sender_password is not None
    assert receiver_email is not None
    
    msg = MIMEMultipart('alternative')
    msg['Subject'] = f'Contact Form: {subject}'
    msg['From'] = sender_email
    msg['To'] = receiver_email
    msg['Reply-To'] = email
    
    html_body = f"""
    <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 5px;">
                <h2 style="color: #0d6efd; border-bottom: 2px solid #0d6efd; padding-bottom: 10px;">
                    New Contact Form Submission
                </h2>
                <div style="margin: 20px 0;">
                    <p><strong>Name:</strong> {name}</p>
                    <p><strong>Email:</strong> {email}</p>
                    <p><strong>Subject:</strong> {subject}</p>
                </div>
                <div style="background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <h3 style="margin-top: 0;">Message:</h3>
                    <p style="white-space: pre-wrap;">{message}</p>
                </div>
                <hr style="border: 1px solid #ddd; margin: 20px 0;">
                <p style="font-size: 12px; color: #666;">
                    This message was sent from your contact form.
                </p>
            </div>
        </body>
    </html>
    """
    
    text_body = f"""
    New Contact Form Submission
    
    Name: {name}
    Email: {email}
    Subject: {subject}
    
    Message:
    {message}
    
    ---
    This message was sent from your contact form.
    """
    
    part1 = MIMEText(text_body, 'plain')
    part2 = MIMEText(html_body, 'html')
    
    msg.attach(part1)
    msg.attach(part2)
    
    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, receiver_email, msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        raise

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/contact', methods=['POST'])
def contact():
    try:
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        subject = request.form.get('subject', '').strip()
        message = request.form.get('message', '').strip()
        
        if not all([name, email, subject, message]):
            flash('All fields are required!', 'danger')
            return redirect(url_for('index'))
        
        send_email(name, email, subject, message)
        flash('Thank you for your message! We will get back to you soon.', 'success')
        
    except ValueError as ve:
        flash(str(ve), 'warning')
    except Exception as e:
        flash('Sorry, there was an error sending your message. Please try again later.', 'danger')
        print(f"Contact form error: {e}")
    
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
