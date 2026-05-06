# ============================================================
#  SECURE CHAT APPLICATION — SERVER SIDE
#  Features: AES Encryption + Password Protection
#  Tech: Python | socket | threading | cryptography
# ============================================================

import socket
import threading
from cryptography.fernet import Fernet

# ─────────────────────────────────────────
#  SECURITY CONFIGURATION
# ─────────────────────────────────────────

# This key is used to encrypt/decrypt ALL messages
# Both server and client must have the SAME key
# Generate once with: Fernet.generate_key()
KEY = b'7l91Tda5kCmoFDvCSPJmnhirYJSE89y0_ReN_mCcpT4=' # Example key

# Password required to join the chat
CHAT_PASSWORD = "yuvraj123"

# Fernet is a symmetric encryption system (AES under the hood)
cipher = Fernet(KEY)

# ─────────────────────────────────────────
#  SERVER CONFIGURATION
# ─────────────────────────────────────────

HOST = '192.168.31.94'
PORT = 55555

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(5)
print(f"[SERVER STARTED] Listening on {HOST}:{PORT} ...")
print(f"[SECURITY] AES Encryption: ON | Password Protection: ON")

clients = []
nicknames = []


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
#  BROADCAST TO ALL CLIENTS
# ─────────────────────────────────────────

def broadcast(message):
    """Send encrypted message to every connected client"""
    encrypted = encrypt(message)
    for client in clients:
        client.send(encrypted)


# ─────────────────────────────────────────
#  HANDLE A SINGLE CLIENT
# ─────────────────────────────────────────

def handle_client(client):
    while True:
        try:
            # Receive encrypted message from client
            encrypted_msg = client.recv(1024)

            # Decrypt it
            message = decrypt(encrypted_msg)

            # Broadcast decrypted message to everyone
            broadcast(message)

        except:
            index = clients.index(client)
            clients.remove(client)
            client.close()
            nickname = nicknames[index]
            nicknames.remove(nickname)
            broadcast(f"{nickname} has left the chat!")
            print(f"[DISCONNECTED] {nickname} left.")
            break


# ─────────────────────────────────────────
#  ACCEPT NEW CONNECTIONS
# ─────────────────────────────────────────

def receive_connections():
    while True:
        client, address = server.accept()
        print(f"[NEW CONNECTION] {str(address)}")

        # ── Step 1: Ask for password ──
        client.send("PASS".encode('utf-8'))
        password = client.recv(1024).decode('utf-8')

        # ── Step 2: Verify password ──
        if password != CHAT_PASSWORD:
            # Wrong password — reject and disconnect
            client.send("WRONG_PASSWORD".encode('utf-8'))
            print(f"[REJECTED] Wrong password from {str(address)}")
            client.close()
            continue   # Go back and wait for next connection

        # ── Step 3: Password correct — ask for nickname ──
        client.send("NICK".encode('utf-8'))
        nickname = client.recv(1024).decode('utf-8')

        nicknames.append(nickname)
        clients.append(client)

        print(f"[JOINED] {nickname} authenticated and joined.")
        broadcast(f"{nickname} joined the chat!")
        client.send(encrypt("Connected to the Secure Server!"))

        # Spawn a thread for this client
        thread = threading.Thread(target=handle_client, args=(client,))
        thread.daemon = True
        thread.start()


# ─────────────────────────────────────────
#  START
# ─────────────────────────────────────────

receive_connections()