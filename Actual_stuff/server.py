import socket
import threading


HOST = "127.0.0.1"
PORT = 5000

clients = set()
clients_lock = threading.Lock()

def handle_client(conn: socket.socket, addr) -> None:
    user = ""
    buffer = b""

    with clients_lock:
        clients.add(conn)
        #print(clients)

    with conn:
        while True:
            try:
                chunk = conn.recv(1024)
            except OSError as exc:
                print(f"[{addr}] disconnect error: {exc}")
                with clients_lock:
                    clients.discard(conn)
                return

            if not chunk:
                print(f"[{addr}] EOF ({user or 'anon'})")
                with clients_lock:
                    clients.discard(conn)
                return

            buffer += chunk
            *lines, buffer = buffer.split(b"\n")

            for raw_line in lines:
                message = raw_line.decode("utf-8", errors="replace")

                if message.startswith("[USER]"):
                    user = message.removeprefix("[USER]")
                    print(f"[{addr}] user created: {user}")
                    continue

                if message == "/END":
                    conn.sendall(b"CONNECTION CLOSED\n")
                    print(f"[{addr}] {user or 'anon'} disconnected")

                    with clients_lock:
                        recipients = [client for client in clients if client != conn]
                    for r in recipients:
                        r.sendall((f"{user} disconnected\n").encode())
                    break

                print(f"{user}: {message}")
                with clients_lock:
                    recipients = [client for client in clients if client != conn]
                for r in recipients:
                    r.sendall((f"{user}: {message}\n").encode())
                try:
                    pass
                    #conn.sendall(f"RECIVED {message}\n".encode("utf-8"))
                except OSError as exc:
                    print(f"[{addr}] send error: {exc}")
                    with clients_lock:
                        clients.discard(conn)
                    return


def main() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        print(f"server listening on {HOST}:{PORT}")

        while True:
            conn, addr = server.accept()
            print(f"connected: {addr}")

            t = threading.Thread(target=handle_client,args=(conn, addr))
            t.start()


if __name__ == "__main__":
    main()