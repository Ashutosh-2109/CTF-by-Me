from scapy.all import IP, TCP, Raw, wrpcap
import random
import os


# ============================================================
# Configuration
# ============================================================

FLAG = "WTF{Broken_Transmission}"

SOURCE_IP = "10.10.10.1"
DEST_IP = "10.10.10.2"

SOURCE_PORT = 4444
DEST_PORT = 4444

CLIENT_SEQ = 1000
SERVER_SEQ = 2000


# ============================================================
# 1. Split the flag into indexed chunks
# ============================================================

indexed_chunks = [
    (0, FLAG[0:4]),     # WTF{
    (1, FLAG[4:7]),     # Bro
    (2, FLAG[7:10]),    # ken
    (3, FLAG[10:13]),   # _Tr
    (4, FLAG[13:16]),   # ans
    (5, FLAG[16:19]),   # mis
    (6, FLAG[19:22]),   # sio
    (7, FLAG[22:25]),   # n}
]


# ============================================================
# 2. Randomize transmission order
# ============================================================

random.shuffle(indexed_chunks)


# ============================================================
# 3. Create TCP handshake
# ============================================================

packets = []

# SYN
syn = (
    IP(src=SOURCE_IP, dst=DEST_IP)
    / TCP(
        sport=SOURCE_PORT,
        dport=DEST_PORT,
        flags="S",
        seq=CLIENT_SEQ
    )
)

# SYN-ACK
syn_ack = (
    IP(src=DEST_IP, dst=SOURCE_IP)
    / TCP(
        sport=DEST_PORT,
        dport=SOURCE_PORT,
        flags="SA",
        seq=SERVER_SEQ,
        ack=CLIENT_SEQ + 1
    )
)

# ACK
ack = (
    IP(src=SOURCE_IP, dst=DEST_IP)
    / TCP(
        sport=SOURCE_PORT,
        dport=DEST_PORT,
        flags="A",
        seq=CLIENT_SEQ + 1,
        ack=SERVER_SEQ + 1
    )
)

packets.extend([
    syn,
    syn_ack,
    ack
])


# ============================================================
# 4. Create decoy messages
# ============================================================

decoys = [
    "PING",
    "STATUS_OK",
    "KEEPALIVE",
    "DEBUG",
    "HEARTBEAT",
    "RETRY",
    "SESSION_ACTIVE",
    "CONNECTION_OK",
]


# ============================================================
# 5. Mix real chunks and decoys
# ============================================================

items = []

# Real flag chunks
for index, chunk in indexed_chunks:
    items.append(("real", index, chunk))

# Decoys
for decoy in decoys:
    items.append(("decoy", None, decoy))

# Randomize everything
random.shuffle(items)


# ============================================================
# 6. Create TCP data packets
# ============================================================

current_seq = CLIENT_SEQ + 1

for item_type, index, data in items:

    if item_type == "real":
        # Format:
        # 03|_Tr
        payload = f"{index:02d}|{data}"

    else:
        # Decoy format:
        # XX|PING
        payload = f"XX|{data}"

    packet = (
        IP(src=SOURCE_IP, dst=DEST_IP)
        / TCP(
            sport=SOURCE_PORT,
            dport=DEST_PORT,
            flags="PA",
            seq=current_seq,
            ack=SERVER_SEQ + 1
        )
        / Raw(load=payload)
    )

    packets.append(packet)

    # Move TCP sequence number forward
    current_seq += len(payload)


# ============================================================
# 7. Create TCP FIN packet
# ============================================================

fin = (
    IP(src=SOURCE_IP, dst=DEST_IP)
    / TCP(
        sport=SOURCE_PORT,
        dport=DEST_PORT,
        flags="FA",
        seq=current_seq,
        ack=SERVER_SEQ + 1
    )
)

packets.append(fin)


# ============================================================
# 8. Save PCAP
# ============================================================

os.makedirs("challenge", exist_ok=True)

output_file = "challenge/transmission.pcap"

wrpcap(output_file, packets)


# ============================================================
# 9. Display information
# ============================================================

print()
print("[+] TCP Split-and-Reassemble challenge generated!")
print(f"[+] Output : {output_file}")
print(f"[+] Packets: {len(packets)}")
print("[+] Flag chunks randomized.")
print("[+] Decoy packets added.")
print()
