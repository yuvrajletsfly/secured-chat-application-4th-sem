# ============================================================
#  SECURE CHAT APPLICATION — CLIENT SIDE
#  Features: AES Encryption + Password Protection
#  Tech: Python | socket | threading | cryptography
# ============================================================

import socket
import threading
from cryptography.fernet import Fernet

# ─────────────────────────────────────────
#  SECURITY CONFIGURATION
# ─────────────────────────────────────────

# Must be the EXACT same key as in server.py
KEY = b'7l91Tda5kCmoFDvCSPJmnhirYJSE89y0_ReN_mCcpT4='

# Fernet cipher for AES encryption/decryption
cipher = Fernet(KEY)

# ─────────────────────────────────────────
#  CLIENT CONFIGURATION
# ─────────────────────────────────────────

HOST = '192.168.31.94'
PORT = 55555

# ─────────────────────────────────────────
#  ENCRYPT & DECRYPT HELPERS
# ─────────────────────────────────────────

def encrypt(message):
    """Convert string to encrypted bytes"""
    return cipher.encrypt(message.encode('utf-8'))

def decrypt(encrypted_bytes):
    """Convert encrypted bytes back to string"""
    return cipher.decrypt(encrypted_bytes).decode('utf-8')

# ─────────────────────────────────────────
#  GET USER CREDENTIALS
# ─────────────────────────────────────────

nickname = input("Choose a nickname: ")
password = input("Enter chat password: ")

# ─────────────────────────────────────────
#  CONNECT TO SERVER
# ─────────────────────────────────────────

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))


# ─────────────────────────────────────────
#  RECEIVE MESSAGES
# ─────────────────────────────────────────

def receive_messages():
    while True:
        try:
            message = client.recv(1024)

            # Server asking for password
            if message == b'PASS':
                client.send(password.encode('utf-8'))

            # Server asking for nickname (after password approved)
            elif message == b'NICK':
                client.send(nickname.encode('utf-8'))

            # Wrong password — server rejected us
            elif message == b'WRONG_PASSWORD':
                print("[ACCESS DENIED] Incorrect password. Disconnecting.")
                client.close()
                break

            else:
                # Regular encrypted message — decrypt and print
                print(decrypt(message))

        except:
            print("[ERROR] Lost connection to the server.")
            client.close()
            break


# ─────────────────────────────────────────
#  SEND MESSAGES
# ─────────────────────────────────────────

def send_messages():
    while True:
        try:
            text = input("")
            message = f"{nickname}: {text}"

            # Encrypt before sending
            client.send(encrypt(message))

        except:
            print("[ERROR] Could not send message.")
            client.close()
            break


# ─────────────────────────────────────────
#  START BOTH THREADS
# ─────────────────────────────────────────

receive_thread = threading.Thread(target=receive_messages)
receive_thread.daemon = True
receive_thread.start()

send_messages()