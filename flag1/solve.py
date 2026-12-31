hex_string = "4744366b3f21554f2659686d"

ascii_string = bytes.fromhex(hex_string).decode("ascii")

result = ""

for char in ascii_string:
    result += chr(ord(char) + 16)

print("Original ASCII:", ascii_string)
print("After adding 16:", result)
