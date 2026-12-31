from pathlib import Path
import pyzipper


# PCAP generated in the previous step.
PCAP_FILE = Path("traffic.pcap")

# Final file that will be given to the player.
ZIP_FILE = Path("network_evidence.zip")

# Exact passphrase obtained from the OSINT stage.
PASSPHRASE = "40.7127° N, 74.0134° W"


def encrypt_pcap():
    """Create an AES-encrypted ZIP containing the PCAP."""

    # Make sure the PCAP exists before creating the archive.
    if not PCAP_FILE.exists():
        raise FileNotFoundError(
            "traffic.pcap not found. Generate the PCAP first."
        )

    # Create an AES-encrypted ZIP archive.
    with pyzipper.AESZipFile(
        ZIP_FILE,
        "w",
        compression=pyzipper.ZIP_DEFLATED,
        encryption=pyzipper.WZ_AES,
    ) as archive:

        # Set the exact coordinate passphrase.
        archive.setpassword(PASSPHRASE.encode("utf-8"))

        # Put traffic.pcap inside the encrypted archive.
        archive.write(
            PCAP_FILE,
            arcname="traffic.pcap",
        )

    print("[+] Encrypted ZIP created:", ZIP_FILE)
    print("[+] Passphrase:", PASSPHRASE)


if __name__ == "__main__":
    encrypt_pcap()

