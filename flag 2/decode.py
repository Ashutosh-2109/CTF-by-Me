from PIL import Image

INPUT_IMAGE = "primary_secret.png"

SHIFT = 1
END_MARKER = "<<<END>>>"


def bits_to_bytes(bits):
    data = bytearray()

    for i in range(0, len(bits), 8):

        byte_bits = bits[i:i + 8]

        if len(byte_bits) < 8:
            break

        value = 0

        for bit in byte_bits:
            value = (value << 1) | bit

        data.append(value)

    return bytes(data)


def caesar_decode(text, shift):
    result = ""

    for char in text:

        if 'A' <= char <= 'Z':
            result += chr(
                (ord(char) - ord('A') - shift) % 26
                + ord('A')
            )

        elif 'a' <= char <= 'z':
            result += chr(
                (ord(char) - ord('a') - shift) % 26
                + ord('a')
            )

        else:
            result += char

    return result


# --------------------------------------------------
# Load stego image
# --------------------------------------------------

image = Image.open(INPUT_IMAGE).convert("RGB")

pixels = image.load()

width, height = image.size


# --------------------------------------------------
# Extract Blue-channel LSB
# --------------------------------------------------

bits = []

for y in range(height):

    for x in range(width):

        r, g, b = pixels[x, y]

        # Get Blue LSB
        bits.append(b & 1)


# --------------------------------------------------
# Convert bits → bytes → text
# --------------------------------------------------

raw_data = bits_to_bytes(bits)

text = raw_data.decode("utf-8", errors="ignore")


# --------------------------------------------------
# Find the end marker
# --------------------------------------------------

if END_MARKER not in text:

    print("[-] No valid hidden message found.")
    exit()


encoded_message = text.split(END_MARKER)[0]

print(f"[+] Extracted message: {encoded_message}")


# --------------------------------------------------
# Reverse Caesar +3
# --------------------------------------------------

flag = caesar_decode(encoded_message, SHIFT)

print(f"[+] FLAG: {flag}")
