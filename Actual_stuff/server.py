import socket
import threading


HOST = "127.0.0.1"
PORT = 5000

def handle_client(conn: socket.socket, addr) -> None:
    user = ""
    buffer = b""

    with conn:
        while True:
            try:
                chunk = conn.recv(1024)
            except OSError as exc:
                print(f"[{addr}] disconnect error: {exc}")
                return

            if not chunk:
                print(f"[{addr}] EOF ({user or 'anon'})")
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
                    try:
                        conn.sendall(b"CONNECTION CLOSED\n")
                    except OSError:
                        pass
                    print(f"[{addr}] {user or 'anon'} requested /END; waiting for EOF")
                    continue

                print(f"{user}: {message}")
                try:
                    conn.sendall(f"RECIVED {message}\n".encode("utf-8"))
                except OSError as exc:
                    print(f"[{addr}] send error: {exc}")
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