import time
from tkinter import *
import socket
import threading
import math

brisanje=False
def animacija():
    coord=(240,120,280,180)
    i=45
    k=1
    global brisanje
    stop=False
    while True:
        x1 = coord[0] + math.cos(i) * k
        y1 = coord[1] + math.sin(i) * k
        x2 = coord[2] + math.cos(i) * k
        y2 = coord[3] + math.sin(i) * k


        print(brisanje)
        if(brisanje==False):
            if y1 < 0 or y2 > canvas.winfo_height():#ako je iscrtao sve na canvasu pamti koord zbog brisanja
                x1 = coord[0] - math.cos(i) * k
                y1 = coord[1] - math.sin(i) * k
                x2 = coord[2] - math.cos(i) * k
                y2 = coord[3] - math.sin(i) * k
                continue
            i+=50
            k+=1.5
            canvas.create_arc(x1, y1, x2, y2, start=45, fill='red')
        else:
            if(i<0):#ako je obrisao sve cuvam da bi iscrtavao od pocetka
                x1 = coord[0]
                y1 = coord[1]
                x2 = coord[2]
                y2 = coord[3]
                continue
            i -= 50
            k -= 1.5
            canvas.create_arc(x1, y1, x2, y2, start=45, fill='yellow',outline='yellow')
        time.sleep(.1)


        canvas.update()

def posaljiPoruku():
    s=socket.socket()
    host=socket.gethostname()
    port=3000
    s.connect((host,port))
    poruka=unosIme.get()+":"+rbVar.get()


    if(rbVar.get()=="salon"):
        poruka+=":"+listaAutomobila.get(ACTIVE)

    s.send(poruka.encode())
    odgovor=s.recv(1024).decode()
    global brisanje
    if(odgovor=="kraj"):
        brisanje=True
    else:
        brisanje=False
    listbox.insert(0,odgovor)

    s.close()

root=Tk()
root.title("Klijent")
root.geometry("500x800")

canvas=Canvas(root,width=500,height=300,bg='yellow')
canvas.pack()

lblIme=Label(root,text="ime")
lblIme.pack()

unosIme=Entry(root)
unosIme.pack()

rbVar=StringVar()
rbVreme=Radiobutton(root,text="Vreme",variable=rbVar,value='vreme')
rbVreme.select()
rbVreme.pack()

rbSalon=Radiobutton(root,text="Salon automobila",variable=rbVar,value='salon')
rbSalon.deselect()
rbSalon.pack()

listaAutomobila=Listbox(root,width=20,height=3,selectmode=SINGLE)
listaAutomobila.insert(0,"BMW")
listaAutomobila.insert(1,"AUDI")
listaAutomobila.insert(2,"MERCEDES")
listaAutomobila.pack()

rbKraj=Radiobutton(root,text="Kraj",variable=rbVar,value='kraj')
rbKraj.deselect()
rbKraj.pack()


btn=Button(root,text="Posalji",width=500,command=posaljiPoruku)
btn.pack()


lbl = Label(root, text="Odgovori sa servera")
lbl.pack()

listbox=Listbox(root,width=30,height=15)
listbox.pack()

nit=threading.Thread(target=animacija,args=())
nit.start()

root.mainloop()

