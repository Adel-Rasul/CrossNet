from prompt_toolkit import PromptSession
from prompt_toolkit.patch_stdout import patch_stdout
import socket
import threading

HOST = "127.0.0.1"
PORT = 5000

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
    client.connect((HOST, PORT))

    USER = input("Enter username: ")
    print("===== Begin Typing =====\n")
    client.sendall(("[USER]"+ USER + '\n').encode())
    session = PromptSession()

    def send_messages(client):
        while True:
            message = session.prompt(f"{USER}: ")
            client.sendall((message+'\n').encode())
            if message == "/END":
                break

    def recive_messages(client):
        reply_buffer = b""

        while True:
            data = client.recv(1024)

            if not data:
                break
            reply_buffer += data

            while b"\n" in reply_buffer:
                reply, reply_buffer = reply_buffer.split(b"\n",1)
                print(reply.decode())

    s_thread = threading.Thread(target=send_messages, args=(client,))
    r_thread = threading.Thread(target=recive_messages, args=(client,))

    with patch_stdout():
        s_thread.start()
        r_thread.start()

        s_thread.join()
        client.shutdown(socket.SHUT_WR)
        r_thread.join() 