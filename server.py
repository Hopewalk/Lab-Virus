import socket
import pyaudio
import wave

# ตั้งค่า
HOST = "0.0.0.0"
PORT = 5000
CHUNK = 1024

# เปิดไฟล์เพลง (.wav)
filename = "song.wav"  # ใช้ไฟล์ .wav จะง่ายที่สุด
wf = wave.open(filename, "rb")

# เตรียม socket
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.bind((HOST, PORT))
s.listen(1)
print(f"[+] Waiting for connection on port {PORT}...")

conn, addr = s.accept()
print(f"[+] Client connected from {addr}")

# ส่งข้อมูลเสียงทีละ chunk
data = wf.readframes(CHUNK)
while data:
    conn.sendall(data)
    data = wf.readframes(CHUNK)

print("[+] Streaming complete.")
wf.close()
conn.close()
s.close()
