# 25/11/2025

import random


def obtener_territorio_actual(territorios, x, y):
    for t in territorios:
        if t.contiene(x, y):
            return t
    return None


def crear_monedas_iniciales(ancho, alto, n_monedas, territorios):
    """
    Crea monedas con mayor valor en montañas.
    """
    monedas = []
    for _ in range(n_monedas):
        x = random.randrange(ancho)
        y = random.randrange(alto)
        territorio = obtener_territorio_actual(territorios, x, y)
        if territorio and territorio.tipo == "montaña":
            valor = random.randint(5, 10)
        else:
            valor = random.randint(1, 5)
        monedas.append({"x": x, "y": y, "valor": valor})
    return monedas


def recoger_monedas(persona, monedas):
    """
    La persona recoge todas las monedas de su casilla.
    """
    if not persona.viva:
        return

    x, y = persona.posicion()
    indices = [i for i, m in enumerate(monedas) if m["x"] == x and m["y"] == y]
    for idx in sorted(indices, reverse=True):
        moneda = monedas.pop(idx)
        persona.riqueza += moneda["valor"]


def registrar_muerte(persona, turno, territorios,
                     muertes_por_rol, muertes_por_territorio):
    persona.viva = False
    persona.turno_muerte = turno
    muertes_por_rol[persona.rol] += 1

    territorio = obtener_territorio_actual(territorios, persona.x, persona.y)
    if territorio:
        muertes_por_territorio[territorio.nombre] += 1
        territorio.muertes += 1
    else:
        muertes_por_territorio["sin_territorio"] += 1


def resolver_combate(personas_celda, turno, territorios,
                     muertes_por_rol, muertes_por_territorio,
                     x, y):
    """
    Combate sencillo: si hay al menos un guerrero, se pelea una vez en la casilla.
    Devuelve un texto describiendo el combate o None si no ha pasado nada.
    """
    vivos = [p for p in personas_celda if p.viva]
    if len(vivos) < 2:
        return None

    guerreros = [p for p in vivos if p.rol == "guerrero"]
    if not guerreros:
        return None

    atacante = random.choice(guerreros)
    posibles = [p for p in vivos if p is not atacante]
    if not posibles:
        return None
    defensor = random.choice(posibles)

    prob_ganar = 0.7  # el guerrero suele ganar
    if random.random() < prob_ganar:
        ganador, perdedor = atacante, defensor
    else:
        ganador, perdedor = defensor, atacante

    ganador.kills += 1
    registrar_muerte(perdedor, turno, territorios,
                     muertes_por_rol, muertes_por_territorio)

    texto = (f"En la casilla ({x}, {y}), {ganador.nombre} ({ganador.rol}) "
         f"ha derrotado a {perdedor.nombre} ({perdedor.rol}).")

    return texto


def puede_comerciar(rol, es_receptor):
    """
    es_receptor=True si ese rol es quien recibe la moneda.
    """
    if rol == "guerrero":
        return False
    if rol == "avaro":
        return False
    if rol == "comerciante":
        return True
    if rol == "recolector":
        # solo si gana monedas
        return es_receptor
    if rol == "explorador":
        # rara vez comercia
        return random.random() < 0.2
    return True


def intercambiar(persona1, persona2, factor_prob=1.0):
    """
    persona1 pide 1 moneda a persona2 a cambio de un "servicio".
    Devuelve True si el intercambio se realiza.
    """
    if not (persona1.viva and persona2.viva):
        return False

    # reglas de cada rol
    if not puede_comerciar(persona1.rol, es_receptor=True):
        return False
    if not puede_comerciar(persona2.rol, es_receptor=False):
        return False
    if persona2.riqueza < 1:
        return False

    base = 0.5
    if persona1.rol == "comerciante" or persona2.rol == "comerciante":
        base = 0.9

    if persona1.rol == "explorador" or persona2.rol == "explorador":
        base = min(base, 0.2)

    prob = max(0.0, min(1.0, base * factor_prob))
    if random.random() < prob:
        # intercambio
        persona2.riqueza -= 1
        persona1.riqueza += 1
        persona1.comercios += 1
        persona2.comercios += 1
        # el "objeto virtual" lo dejamos como texto si quieres loguearlo
        # servicio = random.choice(["poción", "información", "paso seguro"])
        return True

    return False


def generar_evento(personas, monedas, territorios,
                   ancho, alto, turno,
                   muertes_por_rol, muertes_por_territorio):
    """
    Cada turno hay un 5% de probabilidad de evento.
    Devuelve un diccionario con info del evento de este turno.
    """
    info = {"tipo": "ninguno", "niebla": False, "factor_comercio": 1.0}

    if random.random() >= 0.05:
        return info

    tipo = random.choice(["lluvia", "terremoto", "plaga", "dia_mercado", "niebla"])
    info["tipo"] = tipo

    if tipo == "lluvia":
        # Lluvia de monedas: 10 monedas extra
        for _ in range(10):
            x = random.randrange(ancho)
            y = random.randrange(alto)
            territorio = obtener_territorio_actual(territorios, x, y)
            if territorio and territorio.tipo == "montaña":
                valor = random.randint(5, 10)
            else:
                valor = random.randint(1, 5)
            monedas.append({"x": x, "y": y, "valor": valor})

    elif tipo == "terremoto":
        # Todos se mueven 3 posiciones a izquierda o derecha
        dx = random.choice([-3, 3])
        for p in personas:
            if not p.viva:
                continue
            p.x = (p.x + dx) % ancho

    elif tipo == "plaga":
        # Una persona aleatoria muere
        vivos = [p for p in personas if p.viva]
        if vivos:
            victima = random.choice(vivos)
            registrar_muerte(victima, turno, territorios,
                             muertes_por_rol, muertes_por_territorio)

    elif tipo == "dia_mercado":
        # Comercio 3 veces más probable
        info["factor_comercio"] = 3.0

    elif tipo == "niebla":
        # No hay combate este turno
        info["niebla"] = True

    return info


def calcular_estadisticas_turno(personas, roles, muertes_por_rol_acum):
    vivos_por_rol = {r: 0 for r in roles}
    riqueza_por_rol = {r: 0 for r in roles}

    for p in personas:
        if not p.viva:
            continue
        vivos_por_rol[p.rol] += 1
        riqueza_por_rol[p.rol] += p.riqueza

    muertes_acum = dict(muertes_por_rol_acum)  # copia
    return vivos_por_rol, riqueza_por_rol, muertes_acum


def calcular_metricas_finales(personas, roles,
                              muertes_por_rol, muertes_por_territorio,
                              total_comercios, turnos_totales):
    riqueza_por_rol = {r: 0 for r in roles}
    kills_por_rol = {r: 0 for r in roles}
    edades_por_rol = {r: [] for r in roles}

    for p in personas:
        riqueza_por_rol[p.rol] += p.riqueza
        kills_por_rol[p.rol] += p.kills
        fin = p.turno_muerte if p.turno_muerte is not None else turnos_totales
        edades_por_rol[p.rol].append(fin - p.turno_nacimiento)

    rol_mas_rico = max(roles, key=lambda r: riqueza_por_rol[r])
    rol_mas_violento = max(roles, key=lambda r: kills_por_rol[r])

    media_edad_por_rol = {
        r: (sum(edades_por_rol[r]) / len(edades_por_rol[r])
            if edades_por_rol[r] else 0)
        for r in roles
    }
    rol_mas_longevo = max(roles, key=lambda r: media_edad_por_rol[r])

    territorio_mas_peligroso = max(
        muertes_por_territorio,
        key=lambda k: muertes_por_territorio[k]
    )

    media_comercio_por_turno = (
        total_comercios / turnos_totales if turnos_totales > 0 else 0
    )

    return {
        "rol_mas_rico": rol_mas_rico,
        "rol_mas_longevo": rol_mas_longevo,
        "rol_mas_violento": rol_mas_violento,
        "territorio_mas_peligroso": territorio_mas_peligroso,
        "media_comercio_por_turno": media_comercio_por_turno,
        "riqueza_por_rol": riqueza_por_rol,
        "muertes_por_rol": muertes_por_rol,
    }
