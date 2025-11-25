# 25/11/2025

# territorio.py

class Territorio:
    def __init__(self, nombre, x_min, x_max, y_min, y_max, tipo):
        """
        tipo sugerido: 'bosque', 'ciudad', 'montaña', ...
        """
        self.nombre = nombre
        self.x_min = x_min
        self.x_max = x_max
        self.y_min = y_min
        self.y_max = y_max
        self.tipo = tipo
        self.muertes = 0

    def contiene(self, x, y):
        return self.x_min <= x <= self.x_max and self.y_min <= y <= self.y_max

    def modificar_pasos(self, persona, pasos):
        """
        En bosque/montaña moverse cuesta más (menos pasos).
        En ciudad no modificamos el movimiento.
        """
        if self.tipo in ("bosque", "montaña"):
            return max(1, pasos - 1)
        return pasos

    def prob_bonus_moneda(self):
        """
        En montaña: más probabilidad de monedas de valor alto.
        """
        if self.tipo == "montaña":
            return 0.5
        return 0.0

    def factor_comercio(self):
        """
        En ciudad: más comercio.
        """
        if self.tipo == "ciudad":
            return 2.0
        return 1.0
