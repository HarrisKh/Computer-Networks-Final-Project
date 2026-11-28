"""
client.py  –  TCP socket client for port 9000
Connects to a server, sends a message, prints the reply.

Usage:
    python client.py 127.0.0.1          # Test 1 (loopback)
    python client.py <server LAN IP>    # Tests 3 & 4  e.g.  python client.py 192.168.1.5
"""

import socket
import sys

PORT = 9000
MESSAGE = "Hello from client!"


def run_client(server_ip: str) -> None:
    print(f"[client] Connecting to {server_ip}:{PORT} ...")

    try:
        # AF_INET = IPv4   |   SOCK_STREAM = TCP
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(5)                      # don't hang forever
            sock.connect((server_ip, PORT))
            print(f"[client] Connected!")

            sock.sendall(MESSAGE.encode())
            print(f"[client] Sent     : {MESSAGE}")

            reply = sock.recv(1024).decode(errors="replace")
            print(f"[client] Received : {reply}")

    except ConnectionRefusedError:
        print(f"[client] Connection REFUSED – nothing listening on {server_ip}:{PORT}")
        print(f"[client] (Expected result for Test 2)")
    except socket.timeout:
        print(f"[client] TIMED OUT – check firewall rules for port {PORT}")
    except OSError as e:
        print(f"[client] Error: {e}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python client.py <server_ip>")
        print("  e.g. python client.py 127.0.0.1")
        print("  e.g. python client.py 192.168.1.5")
        sys.exit(1)

    run_client(sys.argv[1])
