# 25/11/2025

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D


def graficas_roles(historial, roles):
    turnos = historial["turnos"]

    # 1) Número de personas vivas por rol
    plt.figure()
    for rol in roles:
        ys = [d.get(rol, 0) for d in historial["vivos_por_rol"]]
        plt.plot(turnos, ys, label=rol)
    plt.xlabel("Turno")
    plt.ylabel("Personas vivas")
    plt.title("Evolución de personas vivas por rol")
    plt.legend()

    # 2) Riqueza por rol
    plt.figure()
    for rol in roles:
        ys = [d.get(rol, 0) for d in historial["riqueza_por_rol"]]
        plt.plot(turnos, ys, label=rol)
    plt.xlabel("Turno")
    plt.ylabel("Riqueza total por rol")
    plt.title("Riqueza acumulada por rol")
    plt.legend()

    # 3) Porcentaje de muertes por tipo de rol (acumulado)
    plt.figure()
    for rol in roles:
        porcentajes = []
        for muertes in historial["muertes_acum_por_rol"]:
            total = sum(muertes.values())
            if total == 0:
                porcentajes.append(0)
            else:
                porcentajes.append(100 * muertes.get(rol, 0) / total)
        plt.plot(turnos, porcentajes, label=rol)
    plt.xlabel("Turno")
    plt.ylabel("% muertes acumuladas")
    plt.title("Porcentaje de muertes por rol")
    plt.legend()

    plt.show()


def mapa_final(personas, monedas, territorios, ancho, alto):
    """
    Mapa visual del turno final:
    - Cada persona viva = punto coloreado según rol.
    - Cada moneda = punto amarillo.
    - Cada territorio = rectángulo semitransparente.
    """
    fig, ax = plt.subplots()

    # territorios
    for t in territorios:
        rect = Rectangle(
            (t.x_min, t.y_min),
            t.x_max - t.x_min + 1,
            t.y_max - t.y_min + 1,
            alpha=0.2
        )
        ax.add_patch(rect)

    # personas
    colores_por_rol = {
        "recolector": "green",
        "guerrero": "red",
        "comerciante": "blue",
        "explorador": "orange",
        "avaro": "purple",
    }
    for p in personas:
        if not p.viva:
            continue
        ax.scatter(
            p.x + 0.5,
            p.y + 0.5,
            s=30,
            c=colores_por_rol.get(p.rol, "black")
        )

    # monedas
    if monedas:
        xs = [m["x"] + 0.5 for m in monedas]
        ys = [m["y"] + 0.5 for m in monedas]
        ax.scatter(xs, ys, marker="*", s=20, c="yellow")

    # === LEYENDA PARA LOS COLORES DE LOS PUNTOS ===
    handles_roles = [
        Line2D([0], [0], marker='o', linestyle='', color=color, label=rol)
        for rol, color in colores_por_rol.items()
    ]
    handle_monedas = Line2D(
        [0], [0], marker='*', linestyle='', color='yellow', label='Monedas'
    )

    ax.legend(handles=handles_roles + [handle_monedas],
              title="Leyenda",
              loc="upper right")

    ax.set_xlim(0, ancho)
    ax.set_ylim(0, alto)
    ax.set_aspect("equal")
    ax.set_title("Mapa del turno final")
    ax.invert_yaxis()
    plt.show()

# ... (dejas tus funciones anteriores: graficas_roles, mapa_final, etc.)

def animar_mapa(historial_posiciones, territorios, ancho, alto, intervalo=0.2):
    """
    Reproduce la simulación paso a paso en un mapa:
    - historial_posiciones: lista de frames, cada uno es una lista de dicts
      con keys: x, y, rol, viva
    - intervalo: segundos entre fotogramas
    """
    plt.ion()
    fig, ax = plt.subplots()

    for frame_idx, frame in enumerate(historial_posiciones):
        ax.clear()

        # Dibujar territorios
        for t in territorios:
            rect = Rectangle(
                (t.x_min, t.y_min),
                t.x_max - t.x_min + 1,
                t.y_max - t.y_min + 1,
                alpha=0.2,
                label=t.nombre
            )
            ax.add_patch(rect)

        # Personas de este turno
        colores_por_rol = {
            "recolector": "green",
            "guerrero": "red",
            "comerciante": "blue",
            "explorador": "orange",
            "avaro": "purple",
        }

        for p in frame:
            if not p["viva"]:
                continue
            ax.scatter(
                p["x"] + 0.5,
                p["y"] + 0.5,
                s=30,
                c=colores_por_rol.get(p["rol"], "black")
            )

        ax.set_xlim(0, ancho)
        ax.set_ylim(0, alto)
        ax.set_aspect("equal")
        ax.set_title(f"Turno {frame_idx}")
        ax.invert_yaxis()

        plt.pause(intervalo)

    plt.ioff()
    plt.show()
