import logging
import asyncio

from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from fastapi import BackgroundTasks
from pydantic import EmailStr

from app.core.config import settings

logger = logging.getLogger(__name__)

class EmailService:
    def __init__(self):
        self.conf = ConnectionConfig(
            MAIL_USERNAME=settings.EMAIL_USERNAME,
            MAIL_PASSWORD=settings.EMAIL_PASSWORD,
            MAIL_FROM=settings.EMAIL_FROM,
            MAIL_PORT=settings.EMAIL_PORT,
            MAIL_SERVER=settings.EMAIL_HOST,
            MAIL_STARTTLS=settings.MAIL_STARTTLS,
            MAIL_SSL_TLS=settings.MAIL_SSL_TLS,
            USE_CREDENTIALS=settings.USE_CREDENTIALS,
            VALIDATE_CERTS=settings.VALIDATE_CERTS
        )
        self.mail_client = FastMail(self.conf)

    def send_email(self, to_email: EmailStr, subject: str, body: str):
        message = MessageSchema(
            subject=subject,
            recipients=[to_email],
            body=body,
            subtype="html",
        )

        asyncio.run(self.mail_client.send_message(message))

    def send_email_background(self, background_tasks: BackgroundTasks, to_email: str, subject: str, body: str):
        background_tasks.add_task(self.send_email, to_email, subject, body)
