import cv2
from PIL import Image, ImageDraw, ImageFont
import base64
from io import BytesIO
import os

def generate_fastguard_id(passport_path, name, fire_text, date_new, expiry_new, id_new):
    # Load base image
    image_path = "/home/ubuntu/ZOHO_BACKEND/image1.png"

    image_cv = cv2.imread(image_path)

    # Define rectangle area for passport photo
    top_left = (236, 288)
    bottom_right = (768, 862)
    x1, y1 = top_left
    x2, y2 = bottom_right
    rect_width = x2 - x1
    rect_height = y2 - y1

    # Load and resize passport image
    passport_img = cv2.imread(passport_path)
    pass_height, pass_width = passport_img.shape[:2]
    pass_aspect = pass_width / pass_height
    target_aspect = rect_width / rect_height

    if pass_aspect > target_aspect:
        scale = rect_height / pass_height
        new_width = int(pass_width * scale)
        new_height = rect_height
    else:
        scale = rect_width / pass_width
        new_width = rect_width
        new_height = int(pass_height * scale)

    resized_passport = cv2.resize(passport_img, (new_width, new_height))
    x_crop = (new_width - rect_width) // 2
    y_crop = (new_height - rect_height) // 2
    cropped_passport = resized_passport[y_crop:y_crop + rect_height, x_crop:x_crop + rect_width]

    # Paste into base image
    image_cv[y1:y1 + rect_height, x1:x1 + rect_width] = cropped_passport
    cv2.rectangle(image_cv, top_left, bottom_right, (0, 0, 0), thickness=5)

    # Convert to PIL for text rendering
    image = Image.fromarray(cv2.cvtColor(image_cv, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(image)

    # Static fields
    rectangles = [
        {"coords": (0, 880, 1020, 965), "text": name, "font_factor": 0.8, "font_file": "fonts/DejaVuSans.ttf", "vertical_center": False},
        {"coords": (0, 160, 1020, 268), "text": fire_text, "font_factor": 0.8, "font_file": "fonts/DejaVuSans-Bold.ttf", "vertical_center": False}
    ]

    for rect in rectangles:
        left, top, right, bottom = rect["coords"]
        new_text = rect["text"]
        font_size = int((bottom - top) * rect["font_factor"])
        try:
            font = ImageFont.truetype(rect["font_file"], font_size)
        except IOError:
            font = ImageFont.load_default()

        draw.rectangle((left, top, right, bottom), fill=(0, 0, 0))
        bbox = font.getbbox(new_text)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        new_x = left + ((right - left) - text_width) // 2
        new_y = top + ((bottom - top) - text_height) // 2 if rect["vertical_center"] else top
        draw.text((new_x, new_y), new_text, fill=(255, 255, 255), font=font)

    # Replacement fields
    replacements = {
        "date_old": {
            "coords": (113, 1095, 381, 1145),
            "new_text": date_new,
            "font_file": "fonts/DejaVuSans.ttf"
        },
        "expiry_old": {
            "coords": (114, 1245, 382, 1294),
            "new_text": expiry_new,
            "font_file": "fonts/DejaVuSans.ttf"
        },
        "id_old": {
            "coords": (315, 1340, 715, 1404),
            "new_text": id_new,
            "font_file": "fonts/DejaVuSans-Bold.ttf"
        }
    }

    fill_color_ocr = (143, 143, 137)

    for key, info in replacements.items():
        x, y, x2, y2 = info["coords"]
        w = x2 - x
        h = y2 - y
        new_text = info["new_text"]
        font_file = info["font_file"]
        font_size = int(h * 1.0)

        try:
            font = ImageFont.truetype(font_file, font_size)
        except IOError:
            font = ImageFont.load_default()

        draw.rectangle([x, y, x + w, y + h], fill=fill_color_ocr)

        if key == "id_old":
            bbox = font.getbbox(new_text)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            new_x = x + (w - tw) // 2
            new_y = y + (h - th) // 2
            draw.text((new_x, new_y), new_text, fill=(0, 0, 0), font=font)
        else:
            draw.text((x, y), new_text, fill=(0, 0, 0), font=font)

    # Encode final image to base64
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    img_base64 = base64.b64encode(buffer.getvalue()).decode()

    return img_base64
