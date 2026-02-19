import time
import tkinter
from tkinter import *
import socket
import threading
from time import strftime

def gui():
    root=tkinter.Tk()
    root.title("Server")
    root.geometry("400x500")
    global listbox
    listbox=tkinter.Listbox(root,width=root.winfo_vrootwidth(),height=root.winfo_vrootheight())
    listbox.pack()
    root.mainloop()


def serverStart():
    s=socket.socket()
    host=socket.gethostname()
    port=3000
    s.bind((host,port))
    s.listen(2)
    global listbox

    listbox.insert(END,'SERVER:CEKANJE...')

    bmw = 0
    audi = 0
    mercedes = 0

    while True:
        conn,addr=s.accept()
        poruka=conn.recv(1024).decode()
        listbox.insert(END,poruka)
        poruke=poruka.split(':')
        odgovor=""
        if poruke[1]=='vreme':
            odgovor+="Vreme je "+strftime("%H:%M:%S",time.localtime())
        elif poruke[1]=='salon':
            if poruke[2]=='BMW':
                bmw+=1
            elif poruke[2]=='AUDI':
                audi+=1
            elif poruke[2]=='MERCEDES':
                mercedes+=1

            odgovor = poruke[0] + "{"
            if bmw > 0:
                odgovor += 'BMW:' + str(bmw)
            if audi > 0:
                odgovor += 'AUDI:' + str(audi)
            if mercedes > 0:
                odgovor += 'MERCEDES:' + str(mercedes)
            odgovor += "}"
        elif poruke[1]=='kraj':
            odgovor = 'kraj'

        conn.send(odgovor.encode())
        listbox.insert(END,"SERVER:CEKANJE...")
        conn.close()

nit=threading.Thread(target=gui,args=())
nit.start()
serverStart()

