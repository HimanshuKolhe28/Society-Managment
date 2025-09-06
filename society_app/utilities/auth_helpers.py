from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.models import User
from .constants import LOGIN_METHOD_CHOICES, LOGIN_STATUS
from .helpers import generate_otp, send_mobile_otp, send_gmail_otp


def verify_otp(user_login, entered_otp):
    """
    Verifies the OTP entered by the user.
    Returns True if valid, False otherwise.
    """
    now = timezone.now()
    if not user_login.last_sent:
        return False

    # Check if OTP expired (10 minutes)
    if now - user_login.last_sent > timedelta(minutes=10):
        user_login.status = "Pending"
        user_login.save()
        return False

    if user_login.otp == entered_otp:
        user_login.status = "Verified"
        user_login.save()
        return True

    return False


def get_or_create_user_login(user, login_method):
    """
    Get UserLogin object if exists, else create a new one.
    """
    user_login, created = user.login_profile.get_or_create(
        defaults={"login_method": login_method}
    )
    return user_login, created


def initiate_login(user, login_method):
    """
    Starts login process: generates and sends OTP.
    """
    user_login, created = get_or_create_user_login(user, login_method)

    if user_login.status == "Verified":
        return {"status": "already_verified", "message": "You are already signed in."}

    otp = generate_otp()
    user_login.otp = otp
    user_login.login_method = login_method
    user_login.last_sent = timezone.now()
    user_login.status = "Pending"
    user_login.save()

    if login_method == "Mobile":
        send_mobile_otp(user, otp)
    else:
        send_gmail_otp(user, otp)

    return {"status": "otp_sent", "message": f"OTP sent via {login_method}"}

def reset_password(user, new_password):
    """
    Reset user's password.
    """
    user.set_password(new_password)
    user.save()
    return {"status": "success", "message": "Password reset successfully."}
