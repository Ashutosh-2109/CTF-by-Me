# =========================
# NETWORK CONFIG
# =========================

VICTIM_IP = "10.10.10.15"

NORMAL_HOSTS = [
    "10.10.10.10",
    "10.10.10.11",
    "10.10.10.12",
    "10.10.10.15",
    "10.10.10.16",
]

DNS_SERVER = "10.10.10.53"

WEB_SERVERS = [
    "10.10.10.20",
    "10.10.10.21",
    "10.10.10.22",
]

# =========================
# C2
# =========================

C2_SERVER = "185.199.108.50"
C2_PORT = 8080
C2_DOMAIN = "sync-update.example"
C2_PATH = "/api/sync"

# =========================
# DNS EXFIL
# =========================

EXFIL_DOMAIN = "resolver-sync.example"

# =========================
# CHALLENGE
# =========================

FLAG = "WTF{the_resolver_was_the_dead_drop}"

DNS_BACKGROUND_COUNT = 300
HTTP_BACKGROUND_COUNT = 150
C2_BEACON_COUNT = 10
DNS_DECOY_COUNT = 8
