#!/usr/bin/python
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import *
from tkinter import filedialog
from PIL import Image, ImageTk, ImageFilter
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
import random


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("PUIT Projekat 2 - Trka i zamucenje slike")
        self.root.resizable(False, False)

        self.original_image = None
        self.tk_original = None
        self.tk_blurred = None

        self.race_running = False

        self.create_race_section()
        self.create_image_section()

        self.root.mainloop()

    def create_race_section(self):
        lf = LabelFrame(self.root, text=" Simulacija trke ",
                        font=("Arial", 10, "bold"), padx=10, pady=10)
        lf.pack(fill=X, padx=10, pady=(10, 5))

        Label(lf, text="Broj trkaca:").pack(side=LEFT, padx=(0, 5))

        self.race_scale = Scale(lf, from_=2, to=10, orient=HORIZONTAL,
                                length=300)
        self.race_scale.set(5)
        self.race_scale.pack(side=LEFT, padx=5)

        self.btn_race = Button(lf, text="Pokreni trku",
                               command=self.start_race,
                               bg="#3498db", fg="white",
                               font=("Arial", 10), cursor="hand2")
        self.btn_race.pack(side=LEFT, padx=10)

    def start_race(self):
        if self.race_running:
            return
        self.race_running = True
        self.btn_race.config(state=DISABLED)

        num_racers = self.race_scale.get()
        steps = 100
        colors = plt.cm.tab10.colors

        plt.ion()

        fig, ax = plt.subplots(figsize=(10, 6))
        fig.canvas.manager.set_window_title("Trka trkaca")
        ax.set_title("Simulacija trke trkaca", fontsize=14)
        ax.set_xlabel("Predjeni put")
        ax.set_ylabel("Trkac")

        positions = [0.0] * num_racers
        labels = ["Trkac " + str(i + 1) for i in range(num_racers)]

        lines = []
        for i in range(num_racers):
            color = colors[i % len(colors)]
            line, = ax.plot([0, 0], [i, i], color=color, linewidth=4,
                            solid_capstyle="round",
                            label=labels[i])
            lines.append(line)

        ax.set_yticks(range(num_racers))
        ax.set_yticklabels(labels)
        ax.set_xlim(0, steps * 1.1)
        ax.set_ylim(-0.5, num_racers - 0.5)
        ax.legend(loc="lower right", fontsize=8)
        ax.grid(axis="x", alpha=0.3)

        fig.canvas.draw()
        fig.canvas.flush_events()

        self.race_state = {
            "fig": fig, "ax": ax, "lines": lines,
            "positions": positions, "num_racers": num_racers,
            "steps": steps, "current_step": 0
        }

        self.root.after(50, self.race_step)

    def race_step(self):
        s = self.race_state
        s["current_step"] += 1

        for i in range(s["num_racers"]):
            s["positions"][i] += random.uniform(0, 2)
            s["lines"][i].set_data([0, s["positions"][i]], [i, i])

        max_pos = max(s["positions"])
        if max_pos > s["ax"].get_xlim()[1] * 0.9:
            s["ax"].set_xlim(0, max_pos * 1.2)

        s["fig"].canvas.draw()
        s["fig"].canvas.flush_events()

        if s["current_step"] < s["steps"]:
            self.root.after(50, self.race_step)
        else:
            winner = s["positions"].index(max(s["positions"]))
            s["ax"].set_title(
                "Pobednik: Trkac " + str(winner + 1) + "!",
                fontsize=14, color="red")
            s["fig"].canvas.draw()

            plt.ioff()
            plt.show()

            self.race_running = False
            self.btn_race.config(state=NORMAL)

    def create_image_section(self):
        lf = LabelFrame(self.root, text=" Zamucenje slike ",
                        font=("Arial", 10, "bold"), padx=10, pady=10)
        lf.pack(fill=BOTH, expand=True, padx=10, pady=(5, 10))

        controls = Frame(lf)
        controls.pack(fill=X, pady=(0, 10))

        Button(controls, text="Ucitaj sliku", command=self.load_image,
               bg="#2ecc71", fg="white", font=("Arial", 10),
               cursor="hand2").pack(side=LEFT, padx=(0, 15))

        Label(controls, text="Nivo zamucenja:").pack(side=LEFT, padx=(0, 5))

        self.blur_scale = Scale(controls, from_=0, to=20, orient=HORIZONTAL,
                                length=300, command=self.update_blur)
        self.blur_scale.set(0)
        self.blur_scale.pack(side=LEFT, padx=5)

        images_frame = Frame(lf)
        images_frame.pack(fill=BOTH, expand=True)

        left = Frame(images_frame)
        left.pack(side=LEFT, fill=BOTH, expand=True, padx=5)
        Label(left, text="Originalna slika",
              font=("Arial", 9, "bold")).pack()
        self.label_original = Label(left, bg="#ddd", width=40, height=15,
                                    relief=SUNKEN)
        self.label_original.pack(fill=BOTH, expand=True, pady=5)

        right = Frame(images_frame)
        right.pack(side=RIGHT, fill=BOTH, expand=True, padx=5)
        Label(right, text="Zamucena slika",
              font=("Arial", 9, "bold")).pack()
        self.label_blurred = Label(right, bg="#ddd", width=40, height=15,
                                   relief=SUNKEN)
        self.label_blurred.pack(fill=BOTH, expand=True, pady=5)

    def load_image(self):
        """Ucitavanje slike koriscenjem file dialog-a"""
        filepath = filedialog.askopenfilename(
            title="Odaberite sliku",
            filetypes=[
                ("Slike", "*.jpg *.jpeg *.png *.bmp *.gif"),
                ("Svi fajlovi", "*.*")
            ]
        )
        if filepath:
            self.original_image = Image.open(filepath)
            self.original_image.thumbnail((350, 300))
            self.show_images()

    def show_images(self):
        if self.original_image is None:
            return

        self.tk_original = ImageTk.PhotoImage(self.original_image)
        self.label_original.config(image=self.tk_original, width=0, height=0)

        self.apply_blur()

    def apply_blur(self):
        if self.original_image is None:
            return

        radius = self.blur_scale.get()
        if radius == 0:
            blurred = self.original_image.copy()
        else:
            blurred = self.original_image.filter(
                ImageFilter.GaussianBlur(radius=radius))

        self.tk_blurred = ImageTk.PhotoImage(blurred)
        self.label_blurred.config(image=self.tk_blurred, width=0, height=0)

    def update_blur(self, value):
        self.apply_blur()


if __name__ == "__main__":
    App()
