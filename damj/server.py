import socket
import sqlite3
import threading
import tkinter as tk

HOST = "127.0.0.1"
PORT = 5174
DB = "baza01.db"

root = tk.Tk()
root.title("SERVER")
root.geometry("300x800")
root.resizable(False, False)

log_box = tk.Text(root, width=38, height=45, font=("Consolas", 11))
log_box.pack(pady=10)

def log(msg):
    log_box.insert("end", msg + "\n")
    log_box.see("end")

# sqlite3

def execute_query(query, params=(), fetch=False):
    try:
        conn = sqlite3.connect(DB)
        cur = conn.cursor()
        cur.execute(query, params)

        if fetch:
            rows = cur.fetchall()
            conn.close()
            return rows
        else:
            conn.commit()
            conn.close()
            return "OK"

    except Exception as e:
        return f"SQL GREŠKA: {e}"


# OBRADA ZAHTEVA KLIJENTA

def handle_client(conn, addr):
    log(f"[KLIJENT POVEZAN] {addr}")

    try:
        data = conn.recv(4096).decode()
        log(f"PRIMLJENO: {data}")

        if not data:
            conn.close()
            return

        if data == "CREATE_TABLE":
            response = execute_query("""
                CREATE TABLE IF NOT EXISTS automobili (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    naziv TEXT,
                    cena INTEGER
                )
            """)
            conn.send(str(response).encode())
            log(f"[ODGOVOR]: {response}")

        elif data.startswith("INSERT:"):
            _, naziv, cena = data.split(":")
            response = execute_query(
                "INSERT INTO automobili (naziv, cena) VALUES (?, ?)",
                (naziv, cena)
            )
            conn.send(str(response).encode())
            log(f"[INSERT]: {naziv} {cena} → {response}")

        elif data.startswith("READ_ID:"):
            _, id_value = data.split(":")
            rows = execute_query(
                "SELECT * FROM automobili WHERE id=?",
                (id_value,),
                fetch=True
            )
            conn.send(str(rows).encode())
            log(f"[READ_ID]: id={id_value} → {rows}")

        elif data.startswith("READ_PRICE:"):
            _, price = data.split(":")
            rows = execute_query(
                "SELECT * FROM automobili WHERE cena=?",
                (price,),
                fetch=True
            )
            conn.send(str(rows).encode())
            log(f"[READ_PRICE]: cena={price} → {rows}")

        elif data.startswith("UPDATE:"):
            _, id_value, new_price = data.split(":")
            response = execute_query(
                "UPDATE automobili SET cena=? WHERE id=?",
                (new_price, id_value)
            )
            conn.send(str(response).encode())
            log(f"[UPDATE]: id={id_value}, cena={new_price} → {response}")

        elif data.startswith("DELETE_PRICE:"):
            _, price = data.split(":")
            response = execute_query(
                "DELETE FROM automobili WHERE cena=?",
                (price,)
            )
            conn.send(str(response).encode())
            log(f"[DELETE_PRICE]: cena={price} → {response}")

        else:
            conn.send(b"Nepoznata komanda.")
            log("[GRESKA KOMANDA] Nepoznata komanda")

    except Exception as e:
        log(f"[GRESKA]: {e}")

    conn.close()
    log(f"[KLIJENT ODJAVLJEN] {addr}")


# SOCKET THREAD

def server_thread():
    server = socket.socket()
    server.bind((HOST, PORT))
    server.listen(5)

    log(f"[SERVER STARTOVAN] slusa na {HOST}:{PORT}")

    while True:
        conn, addr = server.accept()
        client_t = threading.Thread(target=handle_client, args=(conn, addr))
        client_t.daemon = True
        client_t.start()


# pokreni socket server u pozadini
t = threading.Thread(target=server_thread)
t.daemon = True
t.start()

root.mainloop()
