#!/usr/bin/python
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import *
import socket
import threading
import sqlite3
import json

HOST = 'localhost'
PORT = 12345
DB_NAME = 'baza01.db'


class ServerApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Server")
        self.root.geometry("200x800")

        frame = Frame(self.root)
        frame.pack(fill=BOTH, expand=True)

        scrollbar_y = Scrollbar(frame, orient=VERTICAL)
        scrollbar_y.pack(side=RIGHT, fill=Y)

        self.listbox = Listbox(frame, yscrollcommand=scrollbar_y.set,
                               font=("Consolas", 8))
        self.listbox.pack(side=LEFT, fill=BOTH, expand=True)

        scrollbar_y.config(command=self.listbox.yview)

        self.server_socket = None
        self.server_thread = threading.Thread(target=self.start_server, daemon=True)
        self.server_thread.start()

        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()

    def on_closing(self):
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
        self.root.destroy()

    def log(self, message):
        self.root.after(0, lambda m=message: self._log(m))

    def _log(self, message):
        self.listbox.insert(END, message)
        self.listbox.see(END)

    def start_server(self):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((HOST, PORT))
        self.server_socket.listen(5)
        self.log("Server slusа na")
        self.log(HOST + ":" + str(PORT))

        while True:
            try:
                conn, addr = self.server_socket.accept()
                self.log("Konekcija: " + str(addr))
                t = threading.Thread(target=self.handle_client,
                                     args=(conn, addr), daemon=True)
                t.start()
            except OSError:
                break

    def handle_client(self, conn, addr):
        try:
            data = b""
            while True:
                chunk = conn.recv(4096)
                if not chunk:
                    break
                data += chunk
                if b'\n' in data:
                    break

            if data:
                request_str = data.decode('utf-8').strip()
                request = json.loads(request_str)
                action = request.get('action', '?')
                self.log("Zahtev: " + action)

                response = self.process_request(request)
                self.log("Odg: " + response.get('message', ''))

                response_json = json.dumps(response, ensure_ascii=False) + '\n'
                conn.sendall(response_json.encode('utf-8'))
        except Exception as e:
            self.log("Greska: " + str(e))
        finally:
            conn.close()

    def process_request(self, request):
        action = request.get("action", "")
        conn = None

        try:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()

            if action == "create_table":
                # Brisanje postojece tabele ako postoji
                cursor.execute("DROP TABLE IF EXISTS automobili")
                # Kreiranje nove prazne tabele
                cursor.execute("""
                    CREATE TABLE automobili (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        naziv TEXT NOT NULL
                    )
                """)
                conn.commit()
                return {"status": "ok",
                        "message": "Nova prazna tabela 'automobili' kreirana."}

            elif action == "insert":
                naziv = request.get("naziv", "")
                cursor.execute(
                    "INSERT INTO automobili (naziv) VALUES (?)",
                    (naziv,))
                conn.commit()
                return {"status": "ok",
                        "message": "Zapis unet (id=" + str(cursor.lastrowid) + ")."}

            elif action == "read_id":
                id_val = request.get("id", 0)
                cursor.execute(
                    "SELECT * FROM automobili WHERE id=?", (id_val,))
                rows = cursor.fetchall()
                return {"status": "ok", "data": rows,
                        "message": "Pronadjeno " + str(len(rows)) + " zapisa."}

            elif action == "read_naziv":
                naziv = request.get("naziv", "")
                cursor.execute(
                    "SELECT * FROM automobili WHERE naziv LIKE ?",
                    ("%" + naziv + "%",))
                rows = cursor.fetchall()
                return {"status": "ok", "data": rows,
                        "message": "Pronadjeno " + str(len(rows)) + " zapisa."}

            elif action == "update":
                id_val = request.get("id", 0)
                naziv = request.get("naziv", "")
                cursor.execute(
                    "UPDATE automobili SET naziv=? WHERE id=?",
                    (naziv, id_val))
                conn.commit()
                return {"status": "ok",
                        "message": "Azurirano " + str(cursor.rowcount) + " zapisa."}

            elif action == "delete_id":
                id_val = request.get("id", 0)
                cursor.execute(
                    "DELETE FROM automobili WHERE id=?", (id_val,))
                conn.commit()
                return {"status": "ok",
                        "message": "Obrisano " + str(cursor.rowcount) + " zapisa."}

            elif action == "delete_naziv":
                naziv = request.get("naziv", "")
                cursor.execute(
                    "DELETE FROM automobili WHERE naziv LIKE ?",
                    ("%" + naziv + "%",))
                conn.commit()
                return {"status": "ok",
                        "message": "Obrisano " + str(cursor.rowcount) + " zapisa."}

            else:
                return {"status": "error",
                        "message": "Nepoznata akcija: " + action}

        except Exception as e:
            return {"status": "error", "message": str(e)}
        finally:
            if conn:
                conn.close()


if __name__ == "__main__":
    ServerApp()
