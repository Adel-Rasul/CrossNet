import socket

HOST = "127.0.0.1"
PORT = 5000

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
    client.connect((HOST, PORT))

    USER = input("Enter username: ")
    client.sendall(("[USER]"+ USER + '\n').encode())
    reply_buffer = b""

    while True:
        message = input("Enter a message to send to server: ")
        client.sendall((message+'\n').encode())

        while b"\n" not in reply_buffer:
            data = client.recv(1024)
            
            if not data:
                break
            reply_buffer += data

        if b"\n" not in reply_buffer:
            break
        replies = reply_buffer.split(b"\n")
        reply_buffer = replies[-1]

        reply = replies[0].decode()
        print(reply)

        if message == "/END":
            break