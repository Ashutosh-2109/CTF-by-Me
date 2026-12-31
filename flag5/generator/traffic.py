from scapy.all import IP, TCP, UDP, DNS, DNSQR
import random

from config import (
    DNS_SERVER,
    WEB_SERVERS,
    C2_SERVER,
    C2_PORT,
    C2_DOMAIN,
    C2_PATH,
)


# ============================================================
# NORMAL DNS
# ============================================================

NORMAL_DOMAINS = [
    "example.com",
    "example.org",
    "example.net",
    "cdn.example.com",
    "updates.example.com",
    "mail.example.com",
    "api.example.com",
    "status.example.com",
]


def create_dns_query(src_ip, domain, sport):

    return (
        IP(
            src=src_ip,
            dst=DNS_SERVER
        )
        / UDP(
            sport=sport,
            dport=53
        )
        / DNS(
            rd=1,
            qd=DNSQR(
                qname=domain
            )
        )
    )


def generate_normal_dns(hosts, count=300):

    packets = []

    for _ in range(count):

        src_ip = random.choice(hosts)
        domain = random.choice(NORMAL_DOMAINS)
        sport = random.randint(1024, 65535)

        packets.append(
            create_dns_query(
                src_ip,
                domain,
                sport
            )
        )

    return packets


# ============================================================
# NORMAL HTTP
# ============================================================

NORMAL_PATHS = [
    "/",
    "/news",
    "/login",
    "/images/logo.png",
    "/api/status",
    "/updates",
    "/favicon.ico",
]


def create_http_request(
    src_ip,
    dst_ip,
    path,
    sport
):

    request = (
        f"GET {path} HTTP/1.1\r\n"
        f"Host: internal.example\r\n"
        f"User-Agent: Mozilla/5.0\r\n"
        f"Connection: keep-alive\r\n"
        f"\r\n"
    )

    return (
        IP(
            src=src_ip,
            dst=dst_ip
        )
        / TCP(
            sport=sport,
            dport=80,
            flags="PA"
        )
        / request
    )


def generate_normal_http(hosts, count=150):

    packets = []

    for _ in range(count):

        src_ip = random.choice(hosts)
        dst_ip = random.choice(WEB_SERVERS)
        path = random.choice(NORMAL_PATHS)
        sport = random.randint(1024, 65535)

        packets.append(
            create_http_request(
                src_ip,
                dst_ip,
                path,
                sport
            )
        )

    return packets


# ============================================================
# C2 BEACON
# ============================================================

def create_c2_beacon(
    src_ip,
    dst_ip,
    sport,
    payload
):

    request = (
        f"POST {C2_PATH} HTTP/1.1\r\n"
        f"Host: {C2_DOMAIN}\r\n"
        f"User-Agent: Mozilla/5.0\r\n"
        f"Content-Type: application/x-www-form-urlencoded\r\n"
        f"Content-Length: {len(payload)}\r\n"
        f"\r\n"
        f"{payload}"
    )

    return (
        IP(
            src=src_ip,
            dst=dst_ip
        )
        / TCP(
            sport=sport,
            dport=C2_PORT,
            flags="PA"
        )
        / request
    )


def generate_c2_beacons(
    victim_ip,
    count=10
):

    payloads = [
        "status=ok",
        "status=ok",
        "task=resolve",
        "status=ok",
        "mode=hex",
        "status=ok&msg=FLAG%7Bc2_found%7D",
        "transform=reverse",
        "route=resolver",
        "status=ok",
        "status=complete",
    ]

    packets = []

    for payload in payloads[:count]:

        sport = random.randint(
            1024,
            65535
        )

        packets.append(
            create_c2_beacon(
                victim_ip,
                C2_SERVER,
                sport,
                payload
            )
        )

    return packets
