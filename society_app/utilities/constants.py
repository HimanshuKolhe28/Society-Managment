# ---------- Member roles ----------
ROLE_CHOICES = [
    ("Resident", "Resident"),
    ("Committee", "Committee"),
    ("Admin", "Admin"),
    ("Security", "Security"),
]

# ---------- Shift choices ----------
SHIFT_CHOICES = [
    ("Morning", "Morning"),
    ("Evening", "Evening"),
    ("Night", "Night"),
]

# ---------- Relation choices ----------
RELATION_CHOICES = [
    ("Father", "Father"), ("Mother", "Mother"), ("Son", "Son"),
    ("Daughter", "Daughter"), ("Wife", "Wife"), ("Husband", "Husband"),
    ("Other", "Other")
]

# ---------- Vehicle types ----------
VEHICLE_TYPE_CHOICES = [
    ("Car", "Car"),
    ("Bike", "Bike"),
    ("Scooter", "Scooter"),
    ("Other", "Other")
]

# ---------- Amenity status ----------
AMENITY_STATUS = [
    ("Available", "Available"),
    ("Booked", "Booked"),
    ("Request Pending", "Request Pending")
]

# ---------- HelpDesk status & priority ----------
HELPDESK_STATUS = [
    ("Open", "Open"),
    ("In Progress", "In Progress"),
    ("Resolved", "Resolved"),
    ("Closed", "Closed")
]

HELPDESK_PRIORITY = [
    ("Low", "Low"),
    ("Medium", "Medium"),
    ("High", "High"),
    ("Urgent", "Urgent")
]

# ---------- NoticeBoard ----------
NOTICE_STATUS = [
    ("Active", "Active"),
    ("Expired", "Expired")
]

NOTICE_FOR_CHOICES = [
    ("ALL", "All Residents"),
    ("SPECIFIC", "Specific Flats")
]

# ---------- Notification types ----------
NOTIFICATION_TYPE_CHOICES = [
    ("Visitor", "Visitor"),
    ("HelpDesk", "HelpDesk"),
    ("Notice", "Notice"),
    ("Amenity", "Amenity"),
    ("CabDelivery", "CabDelivery")
]

# Login methods

LOGIN_METHOD_CHOICES = [
    ("Mobile", "Mobile OTP"),
    ("Gmail", "Email OTP"),
]

LOGIN_STATUS = [
    ("Pending", "Pending"),
    ("Verified", "Verified"),
]

AMENITY_TYPE_CHOICES = [
    ("Gym","Gym"),
    ("Swimming Pool","Swimming Pool"),
    ("Clubhouse","Clubhouse"),
    ("Tennis Court","Tennis Court"),
    ("Other","Other")
]