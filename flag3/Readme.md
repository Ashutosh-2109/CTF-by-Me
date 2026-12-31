# The Last Transmission

## Challenge

A transmission was sent, but something went wrong.

The original message is still somewhere inside the program's memory. It has been split into several pieces, transformed, and stored in a different order.

Your task is to analyze the `transmission` binary, recover the hidden fragments, decode them, and reconstruct the original flag.

### Question

**Can you analyze the `transmission` binary, recover the hidden fragments from memory, decode them, and reconstruct the final flag?**

**Flag format:**

```text
WTF{...}
```

---

## Hints

### Hint 1 — Finding the Message

> **“Don’t guess where the message sleeps. Count your way through the stack.”**

### Hint 2 — The Order of the Machine

> A number may look whole, but memory sees it in pieces.  
> Do not read the pieces as your eyes expect.  
> The little one comes first, the greater follows.  
> Read the bytes in the order the machine keeps them.


### Hint 3 
> **“Remove the garbage”**
---

# Solution

> ⚠️ Spoilers below. Stop here if you want to solve the challenge yourself.

## Step 1 — Identify the Binary

First, determine what type of file you are dealing with:

```bash
file transmission
```

Then check the binary's security protections:

```bash
checksec --file=transmission
```

---

## Step 2 — Run the Program

Execute the binary:

```bash
./transmission
```

Test how it handles format specifiers:

```text
%p %p %p %p
```

If hexadecimal pointer-like values are printed, this indicates a **format-string vulnerability**.

The vulnerable statement is effectively:

```c
printf(input);
```

Because the user-controlled input is being used directly as the format string, format specifiers such as `%p` can make `printf` read values from the stack.

---

## Step 3 — Find the Useful Stack Arguments

Enumerate the argument positions:

```text
%1$p %2$p %3$p %4$p %5$p %6$p %7$p %8$p %9$p %10$p
```

For this challenge, the useful positions are:

```text
%6$p %7$p %8$p %9$p
```

These four values contain the bytes belonging to the encoded fragments, mixed with a small amount of unrelated stack data.

---

## Step 4 — Use `strings` to Discover the Decoder Rules

Before decoding anything, inspect printable strings inside the binary:

```bash
strings transmission
```

The binary contains the following hints:

```text
8A: the mask is 0x23
6B: three turns return what was lost
7C: what travels backward must be read backward
5D: the second mask is 0x57
```

These hints give us both the **fragment length** and the **decoding operation**:

| Hint | Meaning |
|---|---|
| `8A` | Fragment A has 8 bytes |
| `6B` | Fragment B has 6 bytes |
| `7C` | Fragment C has 7 bytes |
| `5D` | Fragment D has 5 bytes |
| `mask is 0x23` | A is XOR-encoded with `0x23` |
| `three turns` | B uses a 3-bit rotation |
| `read backward` | C must be reversed |
| `second mask is 0x57` | D is XOR-encoded with `0x57` |

Therefore:

```text
A = 8 bytes
B = 6 bytes
C = 7 bytes
D = 5 bytes
```

This is how the solver knows the fragment lengths instead of guessing them.

---

## Step 5 — Verify the Leak with GDB

Open the binary in GDB:

```bash
gdb ./transmission
```

Set a breakpoint at `main`:

```gdb
break main
run
```

Now inspect the disassembly:

```gdb
disassemble main
```

Locate the `printf` call corresponding to the vulnerable `printf(input)`.

In this binary, the relevant call is at runtime around:

```text
0x555555555242 <+233>: call printf@plt
```

Set a breakpoint there:

```gdb
break *0x555555555242
continue
```

When the program asks for input, enter:

```text
%6$p %7$p %8$p %9$p
```

At the breakpoint, the input can be verified with:

```gdb
x/s $rdi
```

Then execute the `printf` call:

```gdb
continue
```

The four useful leaks are:

```text
%6$p = 0xa1637fff00000000
%7$p = 0x39676624a3faa39b
%8$p = 0x104b57586577742a
%9$p = 0x72346e736d31737c
```

---

## Step 6 — Convert the Leaks into Bytes

Each `%p` value is a 64-bit value, so it represents 8 bytes.

The target machine uses little-endian byte order. Therefore, the least significant byte comes first when interpreting the value as memory bytes.

Use:

```python
def to_bytes(x):
    return x.to_bytes(8, "little")
```

The four leaks become:

```text
Leak 6:
0xa1637fff00000000
→ 00 00 00 00 ff 7f 63 a1

Leak 7:
0x39676624a3faa39b
→ 9b a3 fa a3 24 66 67 39

Leak 8:
0x104b57586577742a
→ 2a 74 77 65 58 57 4b 10

Leak 9:
0x72346e736d31737c
→ 7c 73 31 6d 73 6e 34 72
```

For convenience:

```text
b6 = 00 00 00 00 ff 7f 63 a1
b7 = 9b a3 fa a3 24 66 67 39
b8 = 2a 74 77 65 58 57 4b 10
b9 = 7c 73 31 6d 73 6e 34 72
```

---

## Step 7 — Understand the Fragment Boundaries

The encoded fragments are placed in memory in this order:

```text
B → D → A → C
```

Their lengths are:

```text
B = 6 bytes
D = 5 bytes
A = 8 bytes
C = 7 bytes
```

The useful fragment bytes cross the 8-byte leak boundaries.

### Fragment B

The useful bytes begin at the end of `b6`:

```text
b6 = 00 00 00 00 ff 7f [63 a1]
                         ↑
                       2 bytes
```

Fragment B needs 6 bytes total, so the remaining 4 bytes come from the beginning of `b7`:

```text
b7 = [9b a3 fa a3] 24 66 67 39
      ↑
    4 bytes
```

Therefore:

```python
fragment_b = b6[6:8] + b7[0:4]
```

Result:

```text
63 a1 9b a3 fa a3
```

---

### Fragment D

The next fragment is D and it needs 5 bytes.

The next 4 bytes are the remaining bytes at the beginning of `b7`:

```text
b7 = 9b a3 fa a3 [24 66 67 39]
                  ↑
                4 bytes
```

D needs one more byte, which is the first byte of `b8`:

```text
b8 = [2a] 74 77 65 58 57 4b 10
      ↑
    1 byte
```

Therefore:

```python
fragment_d = b7[4:8] + b8[0:1]
```

Result:

```text
24 66 67 39 2a
```

---

### Fragment A

Fragment A needs 8 bytes.

After D, the remaining 7 bytes in `b8` are:

```text
b8 = 2a [74 77 65 58 57 4b 10]
       ↑
     7 bytes
```

One more byte is required, so we take the first byte of `b9`:

```text
b9 = [7c] 73 31 6d 73 6e 34 72
      ↑
    1 byte
```

Therefore:

```python
fragment_a = b8[1:8] + b9[0:1]
```

Result:

```text
74 77 65 58 57 4b 10 7c
```

---

### Fragment C

Fragment C needs 7 bytes.

After A takes the first byte of `b9`, the remaining bytes are:

```text
b9 = 7c [73 31 6d 73 6e 34 72]
      ↑
    7 bytes
```

Therefore:

```python
fragment_c = b9[1:8]
```

Result:

```text
73 31 6d 73 6e 34 72
```

---

## Step 8 — Decode Fragment A

The `strings` hint says:

```text
8A: the mask is 0x23
```

So A is XOR-encoded with `0x23`.

```python
decoded_a = bytes(x ^ 0x23 for x in fragment_a)
```

Input:

```text
74 77 65 58 57 4b 10 7c
```

After XOR:

```text
57 54 46 7b 74 68 33 5f
```

ASCII:

```text
WTF{th3_
```

So:

```text
A = WTF{th3_
```

---

## Step 9 — Decode Fragment B

The hint says:

```text
6B: three turns return what was lost
```

This means the bytes were rotated by 3 bits during encoding.

To reverse that operation, rotate every byte **right by 3 bits**:

```python
def rot8(x, n):
    return ((x >> n) | (x << (8 - n))) & 0xff

decoded_b = bytes(rot8(x, 3) for x in fragment_b)
```

Encoded B:

```text
63 a1 9b a3 fa a3
```

Decoded result:

```text
l4st_t
```

So:

```text
B = l4st_t
```

---

## Step 10 — Decode Fragment C

The hint says:

```text
7C: what travels backward must be read backward
```

Therefore, reverse the byte sequence:

```python
decoded_c = fragment_c[::-1]
```

Encoded C:

```text
73 31 6d 73 6e 34 72
```

Reversed:

```text
72 34 6e 73 6d 31 73
```

ASCII:

```text
r4nsm1s
```

So:

```text
C = r4nsm1s
```

---

## Step 11 — Decode Fragment D

The hint says:

```text
5D: the second mask is 0x57
```

Therefore, XOR D with `0x57`:

```python
decoded_d = bytes(x ^ 0x57 for x in fragment_d)
```

Encoded D:

```text
24 66 67 39 2a
```

After XOR:

```text
73 31 30 6e 7d
```

ASCII:

```text
s10n}
```

So:

```text
D = s10n}
```

---

## Step 12 — Restore the Original Order

The fragments were stored in memory in the order:

```text
B → D → A → C
```

But the original logical message is reconstructed in:

```text
A → B → C → D
```

Therefore:

```python
flag = decoded_a + decoded_b + decoded_c + decoded_d
```

Combine:

```text
A = WTF{th3_
B = l4st_t
C = r4nsm1s
D = s10n}
```

This gives:

```text
WTF{th3_l4st_tr4nsm1ss10n}
```

---

# Solver

The following is the complete solver logic used to reconstruct the flag from the GDB leaks:

```python
def rot8(x, n):
    # Rotate an 8-bit value to the right by n bits.
    return ((x >> n) | (x << (8 - n))) & 0xff


def to_bytes(x):
    # Convert the 64-bit leaked value into 8 bytes using little-endian order.
    return x.to_bytes(8, "little")


# Values obtained from the GDB leaks.
leak6 = 0xa1637fff00000000
leak7 = 0x39676624a3faa39b
leak8 = 0x104b57586577742a
leak9 = 0x72346e736d31737c


# Convert leaks into their raw memory-byte representation.
b6 = to_bytes(leak6)
b7 = to_bytes(leak7)
b8 = to_bytes(leak8)
b9 = to_bytes(leak9)


# Reconstruct the encoded fragments from the memory layout.

# Fragment B: 2 bytes from b6 + 4 bytes from b7.
fragment_b = b6[6:8] + b7[0:4]

# Fragment D: 4 bytes from b7 + 1 byte from b8.
fragment_d = b7[4:8] + b8[0:1]

# Fragment A: 7 bytes from b8 + 1 byte from b9.
fragment_a = b8[1:8] + b9[0:1]

# Fragment C: 7 bytes from b9.
fragment_c = b9[1:8]


# Undo the transformations.

# A: XOR with 0x23.
decoded_a = bytes(x ^ 0x23 for x in fragment_a)

# B: rotate each byte right by 3 bits.
decoded_b = bytes(rot8(x, 3) for x in fragment_b)

# C: reverse the bytes.
decoded_c = fragment_c[::-1]

# D: XOR with 0x57.
decoded_d = bytes(x ^ 0x57 for x in fragment_d)


# Restore the original logical order: A -> B -> C -> D.
flag = decoded_a + decoded_b + decoded_c + decoded_d

print(flag.decode("ascii"))
```

---

# Flag

```text
WTF{th3_l4st_tr4nsm1ss10n}
```


## Author Note

`solver.py` is an author-side solving script. It contains the leaked values and the fragment reconstruction/decoding logic, so it should **not** be included in the public player-facing challenge folder if you want the challenge to remain solvable.

