from django.contrib import admin
from .models import (
    Society, Flat, Member, VehicleParking, Notification,
    Amenity, HelpDesk, NoticeBoard, UserLogin
)

admin.site.register(Society)
admin.site.register(Flat)
admin.site.register(Member)
admin.site.register(VehicleParking)
admin.site.register(Notification)
admin.site.register(Amenity)
admin.site.register(HelpDesk)
admin.site.register(NoticeBoard)
admin.site.register(UserLogin)
