"""Password-based file encryption tool (AES-256-GCM + PBKDF2-HMAC-SHA256).

Usage:
    python encrypt.py encrypt file.txt            -> file.txt.enc
    python encrypt.py decrypt file.txt.enc        -> file.txt
The password is asked on the command line (not echoed).

File format:  MAGIC(4) | SALT(16) | NONCE(12) | CIPHERTEXT + GCM_TAG(16)
"""
import argparse
import getpass
import os
import sys

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

MAGIC = b"SIF1"
SALT_LEN = 16
NONCE_LEN = 12
ITERATIONS = 600_000  # OWASP recommendation (PBKDF2-HMAC-SHA256)


def derive_key(password: str, salt: bytes) -> bytes:
    """Derive a 256-bit AES key from the password."""
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITERATIONS)
    return kdf.derive(password.encode("utf-8"))


def encrypt_data(data: bytes, password: str) -> bytes:
    salt = os.urandom(SALT_LEN)
    nonce = os.urandom(NONCE_LEN)
    key = derive_key(password, salt)
    ct = AESGCM(key).encrypt(nonce, data, MAGIC)  # MAGIC = additional authenticated data
    return MAGIC + salt + nonce + ct


def decrypt_data(packet: bytes, password: str) -> bytes:
    if packet[:4] != MAGIC:
        raise ValueError("Invalid file format.")
    salt = packet[4:4 + SALT_LEN]
    nonce = packet[4 + SALT_LEN:4 + SALT_LEN + NONCE_LEN]
    ct = packet[4 + SALT_LEN + NONCE_LEN:]
    key = derive_key(password, salt)
    try:
        return AESGCM(key).decrypt(nonce, ct, MAGIC)
    except InvalidTag:
        raise ValueError("Wrong password or file was modified (integrity failure).")


def main():
    ap = argparse.ArgumentParser(description="AES-256-GCM file encryption tool")
    ap.add_argument("op", choices=["encrypt", "decrypt"])
    ap.add_argument("file")
    ap.add_argument("-o", "--output", help="output file name (optional)")
    a = ap.parse_args()

    password = getpass.getpass("Password: ")
    if a.op == "encrypt":
        if getpass.getpass("Password (again): ") != password:
            sys.exit("Passwords do not match.")
        output = a.output or a.file + ".enc"
        with open(a.file, "rb") as f:
            data = f.read()
        with open(output, "wb") as f:
            f.write(encrypt_data(data, password))
    else:
        output = a.output or (a.file[:-4] if a.file.endswith(".enc") else a.file + ".dec")
        with open(a.file, "rb") as f:
            packet = f.read()
        try:
            data = decrypt_data(packet, password)
        except ValueError as e:
            sys.exit(f"Error: {e}")
        with open(output, "wb") as f:
            f.write(data)
    print(f"Done -> {output}")


if __name__ == "__main__":
    main()
