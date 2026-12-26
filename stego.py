from PIL import Image
import os
import base64
import requests
from io import BytesIO

from security import (
    encrypt_message,
    decrypt_message,
    sign_message,
    verify_signature
)

UPLOAD_FOLDER = "static/generated"

# =========================
# GENERATE AI IMAGE
# =========================

def generate_ai_image(prompt, filepath):

    url = f"https://image.pollinations.ai/prompt/{prompt}"

    response = requests.get(url)

    image = Image.open(BytesIO(response.content))

    image.save(filepath)

# =========================
# ENCODE MESSAGE
# =========================

def encode_message(prompt, secret_message, filename):

    filepath = os.path.join(
        UPLOAD_FOLDER,
        filename
    )

    # Generate AI Image
    generate_ai_image(prompt, filepath)

    # Encrypt Message
    encrypted = encrypt_message(
        secret_message
    )

    # Create Digital Signature
    signature = sign_message(
        encrypted
    )

    # Convert to Base64
    encrypted_b64 = base64.b64encode(
        encrypted
    ).decode('ascii')

    signature_b64 = base64.b64encode(
        signature
    ).decode('ascii')

    # Combine Data
    final_data = (
        encrypted_b64 +
        "###" +
        signature_b64
    )

    img = Image.open(filepath)

    img = img.convert("RGB")

    pixels = img.load()

    # Convert to Binary
    binary = ''.join(
        format(ord(i), '08b')
        for i in final_data
    )

    # End Marker
    binary += '11111110'

    data_index = 0

    # Hide Data in Pixels
    for y in range(img.height):

        for x in range(img.width):

            pixel = list(
                pixels[x, y]
            )

            for n in range(3):

                if data_index < len(binary):

                    pixel[n] = (
                        pixel[n] & ~1 |
                        int(binary[data_index])
                    )

                    data_index += 1

            pixels[x, y] = tuple(pixel)

    img.save(filepath)

    return filepath

# =========================
# DECODE MESSAGE
# =========================

def decode_message(image_path):

    img = Image.open(image_path)

    img = img.convert("RGB")

    pixels = img.load()

    binary_data = ""

    # Extract Binary Data
    for y in range(img.height):

        for x in range(img.width):

            pixel = pixels[x, y]

            for n in range(3):

                binary_data += str(
                    pixel[n] & 1
                )

    # Split into bytes
    all_bytes = [

        binary_data[i:i+8]

        for i in range(
            0,
            len(binary_data),
            8
        )
    ]

    decoded_bytes = bytearray()

    # Stop at End Marker
    for byte in all_bytes:

        if byte == '11111110':
            break

        decoded_bytes.append(
            int(byte, 2)
        )

    # Decode safely
    decoded = decoded_bytes.decode(
        'utf-8',
        errors='ignore'
    )

    # Split encrypted data and signature
    encrypted_b64, signature_b64 = decoded.split(
        "###"
    )

    encrypted_data = base64.b64decode(
        encrypted_b64.encode('ascii')
    )

    signature = base64.b64decode(
        signature_b64.encode('ascii')
    )

    # Verify Signature
    verified = verify_signature(
        encrypted_data,
        signature
    )

    if not verified:

        return (
            "WARNING: Message Tampered "
            "or Fake Sender"
        )

    # Decrypt Message
    secret_message = decrypt_message(
        encrypted_data
    )

    return secret_message