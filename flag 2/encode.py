from PIL import Image

INPUT_IMAGE = "riddle.png"
OUTPUT_IMAGE = "primary_secret.png"
FLAG_FILE = "flag.txt"

# Caesar shift is now +1
SHIFT = 1

# Marks the end of the hidden message
END_MARKER = "<<<END>>>"


def caesar_encode(text, shift):
    result = ""

    for char in text:
        # Shift uppercase letters
        if 'A' <= char <= 'Z':
            result += chr(
                (ord(char) - ord('A') + shift) % 26 + ord('A')
            )

        # Shift lowercase letters
        elif 'a' <= char <= 'z':
            result += chr(
                (ord(char) - ord('a') + shift) % 26 + ord('a')
            )

        # Keep numbers, braces, underscores, etc. unchanged
        else:
            result += char

    return result


def text_to_bits(text):
    data = text.encode("utf-8")
    bits = []

    # Convert every byte into 8 binary bits
    for byte in data:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)

    return bits


# --------------------------------------------------
# Read flag
# --------------------------------------------------

with open(FLAG_FILE, "r", encoding="utf-8") as f:
    flag = f.read().strip()

print(f"[+] Original flag: {flag}")


# --------------------------------------------------
# Apply Caesar +1
# --------------------------------------------------

encoded_flag = caesar_encode(flag, SHIFT)

print(f"[+] After Caesar +1: {encoded_flag}")


# --------------------------------------------------
# Add end marker
# --------------------------------------------------

message = encoded_flag + END_MARKER
bits = text_to_bits(message)

print(f"[+] Total bits: {len(bits)}")


# --------------------------------------------------
# Load image
# --------------------------------------------------

image = Image.open(INPUT_IMAGE).convert("RGB")

width, height = image.size
capacity = width * height

if len(bits) > capacity:
    raise ValueError(
        f"Image too small! Need {len(bits)} pixels, "
        f"but only {capacity} are available."
    )

pixels = image.load()


# --------------------------------------------------
# Store bits in Blue-channel LSB
# --------------------------------------------------

bit_index = 0
modified_pixels = 0

for y in range(height):
    for x in range(width):

        if bit_index >= len(bits):
            break

        r, g, b = pixels[x, y]

        # Bit that we want to hide
        target_bit = bits[bit_index]

        # Current Blue-channel LSB
        current_bit = b & 1

        # Change Blue only when its LSB doesn't match
        if current_bit != target_bit:

            if b == 255:
                b -= 1
            else:
                b += 1

            modified_pixels += 1

        # Keep Red and Green unchanged
        pixels[x, y] = (r, g, b)

        bit_index += 1

    if bit_index >= len(bits):
        break


# --------------------------------------------------
# Save final stego image
# --------------------------------------------------

image.save(OUTPUT_IMAGE, "PNG")

print("[+] Encoding complete!")
print(f"[+] Output file: {OUTPUT_IMAGE}")
print(f"[+] Blue pixels modified: {modified_pixels}")
print("[+] Maximum pixel change: 1")
