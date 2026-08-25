import socket, threading, json, tkinter as tk
from tkinter import messagebox, simpledialog

HOST, PORT = "127.0.0.1", 5000

EMOJI = {
    ":smile:":"😄", ":laugh:":"😂", ":love:":"❤️",
    ":sad:":"😢", ":angry:":"😡", ":cool:":"😎",
    ":thumbsup:":"👍", ":fire:":"🔥", ":rocket:":"🚀",
    ":python:":"🐍", ":party:":"🎉", ":wave:":"👋"
}


def emojis(text):
    for a, b in EMOJI.items():
        text = text.replace(a, b)
    return text


class Chat:

    def __init__(self, root):
        self.root = root
        self.root.title("Python Chat")
        self.root.geometry("900x600")
        self.sock = socket.socket()
        self.sock.connect((HOST, PORT))
        self.user = ""
        self.room = "General"
        self.rooms = ["General", "Python", "Projects", "Random"]
        self.login_ui()

        threading.Thread(
            target=self.receive,
            daemon=True
        ).start()

    def send(self, data):
        try:
            self.sock.sendall(
                (json.dumps(data) + "\n").encode()
            )
        except:
            pass

    # ---------------- LOGIN ----------------

    def login_ui(self):
        self.clear()

        tk.Label(
            self.root,
            text="💬 PYTHON CHAT",
            font=("Arial", 26, "bold")
        ).pack(pady=40)

        self.u = tk.Entry(self.root, font=("Arial", 14))
        self.u.pack(pady=10)
        self.u.insert(0, "Username")

        self.p = tk.Entry(
            self.root,
            font=("Arial", 14),
            show="*"
        )
        self.p.pack(pady=10)

        tk.Button(
            self.root,
            text="LOGIN",
            width=20,
            command=self.login
        ).pack(pady=10)

        tk.Button(
            self.root,
            text="REGISTER",
            width=20,
            command=self.register
        ).pack()

    def login(self):
        self.send({
            "type":"login",
            "username":self.u.get(),
            "password":self.p.get()
        })

    def register(self):
        self.send({
            "type":"register",
            "username":self.u.get(),
            "password":self.p.get()
        })

    # ---------------- CHAT UI ----------------

    def chat_ui(self):
        self.clear()

        self.root.title(
            f"💬 Python Chat - {self.user}"
        )

        left = tk.Frame(
            self.root,
            width=180,
            bg="#172033"
        )
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        tk.Label(
            left,
            text="CHAT ROOMS",
            bg="#172033",
            fg="white",
            font=("Arial", 11, "bold")
        ).pack(pady=15)

        self.room_list = tk.Listbox(
            left,
            bg="#172033",
            fg="white",
            selectbackground="#2563eb"
        )
        self.room_list.pack(
            fill="both",
            expand=True,
            padx=10
        )

        for r in self.rooms:
            self.room_list.insert("end", "# " + r)

        self.room_list.bind(
            "<Double-Button-1>",
            self.join_room
        )

        tk.Button(
            left,
            text="+ Create Room",
            command=self.create_room
        ).pack(
            fill="x",
            padx=10,
            pady=10
        )

        right = tk.Frame(
            self.root,
            bg="#0f172a"
        )
        right.pack(
            side="left",
            fill="both",
            expand=True
        )

        self.title = tk.Label(
            right,
            text="# General",
            bg="#0f172a",
            fg="white",
            font=("Arial", 18, "bold")
        )
        self.title.pack(
            anchor="w",
            padx=15,
            pady=15
        )

        self.chat = tk.Text(
            right,
            bg="#1e293b",
            fg="white",
            font=("Arial", 11),
            state="disabled"
        )
        self.chat.pack(
            fill="both",
            expand=True,
            padx=15
        )

        bottom = tk.Frame(
            right,
            bg="#0f172a"
        )
        bottom.pack(
            fill="x",
            padx=15,
            pady=15
        )

        self.entry = tk.Entry(
            bottom,
            bg="#243247",
            fg="white",
            insertbackground="white",
            font=("Arial", 12)
        )
        self.entry.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=10
        )
        self.entry.bind(
            "<Return>",
            self.message
        )

        tk.Button(
            bottom,
            text="😊",
            command=self.emoji_menu
        ).pack(side="left", padx=5)

        tk.Button(
            bottom,
            text="SEND ➤",
            command=self.message
        ).pack(side="right", ipadx=15, ipady=8)

    # ---------------- MESSAGES ----------------

    def message(self, event=None):
        msg = self.entry.get().strip()

        if msg:
            self.send({
                "type":"message",
                "message":msg
            })
            self.entry.delete(0, "end")

    def show(self, text):
        self.chat.config(state="normal")
        self.chat.insert("end", text + "\n")
        self.chat.config(state="disabled")
        self.chat.see("end")

    def clear_chat(self):
        self.chat.config(state="normal")
        self.chat.delete("1.0", "end")
        self.chat.config(state="disabled")

    # ---------------- ROOMS ----------------

    def join_room(self, event=None):
        i = self.room_list.curselection()

        if i:
            room = self.rooms[i[0]]
            self.send({
                "type":"room",
                "room":room
            })

    def create_room(self):
        room = simpledialog.askstring(
            "New Room",
            "Enter room name:"
        )

        if room:
            self.send({
                "type":"room",
                "room":room
            })

    # ---------------- EMOJI ----------------

    def emoji_menu(self):
        w = tk.Toplevel(self.root)
        w.title("Emoji")

        for i, e in enumerate(EMOJI.values()):
            tk.Button(
                w,
                text=e,
                font=("Arial", 16),
                command=lambda x=e: self.add_emoji(x, w)
            ).grid(
                row=i//6,
                column=i%6,
                padx=5,
                pady=5
            )

    def add_emoji(self, emoji, window):
        self.entry.insert("end", emoji)
        window.destroy()
        self.entry.focus()

    # ---------------- RECEIVE ----------------

    def receive(self):
        buffer = ""

        while True:
            try:
                data = self.sock.recv(4096).decode()

                if not data:
                    break

                buffer += data

                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)

                    if line:
                        self.handle(json.loads(line))

            except:
                break

    def handle(self, x):
        typ = x.get("type")

        if typ == "login":
            if x["ok"]:
                self.user = x["user"]
                self.rooms = x["rooms"]
                self.root.after(0, self.chat_ui)
            else:
                messagebox.showerror(
                    "Login",
                    x["msg"]
                )

        elif typ == "result":
            if x["action"] == "register":
                messagebox.showinfo(
                    "Register",
                    x["msg"]
                ) if x["ok"] else messagebox.showerror(
                    "Register",
                    x["msg"]
                )

        elif typ == "message":
            self.root.after(
                0,
                lambda: self.show(
                    f'[{x["time"]}] {x["username"]}: '
                    f'{emojis(x["message"])}'
                )
            )

        elif typ == "system":
            self.root.after(
                0,
                lambda: self.show(
                    "• " + x["msg"]
                )
            )

        elif typ == "history":
            self.room = x["room"]

            def load():
                self.title.config(
                    text="# " + self.room
                )
                self.clear_chat()

                for m in x["messages"]:
                    self.show(
                        f'[{m["time"]}] '
                        f'{m["username"]}: '
                        f'{emojis(m["message"])}'
                    )

            self.root.after(0, load)

        elif typ == "users":
            pass

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()


root = tk.Tk()
app = Chat(root)
root.mainloop()