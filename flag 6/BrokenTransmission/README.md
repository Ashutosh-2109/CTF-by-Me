# TCP Split-and-Reassemble — Broken Transmission

## Challenge Information

- **Category:** Network / TCP
- **Challenge Type:** Packet Analysis
- **Tool:** Wireshark
- **Flag:** `WTF{Broken_Transmission}`

---

## Problem Statement

A TCP transmission was captured, but the data appears to be broken and mixed with unrelated traffic.

Your task is to analyze the provided PCAP file, identify the relevant TCP payloads, recover the ordering information, and reconstruct the original flag.

### Challenge File

```text
challenge/transmission.pcap
```

---

#
## Riddle — Find the Port

Before analyzing the packets, solve this small riddle:

> **Four guards stand at the gate,**  
> **and each guard wears the same number.**  
> **Four times repeated, they mark the way.**  
> **Find the four-digit port where the broken transmission speaks.**

**Question:** Which port should you investigate?

<details>
<summary>Hint</summary>

The answer is a four-digit number made by repeating the same digit four times.

</details>

**Answer:** `4444`

Use the discovered port to narrow down the relevant network traffic in Wireshark.

# Questions

1. Which TCP conversation contains the suspicious data?
2. Which port is being used for the transmission?
3. How many packets contain actual flag chunks?
4. How can you distinguish the flag chunks from the decoy packets?
5. What information is present before the `|` character in each useful payload?
6. In what order should the chunks be arranged?
7. What is the final flag?

---

# Solution / Walkthrough

> **Note:** This section is intended for challenge authors and the official solution.

## Step 1 — Open the PCAP

Open the capture in Wireshark:

```bash
wireshark challenge/transmission.pcap
```

The capture contains a TCP conversation between:

```text
10.10.10.1:4444
        ↓
10.10.10.2:4444
```

---

## Step 2 — Filter the TCP traffic

Use the following Wireshark display filter:

```text
tcp.port == 4444
```

This removes unrelated protocols and focuses on the challenge traffic.

You should see the TCP handshake followed by data packets.

---

## Step 3 — Inspect the TCP payload

Select a packet containing application data.

In the packet details, expand:

```text
Transmission Control Protocol
    └── TCP payload
```

The payload contains short strings such as:

```text
03|_Tr
06|sio
01|Bro
XX|PING
04|ans
00|WTF{
07|n}
XX|DEBUG
02|ken
05|mis
```

The order is intentionally randomized.

---

## Step 4 — Identify the decoys

Some packets contain:

```text
XX|PING
XX|DEBUG
XX|KEEPALIVE
XX|STATUS_OK
```

These are decoy packets.

The useful packets contain a **two-digit numeric index** before the `|` separator:

```text
00|...
01|...
02|...
03|...
04|...
05|...
06|...
07|...
```

Therefore, the `XX|...` packets can be ignored.

---

## Step 5 — Extract the useful chunks

Collect only the packets containing indexes `00` through `07`.

For example, the capture may present them in an order similar to:

```text
03|_Tr
06|sio
01|Bro
04|ans
00|WTF{
07|n}
02|ken
05|mis
```

The transmission order is not the correct flag order.

The number before `|` is the ordering information.

---

## Step 6 — Reorder the chunks

Sort the useful packets by their numeric index:

```text
00 → WTF{
01 → Bro
02 → ken
03 → _Tr
04 → ans
05 → mis
06 → sio
07 → n}
```

---

## Step 7 — Concatenate the chunks

Join the data portions together:

```text
WTF{
Bro
ken
_Tr
ans
mis
sio
n}
```

This produces:

```text
WTF{Broken_Transmission}
```

---

# Final Answer

```text
WTF{Broken_Transmission}
```

---

# Intended Solve Path

The intended solver workflow is:

```text
PCAP
  ↓
Wireshark
  ↓
Filter TCP port 4444
  ↓
Inspect TCP payloads
  ↓
Identify numeric-indexed chunks
  ↓
Ignore XX decoys
  ↓
Extract indexes + data
  ↓
Sort by index
  ↓
Concatenate chunks
  ↓
Recover the flag
```

---

# Technical Notes

The challenge generator creates:

- A TCP SYN packet
- A TCP SYN-ACK packet
- A TCP ACK packet
- 8 real flag-chunk packets
- 8 decoy packets
- A TCP FIN packet

Total:

```text
20 packets
```

The flag chunks are transmitted in a randomized order, while their original indexes remain inside the payload.

The TCP sequence numbers remain consistent with the generated transmission order, so the challenge focuses on **logical chunk reassembly rather than TCP protocol reconstruction**.

---

# Files

```text
tcp-split-reassemble/
├── challenge/
│   └── transmission.pcap
├── generator/
│   └── generate.py
├── solution/
│   └── solve.py
├── README.md
├── requirements.txt
└── .gitignore
```

---

## Author Notes

### Flag

```text
WTF{Broken_Transmission}
```

### Generation

Run:

```bash
python3 generator/generate.py
```

This regenerates:

```text
challenge/transmission.pcap
```

Because the packet order is randomized, the exact packet ordering will change each time the PCAP is generated, but the chunk indexes remain consistent.
