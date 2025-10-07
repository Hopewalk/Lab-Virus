import socket
import os

HOST = "0.0.0.0"
PORT = 9000

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(1)
print(f"[+] Waiting for agent connection on port {PORT}...")
conn, addr = server.accept()
print(f"[+] Agent connected from {addr}")

while True:
    cmd = input("controller> ").strip()
    if not cmd:
        continue

    conn.send(cmd.encode())

    if cmd.lower() == "exit":
        print(conn.recv(1024).decode())
        break

    elif cmd.lower() == "send_script":
        path = input("Enter path of script to send: ").strip()
        if not os.path.exists(path):
            print("File not found!")
            continue

        filesize = os.path.getsize(path)
        conn.send(str(filesize).encode())
        ack = conn.recv(2)  # OK

        with open(path, "rb") as f:
            conn.sendall(f.read())

        # รอผลลัพธ์กลับ
        data = conn.recv(4096).decode()
        print(f"[+] Script executed. Result:\n{data}")

    elif cmd.lower() == "screenshot":
        filesize = int(conn.recv(1024).decode())
        conn.send(b"OK")
        data = b""
        received = 0
        while received < filesize:
            chunk = conn.recv(4096)
            if not chunk:
                break
            data += chunk
            received += len(chunk)
        i = 1
        while os.path.exists(f"received_{i}.png"):
            i += 1
        filename = f"received_{i}.png"
        with open(filename, "wb") as f:
            f.write(data)
        print(f"[+] Screenshot saved as {filename}")

    else:
        data = conn.recv(4096).decode()
        print(data)

conn.close()
