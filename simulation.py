# 25/11/2025

import random

from persona import Persona, ROLES
from territorio import Territorio
import utils
from visualizacion import graficas_roles, mapa_final, animar_mapa


def ejecutar_simulacion():
    ANCHO, ALTO = 7, 7
    N_PERSONAS = 8
    N_MONEDAS_INICIALES = 20
    TURNOS_MAX = 50

    # Definición de territorios
    territorios = [
        # parte superior izquierda (0–3, 0–3)
        Territorio("Bosque", 0, 3, 0, 3, "bosque"),

        # parte superior derecha (4–6, 0–3)
        Territorio("Ciudad", 4, 6, 0, 3, "ciudad"),

        # parte inferior completa (0–6, 4–6)
        Territorio("Montaña", 0, 6, 4, 6, "montaña"),
    ]

    # Personas
    personas = []
    for _ in range(N_PERSONAS):
        x = random.randrange(ANCHO)
        y = random.randrange(ALTO)
        p = Persona(x, y, turno_nacimiento=0)
        personas.append(p)

    # Monedas
    monedas = utils.crear_monedas_iniciales(
        ANCHO, ALTO, N_MONEDAS_INICIALES, territorios
    )

    # Estructuras para estadísticas
    muertes_por_rol = {rol: 0 for rol in ROLES}
    muertes_por_territorio = {t.nombre: 0 for t in territorios}
    muertes_por_territorio["sin_territorio"] = 0

    historial = {
        "turnos": [],
        "vivos_por_rol": [],
        "riqueza_por_rol": [],
        "muertes_acum_por_rol": [],
    }

    # NUEVO: contadores para la explicación
    eventos_por_tipo = {
        "lluvia": 0,
        "terremoto": 0,
        "plaga": 0,
        "dia_mercado": 0,
        "niebla": 0,
    }
    total_comercios = 0
    total_combates = 0

    # NUEVO: historial de posiciones para el replay
    historial_posiciones = []
    historial_monedas = []      
    # NUEVO: logs por turno (para explicar qué ha pasado)
    logs_turnos = []

    # Bucle principal
    for turno in range(TURNOS_MAX):
        logs_t = []  # texto de lo que pasa este turno

        # 1) Evento aleatorio del mundo
        info_evento = utils.generar_evento(
            personas, monedas, territorios,
            ANCHO, ALTO, turno,
            muertes_por_rol, muertes_por_territorio
        )

        if info_evento["tipo"] != "ninguno":
            eventos_por_tipo[info_evento["tipo"]] += 1
            logs_t.append(f"Evento global: {info_evento['tipo']}.")

        # 2) Movimiento + recogida de monedas
        for p in personas:
            if not p.viva:
                continue
            terr = utils.obtener_territorio_actual(territorios, p.x, p.y)
            p.mover(ANCHO, ALTO, terr)
            utils.recoger_monedas(p, monedas)

        # 3) Agrupar personas por casilla
        celdas = {}
        for p in personas:
            if not p.viva:
                continue
            pos = p.posicion()
            celdas.setdefault(pos, []).append(p)

        # 4) Combate y comercio
        for (x, y), plista in celdas.items():
            terr = utils.obtener_territorio_actual(territorios, x, y)

            # Combate (si no hay niebla)
            if not info_evento["niebla"]:
                log_combate = utils.resolver_combate(
                    plista, turno, territorios,
                    muertes_por_rol, muertes_por_territorio,
                    x, y
                )
                if log_combate is not None:
                    total_combates += 1
                    logs_t.append(log_combate)

            # Comercio (entre vivos)
            vivos = [p for p in plista if p.viva]
            n = len(vivos)
            if n < 2:
                continue

            factor = info_evento["factor_comercio"]
            if terr is not None:
                factor *= terr.factor_comercio()

            for i in range(n):
                for j in range(i + 1, n):
                    if utils.intercambiar(vivos[i], vivos[j], factor_prob=factor):
                        total_comercios += 1
                        logs_t.append(
                            f"Comercio en ({x}, {y}) entre "
                            f"{vivos[i].rol} #{vivos[i].id} y "
                            f"{vivos[j].rol} #{vivos[j].id}."
                        )

        # 5) Estadísticas del turno
        vivos_por_rol, riqueza_por_rol, muertes_acum = \
            utils.calcular_estadisticas_turno(
                personas, ROLES, muertes_por_rol
            )

        historial["turnos"].append(turno)
        historial["vivos_por_rol"].append(vivos_por_rol)
        historial["riqueza_por_rol"].append(riqueza_por_rol)
        historial["muertes_acum_por_rol"].append(muertes_acum)

        # NUEVO: guardar las posiciones de todos para el replay
        frame = []
        for p in personas:
            frame.append({
                "id": p.id,
                "x": p.x,
                "y": p.y,
                "rol": p.rol,
                "viva": p.viva,
                "riqueza": p.riqueza
            })
        historial_posiciones.append(frame)

        # NUEVO: guardar texto de este turno
        logs_turnos.append(logs_t)
        frame_monedas = [{"x": m["x"], "y": m["y"]} for m in monedas]
        historial_monedas.append(frame_monedas)

    # 6) Métricas finales
    metricas = utils.calcular_metricas_finales(
        personas, ROLES, muertes_por_rol, muertes_por_territorio,
        total_comercios, TURNOS_MAX
    )

    print("=== MÉTRICAS FINALES ===")
    print("Rol más rico:", metricas["rol_mas_rico"])
    print("Rol más longevo:", metricas["rol_mas_longevo"])
    print("Rol más violento:", metricas["rol_mas_violento"])
    print("Territorio donde más muertes ocurrieron:",
          metricas["territorio_mas_peligroso"])
    print("Media de comercio por turno:",
          metricas["media_comercio_por_turno"])
    print("Muertes por rol:", metricas["muertes_por_rol"])
    print("Riqueza total por rol:", metricas["riqueza_por_rol"])

    # 7) RESUMEN NARRATIVO ADICIONAL
    print("\n=== RESUMEN NARRATIVO ===")
    total_eventos = sum(eventos_por_tipo.values())
    total_muertes = sum(muertes_por_rol.values())

    print(f"Durante la simulación se han producido {total_eventos} eventos globales.")
    for tipo, n in eventos_por_tipo.items():
        if n > 0:
            print(f" - {tipo}: {n} veces.")

    print(f"\nHa habido {total_combates} combates en total, "
          f"que han resultado en {total_muertes} muertes.")
    print(f"Se han realizado {total_comercios} intercambios comerciales.")

    # Ejemplo de detalle de los últimos turnos
    print("\nAlgunos detalles de los últimos turnos:")
    ultimos = 5
    inicio = max(0, TURNOS_MAX - ultimos)
    for t in range(inicio, TURNOS_MAX):
        print(f"\nTurno {t}:")
        if logs_turnos[t]:
            for linea in logs_turnos[t]:
                print("  -", linea)
        else:
            print("  (turno tranquilo, sin eventos, combates ni comercio)")

    # 8) Gráficas y mapa final
    graficas_roles(historial, ROLES)
    mapa_final(personas, monedas, territorios, ANCHO, ALTO)

    # 9) Replay del mapa (animación)
    print("\nMostrando animación del mapa (reproducción de todos los turnos)...")
    animar_mapa(
        historial_posiciones,
        historial_monedas,
        territorios,
        ANCHO,
        ALTO,
        intervalo=1000   # 1000 ms = 1 segundo entre turnos
    )



if __name__ == "__main__":
    ejecutar_simulacion()
