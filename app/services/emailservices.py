import os
import random
import smtplib
from dotenv import load_dotenv

from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from app.services.otpservices import store_otp, verify_otp

load_dotenv()


class EmailService:

    
    @staticmethod
    def generate_otp():
        return str(random.randint(100000, 999999))

    
    @staticmethod
    def send_email(to_email, subject, body):

        try:
            sender_email = os.getenv("EMAIL_USER")
            sender_password = os.getenv("EMAIL_PASSWORD")

            message = MIMEMultipart()
            message["From"] = sender_email
            message["To"] = to_email
            message["Subject"] = subject

            message.attach(MIMEText(body, "plain"))

            server = smtplib.SMTP("smtp.gmail.com", 587)
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, to_email, message.as_string())
            server.quit()

            return {
                "status": "success",
                "message": f"Email sent to {to_email}"
            }

        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to send email: {str(e)}"
            }

  
    @staticmethod
    def send_otp_email(to_email):

        try:
            otp = EmailService.generate_otp()

            
            store_otp(to_email, otp)

            subject = "Your OTP Code"
            body = (
                f"Hello,\n\n"
                f"Your OTP is: {otp}\n\n"
                f"This OTP is valid for verification.\n"
                f"Please do not share it with anyone.\n\n"
                f"Thank you"
            )

            result = EmailService.send_email(to_email, subject, body)

            
            if result["status"] == "success":
                result["otp"] = otp

            return result

        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to send OTP email: {str(e)}"
            }

    
    @staticmethod
    def verify_user_otp(email, otp):
        return verify_otp(email, otp)
