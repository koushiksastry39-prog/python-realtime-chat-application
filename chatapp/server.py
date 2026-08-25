import socket, threading, json, sqlite3, hashlib, os
from datetime import datetime

HOST, PORT = "0.0.0.0", 5000
clients = {}
lock = threading.Lock()

db = sqlite3.connect("chat.db", check_same_thread=False)
db.execute("CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY,password TEXT)")
db.execute("CREATE TABLE IF NOT EXISTS rooms(name TEXT PRIMARY KEY)")
db.execute("""CREATE TABLE IF NOT EXISTS messages(
    room TEXT, username TEXT, message TEXT, time TEXT)""")

for r in ["General", "Python", "Projects", "Random"]:
    db.execute("INSERT OR IGNORE INTO rooms VALUES(?)", (r,))
db.commit()


def hash_pw(p):
    salt = os.urandom(16)
    h = hashlib.pbkdf2_hmac("sha256", p.encode(), salt, 100000)
    return salt.hex() + ":" + h.hex()


def check_pw(p, stored):
    try:
        s, h = stored.split(":")
        x = hashlib.pbkdf2_hmac("sha256", p.encode(), bytes.fromhex(s), 100000)
        return x.hex() == h
    except:
        return False


def send(c, data):
    try:
        c.sendall((json.dumps(data) + "\n").encode())
    except:
        pass


def broadcast(room, data):
    with lock:
        for c, info in list(clients.items()):
            if info["room"] == room:
                send(c, data)


def users(room):
    with lock:
        return [x["user"] for x in clients.values() if x["room"] == room]


def update_users(room):
    broadcast(room, {"type": "users", "users": users(room)})


def history(room):
    return [
        {"username": u, "message": m, "time": t}
        for u, m, t in db.execute(
            "SELECT username,message,time FROM messages WHERE room=? ORDER BY rowid DESC LIMIT 50",
            (room,))
    ][::-1]


def client(c):
    user = None
    room = "General"
    buf = ""

    try:
        while True:
            data = c.recv(4096)
            if not data:
                break
            buf += data.decode()

            while "\n" in buf:
                line, buf = buf.split("\n", 1)
                if not line:
                    continue

                x = json.loads(line)
                typ = x.get("type")

                if typ == "register":
                    u, p = x["username"].strip(), x["password"]
                    if len(u) < 3 or len(p) < 4:
                        send(c, {"type":"result","action":"register",
                                 "ok":False,"msg":"Username/password too short"})
                    else:
                        try:
                            db.execute("INSERT INTO users VALUES(?,?)",
                                       (u, hash_pw(p)))
                            db.commit()
                            send(c, {"type":"result","action":"register",
                                     "ok":True,"msg":"Registration successful"})
                        except sqlite3.IntegrityError:
                            send(c, {"type":"result","action":"register",
                                     "ok":False,"msg":"Username already exists"})

                elif typ == "login":
                    u, p = x["username"].strip(), x["password"]
                    row = db.execute(
                        "SELECT password FROM users WHERE username=?", (u,)
                    ).fetchone()

                    if row and check_pw(p, row[0]):
                        user = u
                        with lock:
                            clients[c] = {"user": user, "room": room}

                        send(c, {
                            "type":"login",
                            "ok":True,
                            "user":user,
                            "rooms":[r[0] for r in db.execute("SELECT name FROM rooms")]
                        })

                        send(c, {"type":"history","room":room,
                                 "messages":history(room)})
                        update_users(room)
                        broadcast(room, {"type":"system",
                                          "msg":f"{user} joined the chat."})
                    else:
                        send(c, {"type":"login","ok":False,
                                 "msg":"Invalid username or password"})

                elif typ == "message" and user:
                    msg = x["message"].strip()
                    if msg:
                        t = datetime.now().strftime("%H:%M")
                        db.execute("INSERT INTO messages VALUES(?,?,?,?)",
                                   (room, user, msg, t))
                        db.commit()
                        broadcast(room, {
                            "type":"message",
                            "username":user,
                            "message":msg,
                            "time":t
                        })

                elif typ == "room" and user:
                    new = x["room"].strip()
                    exists = db.execute(
                        "SELECT 1 FROM rooms WHERE name=?", (new,)
                    ).fetchone()

                    if not exists:
                        db.execute("INSERT INTO rooms VALUES(?)", (new,))
                        db.commit()

                    old = room
                    room = new
                    clients[c]["room"] = room

                    send(c, {"type":"history","room":room,
                             "messages":history(room)})
                    broadcast(old, {"type":"system",
                                    "msg":f"{user} left the room."})
                    update_users(old)
                    broadcast(room, {"type":"system",
                                     "msg":f"{user} joined the room."})
                    update_users(room)

    except Exception as e:
        print("Client error:", e)

    finally:
        if user:
            with lock:
                clients.pop(c, None)
            broadcast(room, {"type":"system",
                              "msg":f"{user} disconnected."})
            update_users(room)
        c.close()


def main():
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((HOST, PORT))
    s.listen(10)

    print(f"Chat server running on {HOST}:{PORT}")

    while True:
        c, addr = s.accept()
        print("Connected:", addr)
        threading.Thread(target=client, args=(c,), daemon=True).start()


if __name__ == "__main__":
    main()