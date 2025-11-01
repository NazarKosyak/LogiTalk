import socket
import threading
from customtkinter import *
from datetime import datetime

set_appearance_mode("dark")
set_default_color_theme("green")

class MainWindow(CTk):
    def __init__(self):
        super().__init__()

        self.title("LogiTalk")
        self.geometry("780x520")
        self.minsize(680, 420)


        self.top_frame = CTkFrame(self, height=46, corner_radius=0, fg_color=("#f3f3f3", "#1f2125"))
        self.top_frame.pack(fill="x")
        self.top_frame.pack_propagate(False)

        self.conn_label = CTkLabel(self.top_frame, text="Відключено", text_color="#b23b3b")
        self.conn_label.pack(side="right", padx=12)



        self.menu_btn = CTkButton(
            self.top_frame, text="≡ Меню", command=self.toggle_menu, width=84,
            fg_color=("#e6e6e6", "#2a2d32"), hover_color=("#dcdcdc", "#33363b"),
            text_color=("#111", "#e8e8e8")
        )
        self.menu_btn.pack(side="left", padx=14, pady=8)

        CTkLabel(
            self.top_frame, text="LogiTalk", font=("Inter", 16, "bold"),
            text_color=("#111", "#e8e8e8")
        ).pack(side="left", padx=6)

        self.content_frame = CTkFrame(self, corner_radius=0, fg_color=("#ffffff", "#0f1115"))
        self.content_frame.pack(fill="both", expand=True)

        self.is_menu_open = False
        self.menu_width = 0
        self.menu_frame = CTkFrame(self, width=0, height=400, corner_radius=0, fg_color=("#f8f8f8", "#171a1f"))
        self.menu_frame.place(x=0, y=46)
        self.menu_frame.pack_propagate(False)

        CTkLabel(self.menu_frame, text="Профіль", font=("Inter", 14, "bold")).pack(padx=14, pady=(16, 8), anchor="w")
        CTkLabel(self.menu_frame, text="Ваше імʼя:").pack(padx=14, pady=(0, 6), anchor="w")
        self.name_input = CTkEntry(self.menu_frame, placeholder_text="Введіть ваше ім'я...")
        self.name_input.pack(padx=14, fill="x")

        self.connect_btn = CTkButton(self.menu_frame, text="🔌 Підключитись", command=self.connect_server)
        self.connect_btn.pack(padx=14, pady=16, fill="x")

        self.text_box = CTkTextbox(
            self.content_frame, font=("Consolas", 13),
            wrap="word",
            fg_color=("#fcfcfc", "#14161b"), text_color=("#101214", "#e7e9ee"),
            border_width=1, border_color=("#e3e3e3", "#262a31"), corner_radius=10
        )
        self.text_box.pack(padx=18, pady=(14, 0), fill="both", expand=True)
        self.text_box.configure(state="disabled")

        self.input_frame = CTkFrame(self.content_frame, fg_color="transparent")
        self.input_frame.pack(fill="x", pady=12)
        self.input_frame.pack_propagate(False)
        self.input_frame.configure(height=56)

        self.input_box = CTkEntry(
            self.input_frame, placeholder_text="Введіть повідомлення...",
            height=42
        )
        self.input_box.pack(fill="x", padx=(18, 10), side="left", expand=True)

        self.btn = CTkButton(
            self.input_frame, text="Надіслати",
            width=96, height=42, command=self.send_message
        )
        self.btn.pack(side="right", padx=18)

        # --- Стан мережі ---
        self.username = "Гість"
        self.sock = None
        self.is_connected = False

    # --- Меню ---
    def toggle_menu(self):
        if self.is_menu_open:
            self.close_menu()
        else:
            self.open_menu()

    def open_menu(self):
        if self.menu_width < 220:
            self.menu_width += 20
            self.menu_frame.configure(width=self.menu_width)
            self.content_frame.pack_configure(padx=(self.menu_width, 0))
            self.after(10, self.open_menu)
        else:
            self.is_menu_open = True

    def close_menu(self):
        if self.menu_width > 0:
            self.menu_width -= 20
            self.menu_frame.configure(width=self.menu_width)
            self.content_frame.pack_configure(padx=(self.menu_width, 0))
            self.after(10, self.close_menu)
        else:
            self.is_menu_open = False

    def connect_server(self):
        username = self.name_input.get()
        self.username = username

        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        self.sock.connect(('127.0.0.1', 9090))
        self.is_connected = True

        self.add_message(f"Ви приєднались як {self.username}")

        threading.Thread(target=self.receive_message, daemon=True).start()


    def send_message(self):

        if not self.is_connected:
            self.add_message("Ви не підключені")
            return

        msg = self.input_box.get()

        self.sock.sendall(f"{self.username}@{msg}\n".encode())

        self.add_message(f"Ви: {msg}")

        self.input_box.delete(0, END)



    def receive_message(self):
        buffer = ""

        while self.is_connected:
            data = self.sock.recv(1024)

            if not data:
                break
            buffer += data.decode()

            parts = buffer.split("@", 2)
            author, msg = parts
            if author != self.username:
                self.add_message(f"{author}: {msg}")


    def add_message(self, text):
        self.text_box.configure(state="normal")
        self.text_box.insert(END, f"{text}\n")
        self.text_box.configure(state="disable")



main_window = MainWindow()
main_window.mainloop()