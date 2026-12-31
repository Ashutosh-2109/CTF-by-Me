# The Last Transmission - Solver

def rot8(x, n):
    # Rotate an 8-bit value to the right by n bits.
    return ((x >> n) | (x << (8 - n))) & 0xff


def to_bytes(x):
    # Convert the 64-bit leaked value into 8 bytes using little-endian order.
    return x.to_bytes(8, "little")


# Values obtained from the GDB format-string leaks.
# %6$p, %7$p, %8$p and %9$p
leak6 = 0xa1637fff00000000
leak7 = 0x39676624a3faa39b
leak8 = 0x104b57586577742a
leak9 = 0x72346e736d31737c


# Convert each leak into its raw byte representation.
b6 = to_bytes(leak6)
b7 = to_bytes(leak7)
b8 = to_bytes(leak8)
b9 = to_bytes(leak9)

print("[+] Raw leaked bytes:")
print("6:", b6.hex(" "))
print("7:", b7.hex(" "))
print("8:", b8.hex(" "))
print("9:", b9.hex(" "))


# Reconstruct the encoded fragments from the stack layout.
# Fragment B: last 2 bytes of b6 + first 4 bytes of b7.
fragment_b = b6[6:8] + b7[0:4]

# Fragment D: last 4 bytes of b7 + first byte of b8.
fragment_d = b7[4:8] + b8[0:1]

# Fragment A: last 7 bytes of b8 + first byte of b9.
fragment_a = b8[1:8] + b9[0:1]

# Fragment C: last 7 bytes of b9.
fragment_c = b9[1:8]


print("\n[+] Encoded fragments:")
print("A:", fragment_a.hex(" "))
print("B:", fragment_b.hex(" "))
print("C:", fragment_c.hex(" "))
print("D:", fragment_d.hex(" "))


# Undo the transformations used to encode each fragment.
# A: XOR with 0x23.
decoded_a = bytes(x ^ 0x23 for x in fragment_a)

# B: Rotate each byte right by 3 bits.
decoded_b = bytes(rot8(x, 3) for x in fragment_b)

# C: Reverse the byte sequence.
decoded_c = fragment_c[::-1]

# D: XOR with 0x57.
decoded_d = bytes(x ^ 0x57 for x in fragment_d)


print("\n[+] Decoded fragments:")
print("A:", decoded_a)
print("B:", decoded_b)
print("C:", decoded_c)
print("D:", decoded_d)


# Restore the original logical order: A -> B -> C -> D.
flag = decoded_a + decoded_b + decoded_c + decoded_d


print("\n[+] FLAG:")
print(flag.decode("ascii"))
