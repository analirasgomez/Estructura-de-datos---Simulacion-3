import random
import time
import os
import threading
import tkinter as tk
from tkinter import ttk

# ---------------------------------------------------------
# --------------------- CLASE PERSONA ---------------------
# ---------------------------------------------------------

class Persona:
    def __init__(self, nombre, edad, genero, ataca, simbolo, recolector=False):
        self.nombre = nombre
        self.edad = edad
        self.genero = genero
        self.salud = random.randint(10, 20)
        self.ataca = ataca
        self.recolector = recolector
        self.simbolo = simbolo
        self.monedas = 0
        self.vivo = True
        self.posicionx = 0
        self.posiciony = 0

    def origen(self):
        self.posicionx = random.randint(0, 6)
        self.posiciony = random.randint(0, 6)

    def posicion(self):
        return (self.posicionx, self.posiciony)

    def caminar(self, personas):
        if not self.vivo:
            return

        intentos = 0

        while True:
            dx = random.choice([-1, 0, 1])
            dy = random.choice([-1, 0, 1])

            nueva_x = self.posicionx + dx
            nueva_y = self.posiciony + dy

            if not (0 <= nueva_x <= 6 and 0 <= nueva_y <= 6):
                continue

            nueva_pos = (nueva_x, nueva_y)

            # No pueden coincidir miembros de la misma categoría
            for p in personas:
                if p is self or not p.vivo:
                    continue
                if p.posicion() == nueva_pos:
                    if (self.ataca and p.ataca) or (self.recolector and p.recolector):
                        intentos += 1
                        break
            else:
                self.posicionx = nueva_x
                self.posiciony = nueva_y
                return

            if intentos > 10:
                return


# ---------------------------------------------------------
# ---------------------- INTERACCIONES --------------------
# ---------------------------------------------------------

def procesar_interaccion(personas):
    vivos = [p for p in personas if p.vivo]

    for i in range(len(vivos)):
        for j in range(i + 1, len(vivos)):
            p1 = vivos[i]
            p2 = vivos[j]

            if p1.posicion() != p2.posicion():
                continue

            # Atacante vs recolector
            if p1.ataca and p2.recolector:
                p1.salud += 5
                p2.salud -= 5

            elif p2.ataca and p1.recolector:
                p2.salud += 5
                p1.salud -= 5

    # Revisar muertes
    for p in personas:
        if p.vivo and p.salud <= 0:
            p.vivo = False
            p.salud = 0


# ---------------------------------------------------------
# -------------------- MAPA VISUAL TK ---------------------
# ---------------------------------------------------------

class MapaVisual:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Simulación con calaveras y panel completo")

        # Canvas a la izquierda
        self.frame = tk.Frame(self.root)
        self.frame.pack(side="left")

        self.canvas = tk.Canvas(self.frame, width=350, height=350, bg="white")
        self.canvas.pack()

        # Panel grande a la derecha
        self.panel = tk.Text(self.root, width=45, height=35, font=("Arial", 11))
        self.panel.pack(side="right", padx=10)

        self.monedas = []
        self.turno = 0

    # Generar hasta 5 monedas
    def generar_moneda(self, personas):
        if len(self.monedas) >= 5:
            return

        if self.turno % 5 != 0:
            return

        while True:
            x = random.randint(0, 6)
            y = random.randint(0, 6)

            if any(p.posicion() == (x, y) and p.vivo for p in personas):
                continue

            if (x, y) not in self.monedas:
                self.monedas.append((x, y))
                break

    # 🔥 AHORA TAMBIÉN LOS ATACANTES RECOGEN MONEDAS
    def recolectar(self, p):
        if not p.vivo:
            return

        pos = p.posicion()

        if pos in self.monedas:
            self.monedas.remove(pos)
            p.monedas += 1

    # Dibujar mapa
    def actualizar_mapa(self, personas):
        self.canvas.delete("all")
        cell = 50

        for i in range(8):
            self.canvas.create_line(0, i * cell, 350, i * cell)
            self.canvas.create_line(i * cell, 0, i * cell, 350)

        # Monedas
        for (x, y) in self.monedas:
            self.canvas.create_oval(
                x * cell + 10, y * cell + 10,
                x * cell + 40, y * cell + 40,
                fill="gold"
            )

        # Agrupar personajes por casilla
        casillas = {}
        for p in personas:
            casillas.setdefault(p.posicion(), []).append(p)

        for (x, y), lista in casillas.items():

            # Si todos están muertos → calavera
            if all(not p.vivo for p in lista):
                self.canvas.create_rectangle(
                    x * cell, y * cell,
                    (x + 1) * cell, (y + 1) * cell,
                    fill="black"
                )
                self.canvas.create_text(
                    x * cell + 25, y * cell + 25,
                    text="💀", fill="white", font=("Arial", 22)
                )
                continue

            hay_atacante = any(p.ataca and p.vivo for p in lista)
            hay_recolector = any(p.recolector and p.vivo for p in lista)

            # Interacción
            if hay_atacante and hay_recolector:
                self.canvas.create_rectangle(
                    x * cell, y * cell,
                    (x + 1) * cell, (y + 1) * cell,
                    fill="yellow"
                )
                self.canvas.create_text(
                    x * cell + 25, y * cell + 25,
                    text="⚔️", font=("Arial", 22)
                )
                continue

            # Dibujar individuos vivos
            for p in lista:
                if not p.vivo:
                    continue

                color = "red" if p.ataca else "blue"

                self.canvas.create_rectangle(
                    x * cell, y * cell,
                    (x + 1) * cell, (y + 1) * cell,
                    fill=color
                )

                self.canvas.create_text(
                    x * cell + 25, y * cell + 25,
                    text=p.simbolo, fill="white", font=("Arial", 20)
                )

        self.root.update()

    # PANEL DE INFORMACIÓN
    def actualizar_panel(self, personas):
        self.panel.delete(1.0, tk.END)

        self.panel.insert(tk.END, f"Turno: {self.turno}\n\n")

        for p in personas:
            estado = "MUERTO 💀" if not p.vivo else ("ATACANTE" if p.ataca else "RECOLECTOR")

            self.panel.insert(tk.END,
                f"{p.nombre} ({p.simbolo})\n"
                f"  Salud: {p.salud}\n"
                f"  Estado: {estado}\n"
                f"  Monedas: {p.monedas}\n"
                f"  Posición: {p.posicion()}\n\n"
            )


# ---------------------------------------------------------
# --------------------- SIMULACIÓN ------------------------
# ---------------------------------------------------------

alex = Persona("Alex", 30, "M", ataca=True, simbolo="A")
fausto = Persona("Fausto", 20, "M", ataca=True, simbolo="F")

luis = Persona("Luis", 18, "M", ataca=False, simbolo="L", recolector=True)
maria = Persona("Maria", 25, "F", ataca=False, simbolo="M", recolector=True)
sofia = Persona("Sofia", 19, "F", ataca=False, simbolo="S", recolector=True)

personas = [alex, fausto, luis, maria, sofia]

for p in personas:
    p.origen()

mapa = MapaVisual()


def simulacion():
    while True:
        mapa.turno += 1

        for p in personas:
            p.caminar(personas)

        procesar_interaccion(personas)

        # Cada 2 turnos los atacantes pierden vida
        if mapa.turno % 2 == 0:
            for p in personas:
                if p.ataca and p.vivo:
                    p.salud -= 1

        # Generación de moneda
        mapa.generar_moneda(personas)

        # Recolección para TODOS
        for p in personas:
            mapa.recolectar(p)

        mapa.actualizar_mapa(personas)
        mapa.actualizar_panel(personas)

        time.sleep(2)


hilo = threading.Thread(target=simulacion)
hilo.daemon = True
hilo.start()

mapa.root.mainloop()

