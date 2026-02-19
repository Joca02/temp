import tkinter as tk
from tkinter import messagebox

def povrsina(p1, p2, p3):
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    return abs((x1*(y2-y3) + x2*(y3-y1) + x3*(y1-y2)) / 2)

def podrazumevane_tacke():
    vrednosti = ["1 1", "4 2", "2 5", "6 4", "5 1"]
    for i in range(5):
        entries[i].delete(0, tk.END)
        entries[i].insert(0, vrednosti[i])

def ucitaj_tacke():
    tacke = []
    for e in entries:
        try:
            x, y = e.get().replace(",", " ").split()
            tacke.append((float(x), float(y)))
        except:
            messagebox.showerror(
                "Greska",
                "Unos mora biti u formatu: x y ili x,y"
            )
            return None
    return tacke

# racunanje
def izracunaj():
    canvas.delete("all")
    tacke = ucitaj_tacke()
    if tacke is None:
        return

    max_pov = 0
    najveci = (0, 0, 0)

    # kombinacije
    for i in range(5):
        for j in range(i+1, 5):
            for k in range(j+1, 5):
                p = povrsina(tacke[i], tacke[j], tacke[k])
                if p > max_pov:
                    max_pov = p
                    najveci = (i, j, k)

    # skaliranje
    xs = [p[0] for p in tacke]
    ys = [p[1] for p in tacke]
    minx, maxx = min(xs), max(xs)
    miny, maxy = min(ys), max(ys)

    def mx(x): return 50 + (x - minx) * 400 / (maxx - minx + 1)
    def my(y): return 250 - (y - miny) * 200 / (maxy - miny + 1)

    mapirane = [(mx(x), my(y)) for x, y in tacke]

    # crtanje tacaka
    for i, (x, y) in enumerate(mapirane):
        canvas.create_oval(x-4, y-4, x+4, y+4, fill="black")
        canvas.create_text(x+10, y-10, text=f"P{i+1}")

    # svi trouglovi
    for i in range(5):
        for j in range(i+1, 5):
            for k in range(j+1, 5):
                canvas.create_polygon(
                    mapirane[i], mapirane[j], mapirane[k],
                    outline="gray", fill=""
                )

    # najveci trougao
    if max_pov == 0:
        messagebox.showinfo(
            "Info",
            "Sve tacke leze na istoj pravoj – ne postoji trougao."
        )
        lbl.config(
            text=f"Povrsina = {max_pov:.2f}"
        )
    else:
        i, j, k = najveci
        canvas.create_polygon(
            mapirane[i], mapirane[j], mapirane[k],
            outline="red", fill="yellow", width=3
        )

        lbl.config(
            text=f"Najveci trougao: P{i+1}, P{j+1}, P{k+1}\nPovrsina = {max_pov:.2f}"
        )

# tkinter
root = tk.Tk()
root.title("Najveci trougao")

frame = tk.Frame(root)
frame.pack(side=tk.LEFT, padx=10)

tk.Label(frame, text="Unesite 5 tacaka").pack(anchor="w")

entries = []
for i in range(5):
    tk.Label(frame, text=f"P{i+1}:").pack(anchor="w")
    e = tk.Entry(frame, width=15)
    e.pack()
    entries.append(e)

tk.Button(frame, text="Podrazumevane tacke", command=podrazumevane_tacke).pack(pady=5)
tk.Button(frame, text="Izracunaj", command=izracunaj).pack(pady=5)

lbl = tk.Label(frame, text="")
lbl.pack()

canvas = tk.Canvas(root, width=500, height=300, bg="white")
canvas.pack(side=tk.RIGHT, padx=10, pady=10)

#podrazumevane_tacke()

root.mainloop()