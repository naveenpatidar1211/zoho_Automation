import base64
from PIL import Image,UnidentifiedImageError
import io
import json


def compress_base64_image(base64_string, quality=30):
    try:
        if ',' in base64_string:
            base64_data = base64_string.split(',')[1]
        else:
            base64_data = base64_string

        image_data = base64.b64decode(base64_data)
        image = Image.open(io.BytesIO(image_data))

        # Handle transparency for RGBA or LA modes (like PNGs)
        if image.mode in ('RGBA', 'LA'):
            background = Image.new('RGB', image.size, (255, 255, 255))  # white background
            alpha_channel = image.split()[-1]
            background.paste(image, mask=alpha_channel)
            image = background
        elif image.mode != 'RGB':
            image = image.convert('RGB')

        output = io.BytesIO()
        image.save(output, format='JPEG', quality=quality, optimize=True)

        compressed_bytes = output.getvalue()
        compressed_base64 = base64.b64encode(compressed_bytes).decode('utf-8')
        compressed_b64_str = f"data:image/jpeg;base64,{compressed_base64}"

        # Calculate size in KB
        size_kb = len(compressed_bytes) / 1024

        return compressed_b64_str, size_kb

    except (UnidentifiedImageError, base64.binascii.Error) as e:
        print("Invalid base64 image data:", str(e))
        return None, 0