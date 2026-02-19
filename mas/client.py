#!/usr/bin/python
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import *
import socket
import threading
import json
import math
import time

HOST = 'localhost'
PORT = 12345


class ClientApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Klijent - Automobili")
        self.root.geometry("800x800")
        self.root.resizable(False, False)

        # Kreiranje delova prozora
        self.create_header()
        self.create_body()
        self.create_footer()

        # Pokretanje niti za sinusnu animaciju
        self.anim_running = True
        self.anim_thread = threading.Thread(target=self.animate_header,
                                            daemon=True)
        self.anim_thread.start()

        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()

    def on_closing(self):
        self.anim_running = False
        self.root.destroy()

    def create_header(self):
        self.header = Canvas(self.root, width=800, height=50, bg="#2c3e50")
        self.header.pack(fill=X)

        self.ball_r = 8
        self.ball = self.header.create_oval(
            2, 17, 18, 33, fill="gold", outline="orange", width=1)

        self.header.create_text(
            400, 25, text="AUTOMOBILI - Baza podataka",
            fill="white", font=("Arial", 14, "bold"))

    def animate_header(self):
        x = 10.0
        direction = 1
        speed = 4.0
        r = self.ball_r

        while self.anim_running:
            y = 25.0 + 15.0 * math.sin(x * math.pi / 100.0)

            try:
                self.root.after(0, lambda px=x, py=y: self.header.coords(
                    self.ball, px - r, py - r, px + r, py + r))
            except:
                break

            x += speed * direction

            if x >= 790:
                x = 790
                direction = -1
            elif x <= 10:
                x = 10
                direction = 1

            time.sleep(0.02)

    def create_body(self):
        self.body = Frame(self.root, width=800, height=700, bg="#ecf0f1")
        self.body.pack(fill=BOTH, expand=True)
        self.body.pack_propagate(False)

        left = Frame(self.body, width=420, bg="#ecf0f1")
        left.pack(side=LEFT, fill=Y, padx=5, pady=5)
        left.pack_propagate(False)

        # 1. Kreiranje tabele
        lf1 = LabelFrame(left, text=" Kreiranje tabele ",
                          font=("Arial", 9, "bold"))
        lf1.pack(fill=X, padx=5, pady=3)
        Button(lf1, text="Kreiraj tabelu 'automobili'",
               command=self.create_table,
               bg="#3498db", fg="white", cursor="hand2"
               ).pack(padx=10, pady=5, fill=X)

        # 2. Unos novog zapisa
        lf2 = LabelFrame(left, text=" Unos novog zapisa ",
                          font=("Arial", 9, "bold"))
        lf2.pack(fill=X, padx=5, pady=3)
        Label(lf2, text="Naziv:").grid(
            row=0, column=0, padx=5, pady=2, sticky=W)
        self.e_ins_naziv = Entry(lf2, width=25)
        self.e_ins_naziv.grid(row=0, column=1, padx=5, pady=2)
        Button(lf2, text="Unesi zapis", command=self.insert_record,
               bg="#2ecc71", fg="white", cursor="hand2"
               ).grid(row=1, column=0, columnspan=2, pady=5)

        # 3. Citanje po ID
        lf3 = LabelFrame(left, text=" Citanje po ID ",
                          font=("Arial", 9, "bold"))
        lf3.pack(fill=X, padx=5, pady=3)
        Label(lf3, text="ID:").grid(
            row=0, column=0, padx=5, pady=2, sticky=W)
        self.e_read_id = Entry(lf3, width=25)
        self.e_read_id.grid(row=0, column=1, padx=5, pady=2)
        Button(lf3, text="Citaj po ID", command=self.read_by_id,
               bg="#3498db", fg="white", cursor="hand2"
               ).grid(row=1, column=0, columnspan=2, pady=5)

        # 4. Citanje po nazivu
        lf4 = LabelFrame(left, text=" Citanje po nazivu ",
                          font=("Arial", 9, "bold"))
        lf4.pack(fill=X, padx=5, pady=3)
        Label(lf4, text="Naziv:").grid(
            row=0, column=0, padx=5, pady=2, sticky=W)
        self.e_read_naziv = Entry(lf4, width=25)
        self.e_read_naziv.grid(row=0, column=1, padx=5, pady=2)
        Button(lf4, text="Citaj po nazivu", command=self.read_by_naziv,
               bg="#3498db", fg="white", cursor="hand2"
               ).grid(row=1, column=0, columnspan=2, pady=5)

        # 5. Azuriranje naziva po ID
        lf5 = LabelFrame(left, text=" Azuriranje naziva po ID ",
                          font=("Arial", 9, "bold"))
        lf5.pack(fill=X, padx=5, pady=3)
        Label(lf5, text="ID:").grid(
            row=0, column=0, padx=5, pady=2, sticky=W)
        self.e_upd_id = Entry(lf5, width=25)
        self.e_upd_id.grid(row=0, column=1, padx=5, pady=2)
        Label(lf5, text="Novi naziv:").grid(
            row=1, column=0, padx=5, pady=2, sticky=W)
        self.e_upd_naziv = Entry(lf5, width=25)
        self.e_upd_naziv.grid(row=1, column=1, padx=5, pady=2)
        Button(lf5, text="Azuriraj", command=self.update_record,
               bg="#f39c12", fg="white", cursor="hand2"
               ).grid(row=2, column=0, columnspan=2, pady=5)

        # 6. Brisanje po ID
        lf6 = LabelFrame(left, text=" Brisanje po ID ",
                          font=("Arial", 9, "bold"))
        lf6.pack(fill=X, padx=5, pady=3)
        Label(lf6, text="ID:").grid(
            row=0, column=0, padx=5, pady=2, sticky=W)
        self.e_del_id = Entry(lf6, width=25)
        self.e_del_id.grid(row=0, column=1, padx=5, pady=2)
        Button(lf6, text="Obrisi po ID", command=self.delete_by_id,
               bg="#e74c3c", fg="white", cursor="hand2"
               ).grid(row=1, column=0, columnspan=2, pady=5)

        # 7. Brisanje po nazivu
        lf7 = LabelFrame(left, text=" Brisanje po nazivu ",
                          font=("Arial", 9, "bold"))
        lf7.pack(fill=X, padx=5, pady=3)
        Label(lf7, text="Naziv:").grid(
            row=0, column=0, padx=5, pady=2, sticky=W)
        self.e_del_naziv = Entry(lf7, width=25)
        self.e_del_naziv.grid(row=0, column=1, padx=5, pady=2)
        Button(lf7, text="Obrisi po nazivu", command=self.delete_by_naziv,
               bg="#e74c3c", fg="white", cursor="hand2"
               ).grid(row=1, column=0, columnspan=2, pady=5)

        # srv res
        right = Frame(self.body, bg="#ecf0f1")
        right.pack(side=RIGHT, fill=BOTH, expand=True, padx=5, pady=5)

        Label(right, text="Odgovori servera:",
              font=("Arial", 10, "bold"), bg="#ecf0f1").pack(anchor=W)

        list_frame = Frame(right)
        list_frame.pack(fill=BOTH, expand=True)

        scrollbar_y = Scrollbar(list_frame, orient=VERTICAL)
        scrollbar_y.pack(side=RIGHT, fill=Y)

        self.response_list = Listbox(list_frame,
                                     yscrollcommand=scrollbar_y.set,
                                     font=("Consolas", 9))
        self.response_list.pack(side=LEFT, fill=BOTH, expand=True)

        scrollbar_y.config(command=self.response_list.yview)

    def create_footer(self):
        """Footer sa copyright informacijom"""
        self.footer = Frame(self.root, width=800, height=50, bg="#2c3e50")
        self.footer.pack(fill=X, side=BOTTOM)
        self.footer.pack_propagate(False)
        Label(self.footer,
              text="© 2025 Jovan Abramovic RIN-54/24",
              fg="white", bg="#2c3e50",
              font=("Arial", 11)).pack(expand=True)

    def send_request(self, request):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(5)
            s.connect((HOST, PORT))

            request_json = json.dumps(request, ensure_ascii=False) + '\n'
            s.sendall(request_json.encode('utf-8'))

            response_data = b""
            while True:
                chunk = s.recv(4096)
                if not chunk:
                    break
                response_data += chunk
                if b'\n' in response_data:
                    break

            s.close()

            response_str = response_data.decode('utf-8').strip()
            if response_str:
                response = json.loads(response_str)
                self.log_response(">> " + response.get('message', ''))
                if 'data' in response and response['data']:
                    for row in response['data']:
                        self.log_response(
                            "   id=" + str(row[0]) +
                            ", naziv=" + str(row[1]))
                return response
            else:
                self.log_response("Nema odgovora od servera.")
        except ConnectionRefusedError:
            self.log_response("GRESKA: Server nije dostupan!")
        except socket.timeout:
            self.log_response("GRESKA: Isteklo vreme cekanja!")
        except Exception as e:
            self.log_response("GRESKA: " + str(e))
        return None

    def log_response(self, message):
        self.response_list.insert(END, message)
        self.response_list.see(END)

    def create_table(self):
        self.log_response("--- Kreiranje tabele ---")
        self.send_request({"action": "create_table"})

    def insert_record(self):
        naziv = self.e_ins_naziv.get().strip()
        if not naziv:
            self.log_response("GRESKA: Unesite naziv!")
            return
        self.log_response("--- Unos: " + naziv + " ---")
        self.send_request({"action": "insert", "naziv": naziv})

    def read_by_id(self):
        id_str = self.e_read_id.get().strip()
        if not id_str:
            self.log_response("GRESKA: Unesite ID!")
            return
        try:
            id_val = int(id_str)
        except ValueError:
            self.log_response("GRESKA: ID mora biti ceo broj!")
            return
        self.log_response("--- Citanje po ID: " + str(id_val) + " ---")
        self.send_request({"action": "read_id", "id": id_val})

    def read_by_naziv(self):
        naziv = self.e_read_naziv.get().strip()
        if not naziv:
            self.log_response("GRESKA: Unesite naziv!")
            return
        self.log_response("--- Citanje po nazivu: " + naziv + " ---")
        self.send_request({"action": "read_naziv", "naziv": naziv})

    def update_record(self):
        id_str = self.e_upd_id.get().strip()
        naziv = self.e_upd_naziv.get().strip()
        if not id_str or not naziv:
            self.log_response("GRESKA: Popunite sva polja!")
            return
        try:
            id_val = int(id_str)
        except ValueError:
            self.log_response("GRESKA: ID mora biti ceo broj!")
            return
        self.log_response("--- Azuriranje ID=" + str(id_val) +
                          ": " + naziv + " ---")
        self.send_request({"action": "update", "id": id_val, "naziv": naziv})

    def delete_by_id(self):
        id_str = self.e_del_id.get().strip()
        if not id_str:
            self.log_response("GRESKA: Unesite ID!")
            return
        try:
            id_val = int(id_str)
        except ValueError:
            self.log_response("GRESKA: ID mora biti ceo broj!")
            return
        self.log_response("--- Brisanje po ID: " + str(id_val) + " ---")
        self.send_request({"action": "delete_id", "id": id_val})

    def delete_by_naziv(self):
        naziv = self.e_del_naziv.get().strip()
        if not naziv:
            self.log_response("GRESKA: Unesite naziv!")
            return
        self.log_response("--- Brisanje po nazivu: " + naziv + " ---")
        self.send_request({"action": "delete_naziv", "naziv": naziv})


if __name__ == "__main__":
    ClientApp()
