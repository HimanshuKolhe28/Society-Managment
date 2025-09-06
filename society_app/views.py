from django.http import JsonResponse
import json
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
from django.db import models
from society_app.models import UserLogin
from society_app.utilities.helpers import send_otp, verify_both_otps
from society_app.utilities.jwt_utils import generate_token, decode_token
from society_app.models import Society, Flat, Member

# ---------------- Send OTP First Time ----------------
@csrf_exempt
def send_otp_first_time(request):
    if request.method == "POST":
        data = json.loads(request.body.decode("utf-8"))
        email = data.get("email")
        phone = data.get("phone")

        if not email or not phone:
            return JsonResponse({"error": "Email and Phone are required"}, status=400)

        user = User.objects.filter(username=email).first()
        if user:
            login_obj = UserLogin.objects.filter(user=user).first()
            if login_obj and login_obj.status == "Verified":
                return JsonResponse({"error": "User already registered and verified"}, status=400)
        else:
            user = User.objects.create(
                username=email,
                email=email,
                first_name=email.split("@")[0].capitalize()
            )

        login_obj, _ = UserLogin.objects.get_or_create(user=user)
        login_obj.phone_number = phone
        login_obj.status = "Pending"
        login_obj.save()

        send_otp(user, phone_number=phone)

        return JsonResponse({"status": "success", "message": "OTP sent to Gmail and Mobile CMD"})

    return JsonResponse({"error": "Invalid request method"}, status=405)


# ---------------- Verify Both OTPs ----------------
@csrf_exempt
def verify_otp_view(request):
    if request.method == "POST":
        data = json.loads(request.body.decode("utf-8"))
        email = data.get("email")
        email_otp = data.get("email_otp")
        mobile_otp = data.get("mobile_otp")

        if not email or not email_otp or not mobile_otp:
            return JsonResponse({"error": "Email, Email OTP, and Mobile OTP are required"}, status=400)

        user = User.objects.filter(username=email).first()
        if not user:
            return JsonResponse({"error": "User not found"}, status=404)

        result = verify_both_otps(user, email_otp, mobile_otp)

        if result is True:
            login_obj = UserLogin.objects.get(user=user)
            login_obj.status = "Verified"
            login_obj.save()

            token = generate_token({"user_id": user.id, "email": user.email})
            return JsonResponse({
                "status": "success",
                "message": "Both OTPs Verified",
                "token": token
            })
        elif result == "OTP Expired":
            return JsonResponse({"status": "error", "message": "OTP Expired"})
        else:
            return JsonResponse({"status": "error", "message": "Invalid OTPs"})

    return JsonResponse({"error": "Invalid request method"}, status=405)


# ---------------- Login with Email or Mobile ----------------
@csrf_exempt
def login_with_email_or_mobile(request):
    if request.method == "POST":
        data = json.loads(request.body.decode("utf-8"))
        identifier = data.get("identifier")  # email or phone

        if not identifier:
            return JsonResponse({"error": "Email or Phone is required"}, status=400)

        login_obj = UserLogin.objects.filter(
            status="Verified"
        ).filter(
            models.Q(user__email=identifier) | models.Q(phone_number=identifier)
        ).first()

        if login_obj:
            user = login_obj.user
            token = generate_token({"user_id": user.id, "email": user.email})
            return JsonResponse({
                "status": "success",
                "message": "Access granted",
                "token": token
            })
        else:
            return JsonResponse({"error": "Email or Phone not verified or user does not exist"}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)


# ---------------- Decode JWT Token ----------------
@csrf_exempt
def decode_jwt_token(request):
    if request.method == "POST":
        data = json.loads(request.body.decode("utf-8"))
        token = data.get("token")

        if not token:
            return JsonResponse({"error": "Token is required"}, status=400)

        decoded_data = decode_token(token)
        if decoded_data:
            return JsonResponse({
                "status": "success",
                "message": "Token decoded successfully",
                "data": decoded_data
            })
        else:
            return JsonResponse({"status": "error", "message": "Invalid or expired token"}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)


def refresh_token_view(request):
    if request.method == "POST":
        data = json.loads(request.body)
        old_token = data.get("token")

        if not old_token:
            return JsonResponse({"error": "Token is required"}, status=400)

        # Decode old token
        payload = decode_token(old_token)
        if payload:
            # Generate new token with same payload
            new_token = generate_token({
                "user_id": payload["user_id"],
                "email": payload["email"]
            })
            return JsonResponse({
                "status": "success",
                "token": new_token
            })
        else:
            return JsonResponse({"error": "Invalid or expired token"}, status=401)

    return JsonResponse({"error": "Invalid request method"}, status=405)



def create_society(request):
    if request.method == "POST":
        data = json.loads(request.body.decode("utf-8"))
        name = data.get("name")
        address = data.get("address")
        city = data.get("city")
        state = data.get("state")
        pincode = data.get("pincode")

        if not all([name, address, city, state, pincode]):
            return JsonResponse({"error": "All fields are required"}, status=400)

        if Society.objects.filter(name=name, city=city).exists():
            return JsonResponse({"error": "Society with this name already exists in the city"}, status=400)

        society = Society.objects.create(
            name=name,
            address=address,
            city=city,
            state=state,
            pincode=pincode
        )

        return JsonResponse({
            "status": "success",
            "message": f"Society '{society.name}' created successfully",
            "society_id": society.id
        })

    return JsonResponse({"error": "Invalid request method"}, status=405)


def get_all_societies(request):
    if request.method == "GET":
        societies = Society.objects.all()
        society_list = [
            {
                "society_id": society.id,
                "name": society.name,
                "address": society.address,
                "city": society.city,
                "state": society.state,
                "pincode": society.pincode
            }
            for society in societies
        ]
        return JsonResponse({"status": "success", "societies": society_list})
    
    return JsonResponse({"error": "Invalid request method"}, status=405)



@csrf_exempt
def create_flat(request, society_id):
    if request.method == "POST":
        data = json.loads(request.body.decode("utf-8"))
        block = data.get("block")  # optional
        flat_number = data.get("flat_number")
        owner_name_input = data.get("owner_name")  # optional

        if not flat_number:
            return JsonResponse({"error": "Flat number is required"}, status=400)

        society = Society.objects.filter(id=society_id).first()
        if not society:
            return JsonResponse({"error": "Society not found"}, status=404)

        # Check if flat already exists in this society + block
        existing_flat = Flat.objects.filter(society=society, block=block, flat_number=flat_number).first()
        if existing_flat:
            existing_owner = existing_flat.owner.get_full_name() if existing_flat.owner else "No Owner"
            return JsonResponse({
                "error": "This flat already exists in the society",
                "flat_number": existing_flat.flat_number,
                "block": existing_flat.block,
                "owned_by": existing_owner
            }, status=400)

        owner = None
        owner_full_name = "No Owner"

        if owner_name_input:
            # Split owner name into first and last (if possible)
            name_parts = owner_name_input.strip().split(" ", 1)
            first_name = name_parts[0]
            last_name = name_parts[1] if len(name_parts) > 1 else ""

            # Create new user automatically
            username = owner_name_input.replace(" ", "_").lower()
            owner, created = User.objects.get_or_create(
                username=username,
                defaults={"first_name": first_name, "last_name": last_name, "email": ""}
            )
            owner_full_name = owner.get_full_name() or owner.username

        flat = Flat.objects.create(
            society=society,
            block=block,
            flat_number=flat_number,
            owner=owner
        )

        return JsonResponse({
            "status": "success",
            "message": f"Flat '{flat}' created successfully",
            "flat_id": flat.id,
            "owner_name": owner_full_name
        })

    return JsonResponse({"error": "Invalid request method"}, status=405)

@csrf_exempt
def get_flats_by_society(request, society_id):
    """
    Return all flats for a specific society.
    """
    if request.method == "GET":
        society = Society.objects.filter(id=society_id).first()
        if not society:
            return JsonResponse({"error": "Society not found"}, status=404)

        flats = Flat.objects.filter(society=society)
        flat_list = []
        for flat in flats:
            flat_list.append({
                "flat_id": flat.id,
                "block": flat.block,
                "flat_number": flat.flat_number,
                "owner_name": flat.owner.get_full_name() if flat.owner else "No Owner"
            })

        return JsonResponse({
            "status": "success",
            "society": society.name,
            "flats": flat_list
        })

    return JsonResponse({"error": "Invalid request method"}, status=405)


def create_resident(request):
    if request.method == "POST":
        data = json.loads(request.body.decode("utf-8"))
        email = data.get("email")
        full_name = data.get("full_name")
        phone_number = data.get("phone_number")
        society_id = data.get("society_id")
        block = data.get("block")
        flat_number = data.get("flat_number")

        if not all([email, full_name, phone_number, society_id, block, flat_number]):
            return JsonResponse({"error": "All fields (email, full_name, phone_number, society_id, block, flat_number) are required"}, status=400)

        # Check society exists
        society = Society.objects.filter(id=society_id).first()
        if not society:
            return JsonResponse({"error": "Society not found"}, status=404)

        # Check flat exists
        flat = Flat.objects.filter(society=society, block=block, flat_number=flat_number).first()
        if not flat:
            return JsonResponse({"error": f"Flat '{block}-{flat_number}' does not exist in this society"}, status=404)

        # Check flat ownership
        if flat.owner and flat.owner.email != email:
            return JsonResponse({"error": f"Flat '{flat}' is already owned by {flat.owner.get_full_name()}"}, status=400)

        # Create user if not exists
        username = email.split("@")[0].lower()
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "email": email,
                "first_name": full_name.split(" ")[0],
                "last_name": " ".join(full_name.split(" ")[1:]) if len(full_name.split(" ")) > 1 else ""
            }
        )

        # Assign flat owner
        flat.owner = user
        flat.save()

        # Determine roles
        roles = ["Resident"]
        if Member.objects.filter(society=society, role="Admin").count() == 0:
            roles.append("Admin")  # first member becomes Admin

        primary_role = "Admin" if "Admin" in roles else "Resident"

        # Create Member if not exists
        member, created_member = Member.objects.get_or_create(
            user=user,
            society=society,
            defaults={
                "phone_number": phone_number,
                "email": email,
                "flat": flat,
                "role": primary_role,
                "family_members": []
            }
        )

        # Update role if first admin
        if "Admin" in roles and member.role != "Admin":
            member.role = "Admin"
            member.save()

        return JsonResponse({
            "status": "success",
            "message": f"{full_name} created successfully as {', '.join(roles)}",
            "member_id": member.id,
            "society": society.name,
            "flat": str(flat),
            "roles": roles
        })

    return JsonResponse({"error": "Invalid request method"}, status=405)


