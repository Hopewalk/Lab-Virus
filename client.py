

import socket
import json
import threading
import time
import sys
import random

HOST = "172.30.80.221"
PORT = 9999

def recv_loop(sock):
    buf = sock.makefile(mode="r", encoding="utf-8", buffering=1)
    for line in buf:
        try:
            msg = json.loads(line.strip())
        except:
            print("<< malformed from server:", line)
            continue
        yield msg

def pretty_spin_animation(result):
    # result is list of 3 symbols, show a quick animation
    # simple ASCII spinner effect
    frames = 8
    symbols = ["🍒","🍋","🔔","7","⭐","🍉"]
    for f in range(frames):
        out = []
        for i in range(3):
            if f < frames - 1:
                out.append(random.choice(symbols))
            else:
                out.append(result[i])
        print("\r[" + " | ".join(out) + "]", end="", flush=True)
        time.sleep(0.12)
    print()  # newline

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((HOST, PORT))
    sock_file_w = sock.makefile(mode="w", encoding="utf-8", buffering=1)

    client_id = f"lab-{random.randint(1000,9999)}"
    hello = {"cmd":"HELLO","client_id":client_id}
    sock_file_w.write(json.dumps(hello) + "\n")

    # Prepare receiver generator
    recv_gen = recv_loop(sock)

    # read initial server welcome
    try:
        welcome = next(recv_gen)
    except StopIteration:
        print("Server closed immediately")
        return

    print("Server:", welcome)
    balance = welcome.get("balance",0)

    while True:
        print(f"\nBalance: {balance}  — commands: spin [bet], balance, quit")
        raw = input("> ").strip()
        if raw == "":
            continue
        parts = raw.split()
        cmd = parts[0].lower()
        if cmd == "spin":
            bet = 1
            if len(parts) >= 2:
                try:
                    bet = int(parts[1])
                except:
                    bet = 1
            req = {"cmd":"SPIN","bet":bet}
            sock_file_w.write(json.dumps(req) + "\n")
            # wait server response
            resp = next(recv_gen)
            if resp.get("error"):
                print("Server error:", resp)
            else:
                result = resp.get("result",["?","?","?"])
                pretty_spin_animation(result)
                print("Result:", " | ".join(result))
                pm = resp.get("payout_multiplier",0)
                win = resp.get("win_amount",0)
                balance = resp.get("balance", balance)
                if win > 0:
                    print(f"YOU WON! payout x{pm} -> win {win}")
                else:
                    print("No win.")
        elif cmd == "balance":
            sock_file_w.write(json.dumps({"cmd":"BALANCE"}) + "\n")
            resp = next(recv_gen)
            balance = resp.get("balance", balance)
            print("Balance:", balance)
        elif cmd == "quit":
            sock_file_w.write(json.dumps({"cmd":"QUIT"}) + "\n")
            try:
                bye = next(recv_gen)
                print("Server:", bye)
            except StopIteration:
                pass
            break
        else:
            print("Unknown command")
    sock.close()

if __name__ == "__main__":
    main()
