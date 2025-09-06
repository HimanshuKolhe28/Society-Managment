import random
from django.core.mail import send_mail
from django.utils import timezone
from datetime import timedelta
from society_app.models import UserLogin

# ---------------- OTP Generator ----------------
def generate_otp():
    return str(random.randint(100000, 999999))

# ---------------- Send Gmail OTP ----------------
def send_gmail_otp(user, otp):
    print(f"📧 OTP for Gmail ({user.email}): {otp}")  # CMD for testing
    send_mail(
        "Your OTP Code",
        f"Hello {user.first_name or user.username.split('@')[0].capitalize()},\nYour OTP is: {otp}\nIt will expire in 10 minutes.",
        None,
        [user.email],
        fail_silently=False
    )

# ---------------- Send Mobile OTP ----------------
def send_mobile_otp(user, otp, phone_number):
    print(f"📱 OTP for Mobile ({phone_number}): {otp}")  # CMD for testing

# ---------------- Send OTP to both ----------------
def send_otp(user, phone_number=None):
    login_obj, created = UserLogin.objects.get_or_create(
        user=user,
        defaults={"login_method": "Both", "status": "Pending"}
    )

    otp_gmail = generate_otp()
    otp_mobile = generate_otp()

    # Store both OTPs in one field
    login_obj.otp = f"{otp_gmail}|{otp_mobile}"
    if phone_number:
        login_obj.phone_number = phone_number
    login_obj.status = "Pending"
    login_obj.last_sent = timezone.now()
    login_obj.save()

    send_gmail_otp(user, otp_gmail)
    send_mobile_otp(user, otp_mobile, login_obj.phone_number)

    return login_obj

# ---------------- Verify Both OTPs ----------------
def verify_both_otps(user, email_otp, mobile_otp):
    try:
        login_obj = UserLogin.objects.get(user=user)

        # 10 min expiry
        if timezone.now() > login_obj.last_sent + timedelta(minutes=10):
            return "OTP Expired"

        # Split OTPs
        try:
            otp_gmail, otp_mobile = login_obj.otp.split("|")
        except ValueError:
            return False

        if otp_gmail == email_otp and otp_mobile == mobile_otp:
            login_obj.status = "Verified"
            login_obj.save()
            return True
        else:
            return False

    except UserLogin.DoesNotExist:
        return False
