
import socket
import threading
import json
import random
import time

HOST = "0.0.0.0"
PORT = 9000

# Reel symbols and a simple payout table
REELS = [
    ["🍒","🍋","🔔","7","⭐","🍉"],
    ["🍒","🍋","🔔","7","⭐","🍉"],
    ["🍒","🍋","🔔","7","⭐","🍉"]
]

PAYOUT_TABLE = {
    ("7","7","7"): 100,
    ("⭐","⭐","⭐"): 50,
    ("🔔","🔔","🔔"): 20,
    ("🍒","🍒","🍒"): 10,
    ("🍋","🍋","🍋"): 5,
    ("🍉","🍉","🍉"): 3,
    # two of same center symbol small payout (example)
}

# Simple mapping for two-in-row center symbol payout (not exhaustive)
TWO_CENTER_PAYOUT = {
    "7": 10,
    "⭐": 5,
    "🔔": 3,
    "🍒": 2
}

# Server-side "database" of clients: client_id -> balance
clients_lock = threading.Lock()
clients_db = {}

def compute_payout(result):
    # result: tuple of 3 symbols
    if tuple(result) in PAYOUT_TABLE:
        return PAYOUT_TABLE[tuple(result)]
    # check middle two (reel1 center and reel2 center) or any two equal:
    if result[0] == result[1] == result[2]:
        return PAYOUT_TABLE.get(tuple(result), 0)
    # check two center (here treat as result[0] & result[1], but it's illustrative)
    # we'll give small payout for any two equal symbols
    counts = {}
    for s in result:
        counts[s] = counts.get(s, 0) + 1
    for s, c in counts.items():
        if c == 2:
            return TWO_CENTER_PAYOUT.get(s, 1)
    return 0

def handle_client(conn, addr):
    conn_file = conn.makefile(mode="rw", buffering=1, encoding="utf-8")
    client_id = None
    try:
        # Expect first message to be a "HELLO" with client_id (or server will assign)
        line = conn_file.readline()
        if not line:
            return
        try:
            msg = json.loads(line.strip())
        except Exception:
            conn_file.write(json.dumps({"error":"bad_json"}) + "\n")
            return
        if msg.get("cmd") == "HELLO" and "client_id" in msg:
            client_id = msg["client_id"]
        else:
            # assign random id
            client_id = f"guest-{random.randint(1000,9999)}"

        with clients_lock:
            if client_id not in clients_db:
                clients_db[client_id] = 100  # starting virtual balance

        conn_file.write(json.dumps({"status":"OK","client_id":client_id,"balance":clients_db[client_id]}) + "\n")

        # Main loop
        for raw in conn_file:
            try:
                req = json.loads(raw.strip())
            except Exception:
                conn_file.write(json.dumps({"error":"bad_json"}) + "\n")
                continue

            cmd = req.get("cmd","").upper()
            if cmd == "BALANCE":
                with clients_lock:
                    bal = clients_db.get(client_id,0)
                conn_file.write(json.dumps({"cmd":"BALANCE","balance":bal}) + "\n")

            elif cmd == "SPIN":
                bet = int(req.get("bet",1))
                with clients_lock:
                    if clients_db.get(client_id,0) < bet:
                        conn_file.write(json.dumps({"cmd":"SPIN","error":"insufficient_funds"}) + "\n")
                        continue
                    # debit bet
                    clients_db[client_id] -= bet

                # simulate reels
                result = [random.choice(REELS[i]) for i in range(3)]
                payout = compute_payout(result)
                win = payout * bet  # simple: payout multiplier
                if win > 0:
                    with clients_lock:
                        clients_db[client_id] += win

                with clients_lock:
                    newbal = clients_db[client_id]

                # respond with result
                resp = {
                    "cmd":"SPIN",
                    "result": result,
                    "payout_multiplier": payout,
                    "win_amount": win,
                    "balance": newbal
                }
                conn_file.write(json.dumps(resp) + "\n")

            elif cmd == "QUIT":
                conn_file.write(json.dumps({"status":"bye"}) + "\n")
                break
            else:
                conn_file.write(json.dumps({"error":"unknown_cmd","received":req}) + "\n")

    except Exception as e:
        print("Client handler error:", e)
    finally:
        try:
            conn_file.close()
            conn.close()
        except:
            pass
        print("Disconnected:", addr)

def start_server():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind((HOST, PORT))
    s.listen(32)
    print(f"Slot server listening on {HOST}:{PORT}")
    try:
        while True:
            conn, addr = s.accept()
            print("Accepted connection from", addr)
            t = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            t.start()
    finally:
        s.close()

if __name__ == "__main__":
    random.seed()  # non-deterministic by default
    start_server()
