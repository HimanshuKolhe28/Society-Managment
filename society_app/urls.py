from django.urls import path
from . import views

urlpatterns = [
    path('send-otp-first-time/', views.send_otp_first_time, name='send_otp_first_time'),
    path('verify-otp/', views.verify_otp_view, name='verify_otp'),
    path('login/', views.login_with_email_or_mobile, name='login_with_email_or_mobile'),
    path('api/decode-jwt-token/', views.decode_jwt_token, name='decode-jwt-token'),
    path('api/refresh-token/', views.refresh_token_view, name='refresh-token'),

    
    # To Create and Get Societies
    path('api/create-society/', views.create_society, name='create-society'),
    path('api/get-all-societies/',views.get_all_societies, name='get-all-societies'),

    # To Create and Get Flats by Society ID
    path('api/society/<int:society_id>/create-flat/', views.create_flat, name='create-flat'),
    path('society/<int:society_id>/flats/', views.get_flats_by_society, name='get-flats-by-society'),

# To Create and Get Members by Flat ID
    path('residents/create/', views.create_resident, name='create_resident'),

    



]
