from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import re

# YOUR CONFIG
AUTH_EMAIL = "aajetechnology@gmail.com"
AUTH_PASSWORD = "acqk ukji syfp lnzu"  
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ContactForm(BaseModel):
    name: str
    email: str
    subject: str
    message: str

def is_valid_email(email: str) -> bool:
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

@app.post("/contact")
async def handle_contact(form: ContactForm):
    print(f"RECEIVED: {form}")  # DEBUG: See what you sent
    
    # VALIDATION - with CLEAR ERRORS
    if not form.name or len(form.name.strip()) == 0:
        raise HTTPException(status_code=400, detail="Name is required")
    if not form.email or not is_valid_email(form.email):
        raise HTTPException(status_code=400, detail=f"Invalid email: {form.email}")
    if not form.subject or len(form.subject.strip()) == 0:
        raise HTTPException(status_code=400, detail="Subject is required")
    if not form.message or len(form.message) < 5:
        raise HTTPException(status_code=400, detail=f"Message too short (min 5 chars): '{form.message}'")
    
    try:
        msg = MIMEMultipart()
        msg['From'] = f"{form.name} <{form.email}>"
        msg['To'] = "aajetechnology@gmail.com"
        msg['Subject'] = f"Contact: {form.subject}"

        body = f"""
        🔔 NEW CONTACT FORM 🔔

        Name: {form.name}
        Email: {form.email}
        Subject: {form.subject}
        Message: {form.message}
        """
        msg.attach(MIMEText(body, 'plain'))

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(AUTH_EMAIL, AUTH_PASSWORD)
            server.sendmail(AUTH_EMAIL, "aajetechnology@gmail.com", msg.as_string())

        return {"message": "UCCESS! Email sent to aajetechnology@gmail.com"}
    
    except Exception as e:
        print(f"EMAIL ERROR: {e}")  # DEBUG
        raise HTTPException(status_code=500, detail=f"Email failed: {str(e)}")

@app.get("/")
async def root():
    return {"message": "API READY! Use /docs"}