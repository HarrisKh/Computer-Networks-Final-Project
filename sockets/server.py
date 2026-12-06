"""
server.py  –  TCP socket server on port 9000
Tells each connecting client whether they are LOCAL or REMOTE.

Usage:
    python server.py              # binds to 127.0.0.1  (loopback only – Tests 1 & 2)
    python server.py 0.0.0.0     # binds to all interfaces (LAN reachable – Tests 3 & 4)
"""

import socket
import sys

PORT = 9000


def get_own_lan_ip() -> str:
    """
    Trick: open a UDP socket and 'connect' to a public IP.
    No data is ever actually sent – we just read which local IP the OS chose.
    Returns the machine's LAN IP, or 127.0.0.1 if offline.
    """
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()


def classify(client_ip: str, own_lan_ip: str) -> str:
    """LOCAL if the client is this same machine, REMOTE otherwise."""
    return "LOCAL" if client_ip in {"127.0.0.1", own_lan_ip} else "REMOTE"


def run_server(bind_host: str) -> None:
    own_lan_ip = get_own_lan_ip()
    print(f"[server] My LAN IP  : {own_lan_ip}")
    print(f"[server] Binding to : {bind_host}:{PORT}")
    print(f"[server] (Use Ctrl+C to stop)\n")

    # AF_INET = IPv4   |   SOCK_STREAM = TCP
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)   # avoid "address in use" on restart
        srv.bind((bind_host, PORT))
        srv.listen(5)
        print(f"[server] Listening on {bind_host}:{PORT} – waiting for clients...\n")

        while True:
            # accept() blocks until a client connects.
            # Returns a NEW connected socket + the client's (ip, port).
            conn, (client_ip, client_port) = srv.accept()
            with conn:
                label = classify(client_ip, own_lan_ip)
                print(f"[server] New connection  :  {client_ip}:{client_port}")
                print(f"[server] Verdict         :  {label}")

                data = conn.recv(1024)
                if data:
                    print(f"[server] Message received:  {data.decode(errors='replace')}")

                reply = f"Connected. {label}. Client IP seen: {client_ip}"
                conn.sendall(reply.encode())
                print(f"[server] Replied         :  {reply}\n")


if __name__ == "__main__":
    bind_host = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
    run_server(bind_host)
