# Primary Secret — Steganography Solution

## 1. Inspect the Image

We are given a PNG image containing a seemingly ordinary riddle.

The visible riddle is:

> I am not mixed, yet I create the rest.  
> Among the three, I stand at the base.  
> Find my true identity first.  
> Then add one and follow the trace.  
> What am I?

The first clue is:

**“Among the three”**

This suggests the three RGB channels:

- Red
- Green
- Blue

The second clue is:

**“I stand at the base.”**

This points toward the **Blue channel** in the RGB representation.

The line **“Then add one”** hints at the fact that the hidden data is embedded by changing Blue-channel values by at most 1.

---

## 2. Inspect the RGB Channels

A PNG image can be represented using RGB values:

```text
Pixel = (R, G, B)
```

Therefore, the next step is to isolate the **Blue channel**.

Using Python/Pillow:

```python
from PIL import Image

image = Image.open("stego.png").convert("RGB")

r, g, b = image.split()

b.save("blue.png")
```

Now open the extracted Blue channel:

```bash
xdg-open blue.png
```

The hidden information may become easier to notice after inspecting the channel.

---

## 3. Look at the Blue Channel's LSB

The challenge uses the **Least Significant Bit (LSB)** of each Blue-channel value.

For example:

```text
Blue value = 142

142 in binary = ........0
                       ↑
                      LSB
```

The encoder changes the Blue value by at most 1 so that its LSB represents the required message bit.

For example:

```text
140 → 141
```

or:

```text
141 → 140
```

Only one value is changed, so the visual difference is essentially imperceptible.

The important point is:

```text
Blue value
     ↓
take B & 1
     ↓
hidden bit
```

---

## 4. Extract the Blue LSBs

A simple extraction script is:

```python
from PIL import Image

image = Image.open("stego.png").convert("RGB")

bits = []

for y in range(image.height):
    for x in range(image.width):
        r, g, b = image.getpixel((x, y))

        # Extract the LSB of the Blue channel
        bits.append(str(b & 1))

# Convert every 8 bits into a byte
data = bytearray()

for i in range(0, len(bits), 8):
    byte = bits[i:i + 8]

    if len(byte) < 8:
        break

    value = int("".join(byte), 2)
    data.append(value)

message = data.decode("utf-8", errors="ignore")

print(message)
```

Run:

```bash
python3 extract.py
```

The extracted bytes directly reveal the hidden message.

---

## 5. Recover the Flag

There is **no additional Caesar cipher or other transformation** in this version of the challenge.

The solve process is simply:

```text
stego.png
    ↓
Identify the Blue channel
    ↓
Extract the Blue-channel LSBs
    ↓
Convert bits to bytes
    ↓
Read the hidden message
    ↓
FLAG
```

---

## 6. Final Flag

The extracted hidden message is:

```text
WTF{primary_colour_add_three}
```

## Important Challenge Notes

- The hidden data is stored in the **Blue-channel LSB**.
- The Blue-channel value is modified by at most **±1**.
- The original image is not required for extraction.
- The image should remain in **PNG** format; converting it to JPEG can destroy the hidden LSB data.
