import socket      # ДОДАНО: потрібно для підключення до сервера
import threading   # ДОДАНО: потрібно, щоб слухати сервер у фоні
from datetime import datetime
from customtkinter import *

# ================== ПІДКЛЮЧЕННЯ ДО СЕРВЕРА (код з уроку) ==================
# тут потрібно ввести дані з ngrok
SERVER_HOST = "6.tcp.eu.ngrok.io"
SERVER_PORT = 29457

sock = socket.socket()

def show_text(text):
    # ЗМІНЕНО: раніше тут був простий вивід тексту в chat_box.
    # Тепер розбираємо, хто написав: сервер надсилає рядки «Ім'я: текст».
    # Якщо ім'я твоє — повідомлення твоє (справа), інакше — чуже (зліва).
    # add_message — це функція, яка малює повідомлення у ТВОЄМУ дизайні.
    my_nick = nick_entry.get().strip() or "Гість"
    for line in text.split("\n"):            # інколи сервер присилає кілька рядків разом
        if line.startswith(my_nick + ": "):
            nick_entry.after(0, add_message, my_nick, line[len(my_nick) + 2:], True)
        elif ": " in line:
            author, message = line.split(": ", 1)
            nick_entry.after(0, add_message, author, message, False)
        elif line:
            nick_entry.after(0, add_message, "Сервер", line, False)


def listen_server():
    while True:
        data = sock.recv(1024)
        if not data:
            show_text("З'єднання закрито")
            break
        show_text(data.decode().strip())


def connect():
    try:
        sock.connect((SERVER_HOST, SERVER_PORT))
    except:
        show_text("Не вдалося підключитись. Перевір адресу і порт!")
        return
    nick = nick_entry.get().strip() or "Гість"
    sock.send((nick + "\n").encode())
    nick_entry.configure(state="disabled")
    connect_button.configure(state="disabled")
    threading.Thread(target=listen_server, daemon=True).start()

def send_message(event=None):
    text = message_entry.get().strip()
    if text:
        sock.send((text + "\n").encode())   # ВИПРАВЛЕНО: було .encode("") — програма падала
        message_entry.delete(0, "end")
# ===========================================================================

APP_TITTLE = 'BYTE TERMINAL'
WINDOW_SIZE = '500x500'
FONT_FAMILY = 'Consolas'
FONT_SIZE = 14
PROMPT = '>'

BOT_NAME = 'BYTE SYSTEM'
BOT_ENABLED = True

# ВИПРАВЛЕНО: кольори мають бути в дужках (текст, фон, чужі повідомлення),
# бо apply_palette бере з палітри одразу три кольори
PALETTES = [('#007BA7', '#1D1F2A', '#6495ED')]


class MainWindow(CTk):
    def __init__(self):
        super().__init__()
        self.title("BYTE_TERMINAL")   # ВИПРАВЛЕНО: було self.tittle — такої команди немає
        self.geometry("500x500")
        self.minsize(500, 460)

        self.username = 'USER'
        self.palette_index = 0

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.build_top_bar()
        self.build_log()
        self.build_input_bar()

        self.apply_palette()
        self.print_line(BOT_NAME, 'Connection Accepted...', mine=False)
        self.print_line(BOT_NAME, 'Write a message and press Enter.', mine=False)

    # ВИПРАВЛЕНО: усі функції нижче були зсунуті вправо (опинились всередині __init__),
    # тому програма їх не бачила. Тепер вони на своєму місці — на одному рівні з __init__.
    def build_top_bar(self):
        self.top = CTkFrame(self, height=44, corner_radius=0)
        self.top.grid(row=0, column=0, sticky='ew')   # ВИПРАВЛЕНО: було 'EW BROTHER EW!!!' 😄 — Python розуміє лише 'ew'

        self.tittle_label = CTkLabel(self.top, text=f'[ {APP_TITTLE}', font=(FONT_FAMILY, 16, 'bold'))
        self.tittle_label.pack(side='left', padx=12, pady=8)

        # ВИПРАВЛЕНО: corner_radious → corner_radius, не вистачало дужки ) після 'bold'
        # і далі стояло self.btn_clear.pack, хоча кнопка називається btn_color.
        # (кнопка називається Blue, але очищає чат — можеш перейменувати)
        self.btn_color = CTkButton(self.top, text ='Blue', width=70, height=28, corner_radius=0,border_width=2, font=(FONT_FAMILY, 12, 'bold'), command=self.clear_log)
        self.btn_color.pack(side='right', padx=4)

        # ДОДАНО: кнопка CONNECT і поле для імені — щоб підключитися до сервера
        self.connect_button = CTkButton(self.top, text='CONNECT', width=80, height=28, corner_radius=0,
                                        border_width=2, font=(FONT_FAMILY, 12, 'bold'), command=connect)
        self.connect_button.pack(side='right', padx=4)
        self.nick_entry = CTkEntry(self.top, height=28, corner_radius=0, border_width=2,
                                   font=(FONT_FAMILY, FONT_SIZE), placeholder_text='your name')
        self.nick_entry.pack(side='right', padx=4, fill='x', expand=True)

    def build_log(self):
            self.log = CTkTextbox(self, corner_radius=0, border_width=2, wrap='word',
                                  font=(FONT_FAMILY, FONT_SIZE), state='disabled')
            self.log.grid(row=1, column=0, sticky='nsew', padx=8, pady=8)
            self.log.tag_config('me', justify='right')   # ДОДАНО: мої повідомлення — справа
    def print_line(self, author, text, mine=True):
        time = datetime.now() .strftime('%H:%M')
        tag = 'me' if mine else 'other'
        self.log.configure(state='normal')
        self.log.insert('end', f'[{time}] {author}: {text}\n', tag)
        self.log.configure(state='disabled')
        self.log.see('end')

    def clear_log(self):
        self.log.configure(state='normal')
        self.log.delete('1.0', 'end')
        self.log.configure(state='disabled')

    def build_input_bar(self):
        self.bottom = CTkFrame(self, height=50, corner_radius=0)
        self.bottom.grid(row=2, column=0, sticky='ew')   # ВИПРАВЛЕНО: було 'EEEEWWWW!!!!'
        self.bottom.grid_columnconfigure(1, weight=1)

        self.prompt_label = CTkLabel(self.bottom, text=PROMPT, font=(FONT_FAMILY, 18, 'bold'))
        self.prompt_label.grid(row=0, column=0, padx=(12, 0), pady=10)   # ВИПРАВЛЕНО: було roq=0

        self.message_input = CTkEntry(self.bottom, height=34, corner_radius=0, border_width=2, font=(FONT_FAMILY, FONT_SIZE), placeholder_text='Write here...')
        self.message_input.grid(row=0, column=1, sticky='ew', padx=8, pady=10)   # ДОДАНО: без цього поле не з'являлось у вікні
        self.message_input.bind('<Return>', lambda e:   # ВИПРАВЛЕНО: було '' — тепер спрацьовує на Enter
                                self.send_message())
        self.send_button = CTkButton(self.bottom, text='SEND', width=70, height=34, corner_radius=0, border_width=2, font=(FONT_FAMILY, 12, 'bold'), command=self.send_message)
        self.send_button.grid(row=0, column=2, padx=(0, 12), pady=10)

    def send_message(self):
        text = self.message_input.get() .strip()
        if not text:
            return
        # ЗМІНЕНО: тепер повідомлення летить на сервер (функція send_message з уроку).
        # Сервер розсилає його всім, і тобі теж, — тоді воно з'явиться справа.
        send_message()
        # БУЛО (показ свого повідомлення одразу і відповідь бота):
        # self.print_line(self.username, text, mine=True)
        # self.message_input.delete(0, 'end')
        # if BOT_ENABLED:
        #     self.after(600, lambda: self.print_line(BOT_NAME, f'get: {text}', mine=False))

    def next_palette(self):
        self.palette_index = (self.palette_index + 1) % len(PALETTES)
        self.apply_palette()
    def apply_palette(self):
        fg, bg, dim = PALETTES[self.palette_index]

        self.configure(fg_color=bg)
        for frame in (self.top, self.bottom):
            frame.configure(fg_color=bg)
        for label in (self.tittle_label, self.prompt_label):
            label.configure(text_color=fg)
        self.log.configure(fg_color=bg, text_color=fg, border_color=fg)   # ВИПРАВЛЕНО: прибрано hover_color — у поля тексту його немає
        self.log.tag_config('me', foreground=dim)   # ДОДАНО: мої повідомлення іншим кольором


# ВИПРАВЛЕНО: ці рядки теж були зсунуті всередину функції, тому вікно не запускалось
set_appearance_mode('dark')
win = MainWindow()

# ДОДАНО: «місток» — кажемо коду з уроку, як називаються елементи у твоєму вікні
nick_entry = win.nick_entry          # поле з ім'ям
connect_button = win.connect_button  # кнопка CONNECT
message_entry = win.message_input    # поле для повідомлення
add_message = win.print_line         # функція, що пише рядок у чат

win.mainloop()
