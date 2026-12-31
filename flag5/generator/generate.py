from scapy.all import wrpcap
import random

from config import (
    NORMAL_HOSTS,
    VICTIM_IP,
    DNS_BACKGROUND_COUNT,
    HTTP_BACKGROUND_COUNT,
    C2_BEACON_COUNT,
    DNS_DECOY_COUNT,
)

from traffic import (
    generate_normal_dns,
    generate_normal_http,
    generate_c2_beacons,
)

from exfil import (
    generate_dns_exfil,
    generate_dns_decoys,
)


# ============================================================
# SETTINGS
# ============================================================

OUTPUT_FILE = "../challenge/dead_drop.pcap"

random.seed(1337)

# Timeline length in seconds
TIMELINE_SECONDS = 180


# ============================================================
# GENERATE TRAFFIC
# ============================================================

print("[+] Generating normal DNS...")

dns_packets = generate_normal_dns(
    NORMAL_HOSTS,
    DNS_BACKGROUND_COUNT
)


print("[+] Generating normal HTTP...")

http_packets = generate_normal_http(
    NORMAL_HOSTS,
    HTTP_BACKGROUND_COUNT
)


print("[+] Generating C2 beacons...")

c2_packets = generate_c2_beacons(
    VICTIM_IP,
    C2_BEACON_COUNT
)


print("[+] Generating DNS exfiltration...")

exfil_packets = generate_dns_exfil(
    VICTIM_IP
)


print("[+] Generating DNS decoys...")

decoy_packets = generate_dns_decoys(
    VICTIM_IP,
    DNS_DECOY_COUNT
)


# ============================================================
# C2 ORDERING CLUE
# ============================================================
#
# The DNS exfil chunks use these labels in this order.
#
# This clue is deliberately hidden inside the C2 traffic.
#
# The solver should discover:
#
#     palette=blue,amber,red,...
#
# and use that order to reconstruct the DNS data.
#
# ============================================================

C2_PALETTE = (
    "blue,amber,red,green,purple,"
    "silver,orange,yellow,cyan"
)


# ============================================================
# REPLACE ONE C2 PAYLOAD WITH THE PALETTE CLUE
# ============================================================
#
# Our current C2 generator creates the packets internally.
# We modify the payload of one packet here so the final PCAP
# contains the ordering clue.
#
# ============================================================

if len(c2_packets) >= 9:

    # Rebuild packet #9 with the ordering clue.
    #
    # We use the existing packet structure and simply replace
    # its Raw payload.

    from scapy.all import Raw

    packet = c2_packets[8]

    new_payload = (
        "palette="
        + C2_PALETTE
    )

    # Find the TCP layer and replace its payload.
    tcp_layer = packet.getlayer("TCP")

    tcp_layer.remove_payload()

    request = (
        "POST /api/sync HTTP/1.1\r\n"
        "Host: sync-update.example\r\n"
        "User-Agent: Mozilla/5.0\r\n"
        "Content-Type: application/x-www-form-urlencoded\r\n"
        f"Content-Length: {len(new_payload)}\r\n"
        "\r\n"
        f"{new_payload}"
    )

    tcp_layer.add_payload(
        Raw(load=request.encode())
    )


# ============================================================
# CREATE TIMELINE
# ============================================================

timed_packets = []


# ------------------------------------------------------------
# NORMAL DNS
# ------------------------------------------------------------

for packet in dns_packets:

    timestamp = random.uniform(
        0,
        TIMELINE_SECONDS
    )

    timed_packets.append(
        (timestamp, packet)
    )


# ------------------------------------------------------------
# NORMAL HTTP
# ------------------------------------------------------------

for packet in http_packets:

    timestamp = random.uniform(
        0,
        TIMELINE_SECONDS
    )

    timed_packets.append(
        (timestamp, packet)
    )


# ============================================================
# C2 BEACON TIMELINE
# ============================================================

# Start C2 after some normal traffic has already occurred.

c2_time = 35.0


for packet in c2_packets:

    # Add jitter between 5 and 7 seconds.

    c2_time += random.uniform(
        5.0,
        7.0
    )

    packet.time = c2_time

    timed_packets.append(
        (c2_time, packet)
    )


# ============================================================
# DNS EXFIL TIMELINE
# ============================================================

# Start exfil after the C2 channel has been active.

exfil_start = 75.0


for packet in exfil_packets:

    exfil_start += random.uniform(
        2.0,
        5.0
    )

    packet.time = exfil_start

    timed_packets.append(
        (exfil_start, packet)
    )


# ============================================================
# DNS DECOYS
# ============================================================

for packet in decoy_packets:

    timestamp = random.uniform(
        40,
        TIMELINE_SECONDS
    )

    timed_packets.append(
        (timestamp, packet)
    )


# ============================================================
# SORT EVERYTHING BY TIMESTAMP
# ============================================================

timed_packets.sort(
    key=lambda item: item[0]
)


# ============================================================
# WRITE FINAL PCAP
# ============================================================

packets = []

for timestamp, packet in timed_packets:

    packet.time = timestamp

    packets.append(
        packet
    )


wrpcap(
    OUTPUT_FILE,
    packets
)


# ============================================================
# SUMMARY
# ============================================================

print()
print("=" * 60)
print("DEAD DROP PCAP GENERATED")
print("=" * 60)

print(
    f"Normal DNS       : {len(dns_packets)}"
)

print(
    f"Normal HTTP      : {len(http_packets)}"
)

print(
    f"C2 Beacons       : {len(c2_packets)}"
)

print(
    f"DNS Exfil        : {len(exfil_packets)}"
)

print(
    f"DNS Decoys       : {len(decoy_packets)}"
)

print(
    f"Total Packets    : {len(packets)}"
)

print(
    f"Timeline         : {TIMELINE_SECONDS} seconds"
)

print(
    f"Output           : {OUTPUT_FILE}"
)

print("=" * 60)
