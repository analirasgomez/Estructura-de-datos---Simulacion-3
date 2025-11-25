# 25/11/2025

import random

ROLES = ["recolector", "guerrero", "comerciante", "explorador", "avaro"]


class Persona:
    _next_id = 0

    def __init__(self, x, y, rol=None, turno_nacimiento=0, nombre=None):
        self.id = Persona._next_id
        Persona._next_id += 1

        self.x = x
        self.y = y
        self.rol = rol or random.choice(ROLES)
        self.riqueza = 0
        self.viva = True

        self.turno_nacimiento = turno_nacimiento
        self.turno_muerte = None

        self.kills = 0
        self.comercios = 0

        self.nombre = nombre or f"Ind{self.id}"

    def posicion(self):
        return (self.x, self.y)

    def mover(self, ancho, alto, territorio_actual=None):
        """
        Movimiento simple, modificado por rol y territorio.
        """
        if not self.viva:
            return

        # pasos base por rol
        pasos = 1
        if self.rol == "recolector":
            pasos = 2
        elif self.rol == "explorador":
            pasos = 2

        # territorio puede modificar el número de pasos
        if territorio_actual is not None:
            pasos = territorio_actual.modificar_pasos(self, pasos)

        for _ in range(max(1, pasos)):
            dx, dy = random.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
            self.x = (self.x + dx) % ancho
            self.y = (self.y + dy) % alto