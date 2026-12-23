import socket

HOST = "127.0.0.1"
PORT = 5000

with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as server:
    server.bind((HOST, PORT))
    server.listen()
    print(f"server listening on {HOST}:{PORT}")

    conn, addr = server.accept()
    print("============ CONNECTED ============")
    with conn:
        buffer = b""
        connected = True
        USER = (conn.recv(1024)).decode()

        while connected:
            buffer += conn.recv(1024)
            messages = buffer.split(b"\n")

            messages_copy = messages[:]
            #print(messages_copy)
            #print(buffer)
            for m in range(len(messages)-1):
                message = messages_copy.pop(0)
                message = message.decode()
                #print(message, "POPPED")
                if message == "/END":
                    conn.sendall(b"CONNECTION CLOSED\n")
                    connected = False
                    break
                print(f"{USER}: {message}")
            if not connected:
                break

            buffer = messages_copy[-1]
            #print(messages_copy)
            #print(buffer)
            '''if current_message == "END":
                conn.sendall(b"CONNECTION CLOSED")
                break'''

            #print(f"{USER}: {message}")
            #print(f"Buffer: {buffer}")
            #print(f"Messages: {messages}")
            conn.sendall(b"RECIVED\n")
