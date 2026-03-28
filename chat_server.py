#!/usr/bin/env python3
"""chat_server - TCP chat server & client."""
import argparse, socket, threading, sys, select

def server(host, port):
    clients = []
    lock = threading.Lock()
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((host, port)); srv.listen(5)
    print(f"Chat server on {host}:{port}")
    def handle(c, addr):
        name = c.recv(1024).decode().strip()
        with lock: clients.append((c, name))
        broadcast(f"[{name} joined]", c)
        try:
            while True:
                data = c.recv(4096)
                if not data: break
                broadcast(f"{name}: {data.decode().strip()}", c)
        except: pass
        with lock: clients.remove((c, name))
        broadcast(f"[{name} left]", c)
        c.close()
    def broadcast(msg, sender=None):
        with lock:
            for cl, _ in clients:
                if cl != sender:
                    try: cl.sendall((msg + "\n").encode())
                    except: pass
        print(msg)
    while True:
        c, addr = srv.accept()
        threading.Thread(target=handle, args=(c, addr), daemon=True).start()

def client(host, port, name):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((host, port)); s.sendall((name + "\n").encode())
    def recv():
        while True:
            data = s.recv(4096)
            if not data: break
            print(data.decode(), end="", flush=True)
    threading.Thread(target=recv, daemon=True).start()
    try:
        while True:
            msg = input()
            s.sendall((msg + "\n").encode())
    except (EOFError, KeyboardInterrupt): pass
    s.close()

def main():
    p = argparse.ArgumentParser(description="TCP chat")
    sub = p.add_subparsers(dest="cmd")
    s = sub.add_parser("server"); s.add_argument("-H","--host",default="0.0.0.0"); s.add_argument("-p","--port",type=int,default=9000)
    c = sub.add_parser("client"); c.add_argument("-H","--host",default="localhost"); c.add_argument("-p","--port",type=int,default=9000); c.add_argument("-n","--name",default="anon")
    a = p.parse_args()
    if a.cmd == "server": server(a.host, a.port)
    elif a.cmd == "client": client(a.host, a.port, a.name)
    else: p.print_help()

if __name__ == "__main__": main()
