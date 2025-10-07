import socket
import pyaudio

# ตั้งค่า
SERVER_IP = input("Enter server IP: ")
PORT = 5000
CHUNK = 1024

# เตรียม PyAudio สำหรับเล่นเสียง
p = pyaudio.PyAudio()
stream = p.open(format=p.get_format_from_width(2), channels=2, rate=44100, output=True)

# สร้าง socket
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect((SERVER_IP, PORT))
print("[+] Connected! Playing stream...")

# รับข้อมูลและเล่น
while True:
    data = s.recv(CHUNK)
    if not data:
        break
    stream.write(data)

print("[+] Stream ended.")
stream.stop_stream()
stream.close()
p.terminate()
s.close()
