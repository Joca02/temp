import tkinter as tk
import threading
import time
import math
import socket

HOST = "127.0.0.1"
PORT = 5174

root = tk.Tk()
root.title("Klijent")
root.geometry("800x800")
root.resizable(False, False)

# HEADER

header_frame = tk.Frame(root, width=800, height=70)
header_frame.pack()

header_canvas = tk.Canvas(header_frame, width=800, height=50, bg="white")
header_canvas.pack(side="top")

# scrollbar = tk.Scrollbar(header_frame, orient="horizontal")
# scrollbar.pack(fill="x")

# Povezivanje scrollbara i canvasa
# header_canvas.config(xscrollcommand=scrollbar.set)
# scrollbar.config(command=header_canvas.xview)

# Sinusoida
big_width = 2000
amplitude = 20
freq = 0.02

for x in range(big_width):
    y = 25 + amplitude * math.sin(x * freq)
    header_canvas.create_line(x, y, x + 1, y, fill="red")

header_canvas.config(scrollregion=(0, 0, big_width, 50))

scroll_pos = 0

def animate_scroll():
    global scroll_pos

    scroll_pos += 5  # brzina skrola
    if scroll_pos > big_width - 800:
        scroll_pos = 0

    header_canvas.xview_moveto(scroll_pos / big_width)
    root.after(30, animate_scroll)

animate_scroll()

# BODY

body = tk.Frame(root, width=800, height=700)
body.pack()

commands_frame = tk.Frame(body)
commands_frame.pack(pady=10)

log_box = tk.Text(body, width=95, height=25, font=("Consolas", 11))
log_box.pack()

def log(msg):
    log_box.insert("end", msg + "\n")
    log_box.see("end")

# SLANJE SERVERU

def send_to_server(command):
    try:
        s = socket.socket()
        s.connect((HOST, PORT))
        s.send(command.encode())
        response = s.recv(4096).decode()
        log("SERVER >> " + response)
        s.close()
    except Exception as e:
        log(f"[GREŠKA] {e}")

def create_table():
    send_to_server("CREATE_TABLE")

btn_create = tk.Button(commands_frame, text="Kreiraj tabelu automobili",
                       width=30, command=create_table, bg="lightblue")
btn_create.grid(row=0, column=0, padx=5, pady=5)

# NOVI AUTO

tk.Label(commands_frame, text="Naziv:").grid(row=1, column=0)
entry_naziv = tk.Entry(commands_frame)
entry_naziv.grid(row=1, column=1)

tk.Label(commands_frame, text="Cena:").grid(row=2, column=0)
entry_cena = tk.Entry(commands_frame)
entry_cena.grid(row=2, column=1)

def insert_car():
    naziv = entry_naziv.get()
    cena = entry_cena.get()
    send_to_server(f"INSERT:{naziv}:{cena}")

btn_insert = tk.Button(commands_frame, text="Unesi automobil", width=20,
                       command=insert_car, bg="lightgreen")
btn_insert.grid(row=3, column=1, pady=5)

# CITAJ PO ID ILI CENI

tk.Label(commands_frame, text="Pretraga ID:").grid(row=4, column=0)
entry_id = tk.Entry(commands_frame)
entry_id.grid(row=4, column=1)

def read_by_id():
    send_to_server(f"READ_ID:{entry_id.get()}")

btn_read_id = tk.Button(commands_frame, text="Izdvoji po ID", width=20,
                        command=read_by_id, bg="lightyellow")
btn_read_id.grid(row=4, column=2, padx=5)

tk.Label(commands_frame, text="Pretraga Cena:").grid(row=5, column=0)
entry_cena_filter = tk.Entry(commands_frame)
entry_cena_filter.grid(row=5, column=1)

def read_by_price():
    send_to_server(f"READ_PRICE:{entry_cena_filter.get()}")

btn_read_price = tk.Button(commands_frame, text="Izdvoji po ceni", width=20,
                           command=read_by_price, bg="lightyellow")
btn_read_price.grid(row=5, column=2, padx=5)

# AZURIRANJE CENE PO ID

tk.Label(commands_frame, text="ID za ažuriranje:").grid(row=6, column=0)
entry_update_id = tk.Entry(commands_frame)
entry_update_id.grid(row=6, column=1)

tk.Label(commands_frame, text="Nova cena:").grid(row=7, column=0)
entry_update_price = tk.Entry(commands_frame)
entry_update_price.grid(row=7, column=1)

def update_price():
    send_to_server(f"UPDATE:{entry_update_id.get()}:{entry_update_price.get()}")

btn_update = tk.Button(commands_frame, text="Ažuriraj cenu", width=20,
                       command=update_price, bg="orange")
btn_update.grid(row=7, column=2, padx=5)

# BRISANJE PO CENI

def delete_by_price():
    send_to_server(f"DELETE_PRICE:{entry_cena_filter.get()}")

btn_delete = tk.Button(commands_frame, text="Obriši po ceni", width=20,
                       command=delete_by_price, bg="red")
btn_delete.grid(row=8, column=2, pady=5)

# FOOTER

footer = tk.Label(root, text="© 2025 Damjan Jovanovic RIN-92/24    "
                             "Tijana Vracevic RIN-59/24",
                  width=800, height=2, bg="lightgray", anchor="center")
footer.pack(side="bottom")

root.mainloop()