# models.py
from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from django.db.models import JSONField

# Import constants
from society_app.utilities.constants import (
    ROLE_CHOICES, SHIFT_CHOICES, RELATION_CHOICES,
    VEHICLE_TYPE_CHOICES, AMENITY_STATUS, AMENITY_TYPE_CHOICES,
    HELPDESK_STATUS, HELPDESK_PRIORITY,
    NOTICE_STATUS, NOTICE_FOR_CHOICES,
    NOTIFICATION_TYPE_CHOICES,
    LOGIN_METHOD_CHOICES, LOGIN_STATUS
)

# ---------- Base ----------
class Base(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)  # creator / related user

    class Meta:
        abstract = True

# ---------- UserLogin ----------
class UserLogin(Base):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="login_profile")
    email = models.EmailField(blank=True, null=True)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    login_method = models.CharField(max_length=10, choices=LOGIN_METHOD_CHOICES)
    otp = models.CharField(max_length=10)
    status = models.CharField(max_length=10, choices=LOGIN_STATUS, default="Pending")
    last_sent = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user.username} - {self.login_method} ({self.status})"


# ---------- Society ----------
class Society(Base):
    name = models.CharField(max_length=100)
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)

    def __str__(self):
        return self.name


# ---------- Flat ----------
class Flat(Base):
    society = models.ForeignKey(Society, on_delete=models.CASCADE, related_name="flats")
    block = models.CharField(max_length=10, blank=True, null=True)
    flat_number = models.CharField(max_length=10)
    owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="owned_flats")

    def __str__(self):
        if self.block:
            return f"{self.block}-{self.flat_number} ({self.owner.username if self.owner else 'No Owner'})"
        return f"{self.flat_number} ({self.owner.username if self.owner else 'No Owner'})"


# ---------- Member ----------
class Member(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="member_profile")
    phone_number = models.CharField(max_length=15)
    email = models.EmailField(blank=True, null=True, unique=True)
    society = models.ForeignKey(Society, on_delete=models.CASCADE, related_name="members")
    flat = models.ForeignKey(Flat, on_delete=models.SET_NULL, null=True, blank=True, related_name="members")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, blank=True)  # can be blank
    shift = models.CharField(max_length=10, choices=SHIFT_CHOICES, blank=True, null=True)
    family_members = JSONField(default=list, blank=True)

    def __str__(self):
        # Owner of a flat is always treated as Resident
        display_role = "Resident" if self.flat and self.flat.owner_id == self.user_id else self.role
        return f"{self.user.get_full_name()} ({display_role})"

    def add_family_member(self, full_name, phone_number, relation):
        # Only flat owner (Resident) can add family members
        if not (self.flat and self.flat.owner_id == self.user_id):
            raise PermissionError("Only flat owners (Residents) can add family members.")
        if relation not in dict(RELATION_CHOICES):
            raise ValueError(f"Invalid relation. Must be one of {[r[0] for r in RELATION_CHOICES]}")
        member_data = {
            "full_name": full_name,
            "phone_number": phone_number,
            "relation": relation,
            "created_at": timezone.now().isoformat()
        }
        self.family_members.append(member_data)
        self.save()
        return member_data

    def get_accessible_family_members(self):
        # Admin can see all members
        if self.role == "Admin":
            return self.society.members.all()
        # Flat owner sees own family members
        elif self.flat and self.flat.owner_id == self.user_id:
            return self.family_members
        else:
            # Non-owners get minimal info
            return [{"parent": self.user.get_full_name(), "role": "Resident"}]



# ---------- Vehicle Parking ----------
class VehicleParking(Base):
    resident = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="vehicles")
    vehicle_type = models.CharField(max_length=20, choices=VEHICLE_TYPE_CHOICES)
    parking_slot = models.CharField(max_length=20, unique=True)

    def save(self, *args, **kwargs):
        if VehicleParking.objects.filter(parking_slot=self.parking_slot).exclude(id=self.id).exists():
            raise ValueError(f"Parking slot {self.parking_slot} is already taken!")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.vehicle_type} - {self.parking_slot} ({self.resident.full_name})"


# ---------- Notification ----------
class Notification(Base):
    resident = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="notifications")
    type = models.CharField(max_length=20, choices=NOTIFICATION_TYPE_CHOICES)
    message = models.TextField()

    def __str__(self):
        return f"{self.type} - {self.message[:50]}"


# ---------- Amenity ----------
class Amenity(Base):
    society = models.ForeignKey(Society, on_delete=models.CASCADE, related_name="amenities")
    name = models.CharField(max_length=100, choices=AMENITY_TYPE_CHOICES)
    description = models.TextField(blank=True, null=True)
    booked_by = models.ForeignKey(Member, on_delete=models.SET_NULL, null=True, blank=True, related_name="booked_amenities")
    booking_date = models.DateTimeField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=AMENITY_STATUS, default="Available")

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Create notifications for admins/committee or resident
        if self.status == "Request Pending" and self.booked_by:
            for mem in self.society.members.filter(role__in=["Admin","Committee"]):
                Notification.objects.create(
                    resident=mem,
                    type="Amenity",
                    message=f"Resident {self.booked_by.full_name} requested {self.name}."
                )
        elif self.status == "Booked" and self.booked_by:
            Notification.objects.create(
                resident=self.booked_by,
                type="Amenity",
                message=f"Your booking for {self.name} is approved on {self.booking_date.strftime('%Y-%m-%d %H:%M')}."
            )


# ---------- HelpDesk ----------
class HelpDesk(Base):
    society = models.ForeignKey(Society, on_delete=models.CASCADE, related_name="helpdesk_tickets")
    raised_by = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="raised_tickets")
    title = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=HELPDESK_STATUS, default="Open")
    priority = models.CharField(max_length=10, choices=HELPDESK_PRIORITY, default="Medium")
    comments = JSONField(default=list, blank=True)

    def add_comment(self, member, comment_text):
        comment_data = {"commented_by": member.full_name, "comment": comment_text, "created_at": timezone.now().isoformat()}
        self.comments.append(comment_data)
        self.save()
        Notification.objects.create(
            resident=self.raised_by,
            type="HelpDesk",
            message=f"New comment on ticket '{self.title}' by {member.full_name}: {comment_text}"
        )

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        Notification.objects.create(
            resident=self.raised_by,
            type="HelpDesk",
            message=f"Your ticket '{self.title}' status is now {self.status}"
        )


# ---------- NoticeBoard ----------
class NoticeBoard(Base):
    society = models.ForeignKey(Society, on_delete=models.CASCADE, related_name="notices")
    title = models.CharField(max_length=200)
    message = models.TextField()
    posted_by = models.ForeignKey(Member, on_delete=models.SET_NULL, null=True, blank=True, related_name="notices")
    posted_at = models.DateTimeField(default=timezone.now)
    expiry_date = models.DateField(blank=True, null=True)
    notice_for = models.CharField(max_length=10, choices=NOTICE_FOR_CHOICES, default="ALL")
    specific_flats = models.ManyToManyField(Flat, blank=True, related_name="flat_notices")
    status = models.CharField(max_length=20, choices=NOTICE_STATUS, default="Active")

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.notice_for == "ALL":
            recipients = self.society.members.filter(role="Resident")
        else:
            recipients = Member.objects.filter(owned_flats__in=self.specific_flats.all())
        for resident in recipients:
            Notification.objects.create(
                resident=resident,
                type="Notice",
                message=f"New notice posted: {self.title}"
            )
