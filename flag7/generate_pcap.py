from scapy.all import IP, TCP, Raw, wrpcap
from pathlib import Path
import base64


# Output location for the generated network capture.
OUTPUT = Path("traffic.pcap")

# Final CTF flag.
FLAG = "WTF{coordinates_led_to_the_wire}"

# Encode the flag so it is not directly visible in the PCAP.
ENCODED_FLAG = base64.b64encode(FLAG.encode()).decode()


def create_tcp_packet(src, dst, sport, dport, seq, data):
    """Create a TCP packet carrying application data."""

    return (
        IP(src=src, dst=dst)
        / TCP(
            sport=sport,
            dport=dport,
            seq=seq,
            flags="PA",
        )
        / Raw(load=data)
    )


def generate_decoy_traffic(packets):
    """Generate normal-looking TCP traffic."""

    for i in range(1, 6):
        client_ip = f"192.168.1.{10 + i}"
        server_ip = "192.168.1.100"
        client_port = 40000 + i

        request = (
            b"GET /status HTTP/1.1\r\n"
            b"Host: server.local\r\n"
            b"Connection: keep-alive\r\n\r\n"
        )

        response = (
            b"HTTP/1.1 200 OK\r\n"
            b"Content-Type: text/plain\r\n\r\n"
            b"OK"
        )

        packets.append(
            create_tcp_packet(
                client_ip,
                server_ip,
                client_port,
                80,
                1000,
                request,
            )
        )

        packets.append(
            create_tcp_packet(
                server_ip,
                client_ip,
                80,
                client_port,
                2000,
                response,
            )
        )


def generate_hidden_stream(packets):
    """Create the TCP stream containing the hidden Base64 flag."""

    client = "192.168.1.77"
    server = "192.168.1.200"

    client_port = 45555
    server_port = 8080

    # The stream looks like an ordinary HTTP request.
    request = (
        b"GET /status HTTP/1.1\r\n"
        b"Host: telemetry.local\r\n"
        b"User-Agent: Mozilla/5.0\r\n\r\n"
    )

    packets.append(
        create_tcp_packet(
            client,
            server,
            client_port,
            server_port,
            5000,
            request,
        )
    )

    # The interesting part is hidden inside the TCP application data.
    message = (
        b"HTTP/1.1 200 OK\r\n"
        b"Content-Type: text/plain\r\n\r\n"
        b"Nothing unusual here.\n"
        b"Check the stream carefully.\n"
        b"Payload: "
        + ENCODED_FLAG.encode()
    )

    packets.append(
        create_tcp_packet(
            server,
            client,
            server_port,
            client_port,
            6000,
            message,
        )
    )


def main():
    """Generate the complete PCAP file."""

    packets = []

    # Add several ordinary TCP conversations as decoys.
    generate_decoy_traffic(packets)

    # Add the actual suspicious TCP conversation.
    generate_hidden_stream(packets)

    # Write all packets to a PCAP file.
    wrpcap(str(OUTPUT), packets)

    print(f"[+] PCAP generated: {OUTPUT}")
    print(f"[+] TCP streams created: {6}")
    print("[+] One stream contains the encoded flag.")


if __name__ == "__main__":
    main()

