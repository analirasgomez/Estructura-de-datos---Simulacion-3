# 25/11/2025

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
from matplotlib.animation import FuncAnimation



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
    Mapa visual del turno final con:
    - tablero cuadriculado a la izquierda
    - panel de estado de individuos a la derecha
    """
    fig, (ax_grid, ax_info) = plt.subplots(
        1, 2, figsize=(9, 5),
        gridspec_kw={"width_ratios": [3, 1]}
    )

    colores_por_rol = {
        "recolector": "green",
        "guerrero": "red",
        "comerciante": "blue",
        "explorador": "orange",
        "avaro": "purple",
    }

    # === PARTE IZQUIERDA: TABLERO ===
    # territorios (si quieres sombrearlos)
    for t in territorios:
        rect = Rectangle(
            (t.x_min, t.y_min),
            t.x_max - t.x_min + 1,
            t.y_max - t.y_min + 1,
            alpha=0.15
        )
        ax_grid.add_patch(rect)

    # personas vivas (cuadrados con letra del rol)
    for p in personas:
        if not p.viva:
            continue
        color = colores_por_rol.get(p.rol, "gray")
        # cuadrado
        rect = Rectangle((p.x, p.y), 1, 1,
                         facecolor=color, edgecolor="black")
        ax_grid.add_patch(rect)
        # letra en el centro (primera letra del rol)
        letra = p.nombre[0].upper()
        ax_grid.text(
            p.x + 0.5, p.y + 0.5, letra,
            ha="center", va="center",
            color="white", fontsize=10, fontweight="bold"
        )

    # monedas como círculos amarillos
    for m in monedas:
        ax_grid.scatter(
            m["x"] + 0.5, m["y"] + 0.5,
            s=200, marker="o",
            facecolors="yellow", edgecolors="black", linewidths=1.5
        )

    # cuadrícula
    ax_grid.set_xlim(0, ancho)
    ax_grid.set_ylim(0, alto)
    ax_grid.set_xticks(range(ancho + 1))
    ax_grid.set_yticks(range(alto + 1))
    ax_grid.grid(True, which="both", linestyle="--", alpha=0.3)
    ax_grid.set_aspect("equal")
    ax_grid.invert_yaxis()
    ax_grid.set_title("Mapa final")

    # === PARTE DERECHA: ESTADO DE INDIVIDUOS ===
    ax_info.set_title("Estado de Individuos")
    ax_info.axis("off")

    vivos = [p for p in personas if p.viva]
    vivos.sort(key=lambda p: p.id)

    y = 0.95
    dy = 0.08
    for p in vivos:
        ax_info.text(0.0, y, f"Ind {p.id}", transform=ax_info.transAxes,
                     fontsize=9, fontweight="bold")
        y -= dy
        ax_info.text(0.0, y, f"Rol: {p.rol}", transform=ax_info.transAxes,
                     fontsize=8)
        y -= dy
        ax_info.text(0.0, y,
                     f"Estado: VIVO  Pos: ({p.x}, {p.y})",
                     transform=ax_info.transAxes, fontsize=8)
        y -= dy
        ax_info.text(0.0, y, f"Monedas: {p.riqueza}",
                     transform=ax_info.transAxes, fontsize=8)
        y -= dy

        if y < 0.05:
            break  # por si no caben todos

    plt.tight_layout()
    plt.show()

def animar_mapa(historial_posiciones, historial_monedas,
                territorios, ancho, alto, intervalo=1000):
    """
    Reproduce la simulación paso a paso en un mapa tipo tablero + panel,
    parecido a la imagen, usando FuncAnimation.

    intervalo: milisegundos entre fotogramas (1000 = 1 segundo)
    """
    fig, (ax_grid, ax_info) = plt.subplots(
        1, 2, figsize=(9, 5),
        gridspec_kw={"width_ratios": [3, 1]}
    )

    colores_por_rol = {
        "recolector": "green",
        "guerrero": "red",
        "comerciante": "blue",
        "explorador": "orange",
        "avaro": "purple",
    }

    def dibujar_frame(frame_idx):
        ax_grid.clear()
        ax_info.clear()

        personas_frame = historial_posiciones[frame_idx]
        monedas_frame = historial_monedas[frame_idx]

        # ===== TABLERO =====
        # territorios
        for t in territorios:
            rect = Rectangle(
                (t.x_min, t.y_min),
                t.x_max - t.x_min + 1,
                t.y_max - t.y_min + 1,
                alpha=0.15
            )
            ax_grid.add_patch(rect)

        # personas vivas
        vivos = []
        for p in personas_frame:
            if not p["viva"]:
                continue
            vivos.append(p)
            color = colores_por_rol.get(p["rol"], "gray")
            rect = Rectangle((p["x"], p["y"]), 1, 1,
                             facecolor=color, edgecolor="black")
            ax_grid.add_patch(rect)
            letra = p["rol"][0].upper()
            ax_grid.text(
                p["x"] + 0.5, p["y"] + 0.5, letra,
                ha="center", va="center",
                color="white", fontsize=10, fontweight="bold"
            )

        # monedas
        for m in monedas_frame:
            ax_grid.scatter(
                m["x"] + 0.5, m["y"] + 0.5,
                s=200, marker="o",
                facecolors="yellow", edgecolors="black", linewidths=1.5
            )

        ax_grid.set_xlim(0, ancho)
        ax_grid.set_ylim(0, alto)
        ax_grid.set_xticks(range(ancho + 1))
        ax_grid.set_yticks(range(alto + 1))
        ax_grid.grid(True, which="both", linestyle="--", alpha=0.3)
        ax_grid.set_aspect("equal")
        ax_grid.invert_yaxis()
        ax_grid.set_title(f"Turno {frame_idx}")

        # ===== PANEL DE ESTADO =====
        ax_info.set_title("Estado de Individuos")
        ax_info.axis("off")

        # Ordenarlos por id
        vivos.sort(key=lambda p: p["id"])

        # Ajustamos espaciado para que quepan 8
        y = 0.97
        dy = 0.045   # más pequeño: caben más líneas

        for p in vivos:
            ax_info.text(
                0.0, y,
                f"Ind {p['id']}  Rol: {p['rol']}",
                transform=ax_info.transAxes,
                fontsize=8, fontweight="bold"
            )
            y -= dy
            ax_info.text(
                0.0, y,
                f"Estado: VIVO  Pos: ({p['x']}, {p['y']})  Monedas: {p['riqueza']}",
                transform=ax_info.transAxes,
                fontsize=7
            )
            y -= dy


        return []

    anim = FuncAnimation(
        fig,
        dibujar_frame,
        frames=len(historial_posiciones),
        interval=intervalo,
        blit=False,
        repeat=False
    )

    plt.tight_layout()
    plt.show()

