# utilities/qr_code.py
import qrcode
from io import BytesIO
from django.core.files import File

def generate_qr_code(data, size=200):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img = img.resize((size, size))
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    return File(buffer, name=f"{data}.png")
