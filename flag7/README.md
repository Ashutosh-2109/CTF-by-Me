# Coordinates of the Past

## Question

Can you investigate the provided image, recover the hidden network evidence, analyze the TCP traffic, and retrieve the final flag?

## Solution

### Step 1 — Extract Image Metadata

Run:

```bash
exiftool location.jpeg
```

The metadata contains the clue:

```text
Image Description : 9/11
```

The `9/11` clue indicates that an OSINT investigation is required.

### Step 2 — OSINT

The clue points to the September 11 attacks and the World Trade Center area.

The coordinates used for this challenge are:

```text
40.7127° N, 74.0134° W
```

These coordinates are used as the passphrase for the steganography stage.

### Step 3 — Extract the Hidden ZIP

Run:

```bash
steghide extract -sf location.jpeg
```

Enter the passphrase:

```text
40.7127° N, 74.0134° W
```

This extracts:

```text
network_evidence.zip
```

### Step 4 — Extract the PCAP

The ZIP archive is password protected.

Run:

```bash
7z x network_evidence.zip
```

Use the same password:

```text
40.7127° N, 74.0134° W
```

This extracts:

```text
traffic.pcap
```

### Step 5 — Analyze the Network Traffic

Open the PCAP in Wireshark:

```bash
wireshark traffic.pcap
```

Apply the TCP filter:

```text
tcp
```

The relevant TCP communication uses port `8080`.

Use:

```text
tcp.port == 8080
```

Then right-click a packet from the suspicious connection and select:

```text
Follow → TCP Stream
```

The stream contains the following Base64-encoded payload:

```text
V0RGe2Nvb3JkaW5hdGVzX2xlZF90b190aGVfd2lyZX0=
```

### Step 6 — Decode the Payload

Run:

```bash
echo 'V0RGe2Nvb3JkaW5hdGVzX2xlZF90b190aGVfd2lyZX0=' | base64 -d
```

The decoded output is:

```text
WTF{coordinates_led_to_the_wire}
```

## Final Flag

```text
WTF{coordinates_led_to_the_wire}
```
