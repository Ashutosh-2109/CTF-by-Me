Step 1 — Extract the Hidden File from the Image

The challenge begins with the image:

One_Six.jpeg

The first step is to check whether the image contains an embedded file using steghide:

steghide extract -sf One_Six.jpeg

The command prompts for a passphrase.

However, the passphrase is not directly provided. It must first be discovered from the image metadata.

Step 2 — Inspect the Image Metadata

Use ExifTool to examine the metadata:

exiftool One_Six.jpeg

Among the metadata fields, the following comment is present:

I am not a sound, yet I can be heard.I am not a clock, yet I count the beat.I tell you how often something returns,measured in cycles, but never in distance.

This sentence acts as a clue.

this indicates frequency

the letter with frequency 16 in story.txt 

Step 3 — Identify the Passphrase

After analyzing the contents of story.txt, the word that occurs exactly 16 times is:

lantern

Therefore:

Passphrase = lantern

This passphrase is then used to unlock the next stage of the challenge.

The extracted file is:

secret.txt
Step 4 — Analyze secret.txt

The contents of secret.txt initially appear to be meaningless or "rubbish" characters.

At the end of the file, however, there is an important clue:

"The symbols belonged to an ancient base, and the ASCII mark opened the door. From there, every character moved sixteen places forward."

This clue indicates two operations:

The data is encoded using base 16, i.e. hexadecimal.
After converting the hexadecimal data to ASCII, 16 must be added to the ASCII value of every character.
Step 5 — Decode the Hexadecimal Data

The hexadecimal string is:

4744366b3f21554f2659686d

It can first be converted from hexadecimal to ASCII.

Python code:

hex_string = "4744366b3f21554f2659686d"

ascii_string = bytes.fromhex(hex_string).decode("ascii")

result = ""

for char in ascii_string:
    result += chr(ord(char) + 16)

print("Original ASCII:", ascii_string)
print("After adding 16:", result)

The hexadecimal decoding produces:

6<17k8YTTU^O9^O9]QWUm

This still does not resemble a flag.

The final clue tells us to move every character 16 ASCII positions forward.

After applying the transformation:

WTF{O1n_6ix}
🚩 Final Flag
WTF{O1n_6ix}
