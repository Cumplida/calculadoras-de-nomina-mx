"""Calculadoras de nómina de México: ISR de sueldos (LISR 96) con subsidio para el empleo, aguinaldo, prima vacacional,
PTU, finiquito y liquidación, y cuotas obrero-patronales del IMSS e INFONAVIT. Cada resultado trae su procedimiento paso a
paso y el fundamento de cada paso. Sin dependencias: sólo la biblioteca estándar.

Las tarifas, el subsidio, la UMA, los salarios mínimos y los porcentajes de las cuotas vienen de datos-fiscales-mx
(https://github.com/Cumplida/datos-fiscales-mx), con su fuente oficial en cada registro. Lo que no se ha publicado no se
supone: el resultado dice «por publicarse».

Cálculo con los datos que usted escribe; no sustituye la revisión de su contador.

Licencia MIT. https://github.com/Cumplida/calculadoras-de-nomina-mx
"""

from __future__ import annotations

import datetime as _dt
import json as _json
import pathlib as _pathlib
from decimal import ROUND_HALF_UP, Decimal

__version__ = "0.1.0"

AVISO = "Cálculo con los datos que usted escribe; no sustituye la revisión de su contador."
_DATOS = _pathlib.Path(__file__).resolve().parent / "datos"


def _cargar(nombre):
    return _json.loads((_DATOS / f"{nombre}.json").read_text(encoding="utf-8"))


TARIFAS = _cargar("tarifas-isr")
SUBSIDIO = _cargar("subsidio-para-el-empleo")
UMA = _cargar("uma")
SALARIOS_MINIMOS = _cargar("salarios-minimos")
CUOTAS = _cargar("cuotas-imss")
FUNDAMENTOS = _cargar("fundamentos")["fundamentos"]

PERIODOS = {"diario": ("diaria", 1), "semanal": ("semanal", 7), "decenal": ("decenal", 10),
            "quincenal": ("quincenal", 15), "mensual": ("mensual", None)}
ZONAS = {"general": "Zona del Salario Mínimo General (ZSMG)", "frontera": "Zona Libre de la Frontera Norte (ZLFN)"}
METODOS = ("articulo-96", "reglamento-174")
CENT = Decimal("0.01")


class PorPublicarse(ValueError):
    """Falta un dato oficial que todavía no se publica (por ejemplo, la tarifa o la UMA de 2027)."""


# ------------------------------------------------------------------------------------------------ utilidades

def _d(x, nombre="valor", minimo=Decimal(0)):
    try:
        v = Decimal(str(x).replace(",", "").strip())
    except Exception:
        raise ValueError(f"{nombre}: escriba un número; se recibió {x!r}.") from None
    if not v.is_finite():
        raise ValueError(f"{nombre}: escriba un número; se recibió {x!r}.")
    if minimo is not None and v < minimo:
        raise ValueError(f"{nombre}: no puede ser menor que {minimo}.")
    if v > Decimal("1000000000"):
        raise ValueError(f"{nombre}: el número es demasiado grande.")
    return v


def _r(x):
    return Decimal(x).quantize(CENT, rounding=ROUND_HALF_UP)


def _n(x):
    """Decimal → número con dos decimales (para el resultado)."""
    return float(_r(x))


def _anio_mes(anio, mes):
    try:
        anio, mes = int(anio), int(mes)
    except Exception:
        raise ValueError("Año y mes deben ser números.") from None
    if anio not in (2026, 2027):
        raise ValueError("Año: estas calculadoras traen 2026 y lo publicado para 2027.")
    if not 1 <= mes <= 12:
        raise ValueError("Mes: de 1 a 12.")
    return anio, mes


def _paso(pasos, concepto, valor, fundamento=None, detalle=None):
    p = {"concepto": concepto, "valor": valor}
    if detalle:
        p["detalle"] = detalle
    if fundamento:
        p["fundamento"] = fundamento if isinstance(fundamento, list) else [fundamento]
    pasos.append(p)


def _fundamentos(claves):
    vistos, salida = set(), []
    for c in claves:
        if c not in vistos:
            vistos.add(c)
            salida.append({"clave": c, **FUNDAMENTOS[c]})
    return salida


def _pesos(x):
    return f"{_r(x):,.2f}"


# ------------------------------------------------------------------------------------------------ datos oficiales

def uma_vigente(anio, mes):
    """UMA que rige el día 1 del mes. La de un año rige del 1 de febrero al 31 de enero siguiente."""
    dia = _dt.date(int(anio), int(mes), 1).isoformat()
    for r in UMA["registros"]:
        if r["vigente_desde"] <= dia <= r["vigente_hasta"]:
            return {"anio": r["anio"], "diaria": Decimal(r["diario_mxn"]), "mensual": Decimal(r["mensual_mxn"]),
                    "fuente": f"UMA {r['anio']}, DOF del {r['fecha_de_publicacion']}", "url": r["url"]}
    return None


def salario_minimo(anio, zona="general"):
    if zona not in ZONAS:
        raise ValueError("Zona: «general» o «frontera».")
    for r in SALARIOS_MINIMOS["registros"]:
        if r["anio"] == int(anio) and r["zona"] == ZONAS[zona]:
            return Decimal(r["diario_mxn"])
    return None


def tarifa(anio, periodo="mensual"):
    if periodo not in PERIODOS:
        raise ValueError("Periodo: diario, semanal, decenal, quincenal o mensual.")
    nombre = PERIODOS[periodo][0]
    filas = [r for r in TARIFAS["registros"] if r["ejercicio"] == int(anio) and r["tarifa"] == nombre]
    return sorted(filas, key=lambda r: r["renglon"]) or None


def subsidio_vigente(anio, mes):
    dia = _dt.date(int(anio), int(mes), 1).isoformat()
    for r in SUBSIDIO["registros"]:
        if r["vigente_desde"] <= dia <= r["vigente_hasta"]:
            return r
    return None


def dias_de_vacaciones(anios):
    """Días de vacaciones por años de servicio cumplidos (LFT 76, texto vigente desde el 28 de diciembre de 2022)."""
    n = int(anios)
    if n < 1:
        return 0
    if n <= 5:
        return 10 + 2 * n
    return 22 + 2 * ((n - 6) // 5)


def tabla_de_vacaciones(hasta=35):
    filas, n = [], 1
    while n <= hasta:
        d = dias_de_vacaciones(n)
        m = n
        while m + 1 <= hasta and dias_de_vacaciones(m + 1) == d:
            m += 1
        filas.append({"desde": n, "hasta": m, "dias": d})
        n = m + 1
    return filas


# ------------------------------------------------------------------------------------------------ ISR con tarifa

def isr_con_tarifa(base, anio, periodo="mensual"):
    """Aplica la tarifa del Anexo 8 al ingreso del periodo. Devuelve el renglón y la cuenta."""
    filas = tarifa(anio, periodo)
    if not filas:
        raise PorPublicarse(f"La tarifa del ISR de {anio} (Anexo 8 de la RMF para {anio}) todavía no se publica en el DOF.")
    base = _r(base)
    if base < Decimal("0.01"):
        return {"base": 0.0, "renglon": None, "limite_inferior": 0.0, "excedente": 0.0, "tasa": 0.0,
                "impuesto_marginal": 0.0, "cuota_fija": 0.0, "isr": 0.0, "_isr": Decimal(0)}
    fila = None
    for r in filas:
        if Decimal(r["limite_inferior_mxn"]) <= base:
            fila = r
    li, cf, tasa = Decimal(fila["limite_inferior_mxn"]), Decimal(fila["cuota_fija_mxn"]), Decimal(fila["tasa_excedente_pct"])
    exc = base - li
    marginal = _r(exc * tasa / 100)
    isr = cf + marginal
    return {"base": float(base), "renglon": fila["renglon"], "limite_inferior": float(li), "excedente": _n(exc),
            "tasa": float(tasa), "impuesto_marginal": float(marginal), "cuota_fija": float(cf), "isr": _n(isr),
            "_isr": isr}


def _subsidio(base, anio, mes, periodo):
    """Subsidio para el empleo del periodo, según el decreto vigente. Devuelve None si no está publicado."""
    reg = subsidio_vigente(anio, mes)
    if reg is None:
        return None
    pct, uma_m = Decimal(reg["porcentaje_de_la_uma_mensual"]), Decimal(reg["uma_mensual_mxn"])
    tope = Decimal(reg["ingreso_mensual_maximo_mxn"])
    mensual_exacto = uma_m * pct / 100
    dias = PERIODOS[periodo][1]
    if dias is None:
        mensual_base = _r(base)
        monto = _r(mensual_exacto)
    else:
        mensual_base = _r(Decimal(base) / dias * Decimal("30.4"))
        monto = min(_r(mensual_exacto * dias / Decimal("30.4")), _r(mensual_exacto))
    aplica = mensual_base <= tope
    return {"aplica": aplica, "monto": monto if aplica else Decimal(0), "porcentaje": pct, "uma_mensual": uma_m,
            "tope": tope, "ingreso_mensual": mensual_base, "dias": dias, "mensual": _r(mensual_exacto),
            "transitorio": reg["vigente_desde"] == "2026-01-01" and reg["vigente_hasta"] == "2026-01-31"}


def _neto_del_mes(base, anio, mes):
    """ISR del mes con la tarifa mensual menos el subsidio (sin bajar de cero). Para comparar con y sin un pago."""
    t = isr_con_tarifa(base, anio, "mensual")
    s = _subsidio(base, anio, mes, "mensual")
    sub = s["monto"] if s else Decimal(0)
    return t, s, max(Decimal(0), t["_isr"] - sub)


# ------------------------------------------------------------------------------------------------ 1. ISR de un sueldo

def isr_sueldo(ingreso, periodo="mensual", anio=2026, mes=12, solo_salario_minimo=False):
    """Retención del ISR de un pago de sueldo del periodo (LISR 96, Anexo 8, regla 3.12.2) con el subsidio para el empleo."""
    anio, mes = _anio_mes(anio, mes)
    if periodo not in PERIODOS:
        raise ValueError("Periodo: diario, semanal, decenal, quincenal o mensual.")
    ingreso = _d(ingreso, "Ingreso del periodo")
    pasos, avisos = [], []
    claves = ["lisr-96", "anexo-8"] + (["rmf-3-12-2"] if periodo != "mensual" else [])
    _paso(pasos, "Ingreso gravado del periodo", _n(ingreso), "lisr-96",
          "Sueldo y demás percepciones gravadas del periodo, sin las partes exentas.")
    if solo_salario_minimo:
        _paso(pasos, "Retención", 0.0, "lisr-96",
              "No se retiene a quien en el mes únicamente percibe un salario mínimo general (artículo 96, primer párrafo).")
        return {"ingreso": _n(ingreso), "periodo": periodo, "anio": anio, "mes": mes, "isr_tarifa": 0.0, "subsidio": 0.0,
                "isr_a_retener": 0.0, "subsidio_no_entregado": 0.0, "tarifa": None, "pasos": pasos, "avisos": avisos,
                "fundamento": _fundamentos(claves), "aviso": AVISO}
    t = isr_con_tarifa(ingreso, anio, periodo)
    nombre = {"diario": "diaria", "semanal": "de 7 días", "decenal": "de 10 días", "quincenal": "de 15 días",
              "mensual": "mensual"}[periodo]
    _paso(pasos, f"Renglón {t['renglon']} de la tarifa {nombre} de {anio}", t["limite_inferior"], "anexo-8",
          "Límite inferior del renglón en que cae el ingreso.")
    _paso(pasos, "Excedente sobre el límite inferior", t["excedente"])
    _paso(pasos, f"Impuesto marginal ({t['tasa']:.2f} % del excedente)", t["impuesto_marginal"], "anexo-8")
    _paso(pasos, "Cuota fija del renglón", t["cuota_fija"], "anexo-8")
    _paso(pasos, "ISR según tarifa", t["isr"], "lisr-96", "Impuesto marginal más cuota fija.")
    s = _subsidio(ingreso, anio, mes, periodo)
    if s is None:
        raise PorPublicarse(f"El subsidio para el empleo de {anio} todavía no se publica en el DOF.")
    claves += ["subsidio"] + (["subsidio-t2"] if s["transitorio"] else [])
    if s["dias"]:
        _paso(pasos, "Ingreso llevado a mes (para el tope del subsidio)", _n(s["ingreso_mensual"]), None,
              f"Ingreso entre {s['dias']} días por 30.4. Criterio de esta calculadora: el decreto mide el tope con los "
              "ingresos del mes; en un pago menor a un mes esos ingresos aún no se conocen y aquí se estiman llevando "
              "el pago a mes. Revise el tope con los ingresos reales del mes al cerrarlo.")
    if s["aplica"]:
        det = (f"UMA mensual {_pesos(s['uma_mensual'])} por {s['porcentaje']} % = {_pesos(s['mensual'])} al mes"
               + (f"; entre 30.4 por {s['dias']} días" if s["dias"] else "") + ".")
        _paso(pasos, "Subsidio para el empleo", _n(s["monto"]), ["subsidio"] + (["subsidio-t2"] if s["transitorio"] else []), det)
    else:
        _paso(pasos, "Subsidio para el empleo", 0.0, "subsidio",
              f"El ingreso del mes ({_pesos(s['ingreso_mensual'])}) excede de {_pesos(s['tope'])}: no hay subsidio.")
    neto = t["_isr"] - s["monto"]
    retener = max(Decimal(0), neto)
    no_entregado = max(Decimal(0), -neto)
    _paso(pasos, "ISR a retener", _n(retener), ["lisr-96", "subsidio"],
          "ISR según tarifa menos subsidio" + ("; el subsidio que excede al impuesto no se entrega ni se aplica después."
                                               if no_entregado > 0 else "."))
    if no_entregado > 0:
        avisos.append(f"El subsidio excede al impuesto en {_pesos(no_entregado)}: esa diferencia no se entrega a la persona "
                      "ni se aplica contra impuestos posteriores (decreto, artículo Segundo, segundo párrafo).")
    return {"ingreso": _n(ingreso), "periodo": periodo, "anio": anio, "mes": mes, "tarifa": {k: v for k, v in t.items() if k != "_isr"},
            "isr_tarifa": t["isr"], "subsidio": _n(s["monto"]), "isr_a_retener": _n(retener),
            "subsidio_no_entregado": _n(no_entregado), "pasos": pasos, "avisos": avisos,
            "fundamento": _fundamentos(claves), "aviso": AVISO}


# ------------------------------------------------------------------------------------------------ ISR de un pago anual

def _isr_pago_extraordinario(gravado, sueldo_mensual, anio, mes, metodo, pasos, claves, nombre):
    """ISR de un pago gravado (aguinaldo, prima vacacional, PTU) por el artículo 96 o por el 174 del Reglamento."""
    if metodo not in METODOS:
        raise ValueError("Método: «articulo-96» o «reglamento-174».")
    if tarifa(anio, "mensual") is None:
        return None
    gravado, sueldo = _r(gravado), _r(sueldo_mensual)
    if metodo == "articulo-96":
        claves += ["lisr-96", "anexo-8", "subsidio"]
        t1, s1, n1 = _neto_del_mes(sueldo + gravado, anio, mes)
        t0, s0, n0 = _neto_del_mes(sueldo, anio, mes)
        _paso(pasos, f"Sueldo del mes más {nombre} gravado", _n(sueldo + gravado), "lisr-96",
              "El artículo 96 grava la totalidad de los ingresos del mes.")
        _paso(pasos, "ISR del mes con el pago (tarifa menos subsidio)", _n(n1), ["anexo-8", "subsidio"],
              f"Tarifa {_pesos(t1['_isr'])}, subsidio {_pesos(s1['monto'] if s1 else 0)}.")
        _paso(pasos, "ISR del mes sin el pago (tarifa menos subsidio)", _n(n0), ["anexo-8", "subsidio"],
              f"Tarifa {_pesos(t0['_isr'])}, subsidio {_pesos(s0['monto'] if s0 else 0)}.")
        isr = n1 - n0
        _paso(pasos, f"ISR que corresponde al {nombre}", _n(isr), "lisr-96", "Diferencia de los dos renglones anteriores.")
        return {"metodo": metodo, "isr": _n(isr), "tasa": None}
    claves += ["rlisr-174", "lisr-96", "anexo-8"]
    if gravado <= 0:
        _paso(pasos, f"ISR del {nombre}", 0.0, "rlisr-174", "No hay parte gravada.")
        return {"metodo": metodo, "isr": 0.0, "tasa": 0.0}
    f1 = _r(gravado / 365 * Decimal("30.4"))
    _paso(pasos, "I. Parte gravada entre 365 por 30.4", _n(f1), "rlisr-174")
    t2 = isr_con_tarifa(f1 + sueldo, anio, "mensual")
    _paso(pasos, "II. ISR de esa cantidad más el sueldo mensual (tarifa del artículo 96)", t2["isr"], ["rlisr-174", "anexo-8"],
          f"Base {_pesos(f1 + sueldo)}.")
    t0 = isr_con_tarifa(sueldo, anio, "mensual")
    f3 = t2["_isr"] - t0["_isr"]
    _paso(pasos, "III. Menos el ISR del sueldo mensual solo", _n(f3), "rlisr-174", f"ISR del sueldo: {_pesos(t0['_isr'])}.")
    tasa = f3 / f1 * 100 if f1 > 0 else Decimal(0)
    _paso(pasos, "V. Tasa: III entre I, por cien", float(tasa.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)), "rlisr-174",
          "En por ciento, a cuatro decimales en pantalla; la cuenta usa la tasa completa.")
    isr = _r(gravado * f3 / f1) if f1 > 0 else Decimal(0)
    _paso(pasos, f"IV. ISR del {nombre}: parte gravada por la tasa", _n(isr), "rlisr-174")
    return {"metodo": metodo, "isr": _n(isr), "tasa": float(tasa.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))}


def _exencion(monto, veces_uma, anio, mes, pasos, claves, nombre):
    u = uma_vigente(anio, mes)
    if u is None:
        return None, None
    tope = _r(u["diaria"] * veces_uma)
    exento = min(_r(monto), tope)
    claves += ["lisr-93-xiv", "desindexacion", "uma"]
    _paso(pasos, f"Tope exento: {veces_uma} UMA de {u['diaria']:.2f}", float(tope), ["lisr-93-xiv", "desindexacion", "uma"],
          f"{u['fuente']}. La ley dice «salario mínimo»; el decreto de desindexación lo refiere a la UMA. El tope es por año de calendario y por concepto.")
    _paso(pasos, f"{nombre[0].upper() + nombre[1:]} exento", float(exento), "lisr-93-xiv")
    _paso(pasos, f"{nombre[0].upper() + nombre[1:]} gravado", _n(_r(monto) - exento), "lisr-93-xiv")
    return exento, u


def _resultado_extra(base, monto, exento, isr, anio, mes, pasos, avisos, claves):
    if exento is None:
        avisos.append(f"La UMA que rige en {mes:02d}/{anio} todavía no se publica: no se calcula la parte exenta ni el ISR "
                      "(por publicarse).")
    elif isr is None:
        avisos.append(f"La tarifa del ISR de {anio} todavía no se publica en el DOF: el ISR queda por publicarse.")
    r = dict(base)
    r.update({"monto": _n(monto), "exento": None if exento is None else _n(exento),
              "gravado": None if exento is None else _n(_r(monto) - exento),
              "isr": None if isr is None else isr["isr"], "tasa": None if isr is None else isr["tasa"],
              "metodo": None if isr is None else isr["metodo"],
              "neto": None if isr is None else _n(_r(monto) - Decimal(str(isr["isr"]))),
              "pasos": pasos, "avisos": avisos, "fundamento": _fundamentos(claves), "aviso": AVISO})
    return r


def aguinaldo(salario_diario, dias_trabajados=365, dias_de_aguinaldo=15, sueldo_mensual=None, anio=2026, mes=12,
              metodo="articulo-96"):
    """Aguinaldo (proporcional si no se trabajó el año), su parte exenta (30 UMA) y su ISR."""
    anio, mes = _anio_mes(anio, mes)
    sd = _d(salario_diario, "Salario diario")
    dias_anio = 366 if _bisiesto(anio) else 365
    trab = _d(dias_trabajados, "Días trabajados en el año")
    if trab > dias_anio:
        raise ValueError(f"Días trabajados: no pueden ser más de {dias_anio}.")
    da = _d(dias_de_aguinaldo, "Días de aguinaldo")
    if da < 15:
        raise ValueError("Días de aguinaldo: la LFT da por lo menos quince (artículo 87).")
    sueldo = _d(sueldo_mensual, "Sueldo mensual") if sueldo_mensual not in (None, "") else _r(sd * 30)
    pasos, avisos, claves = [], [], ["lft-87"]
    monto = _r(sd * da * trab / dias_anio)
    _paso(pasos, "Aguinaldo", float(monto), "lft-87",
          f"Salario diario {_pesos(sd)} por {da} días" + (f", por {trab} de {dias_anio} días trabajados" if trab < dias_anio else "") + ".")
    exento, _u = _exencion(monto, 30, anio, mes, pasos, claves, "aguinaldo")
    isr = None
    if exento is not None:
        isr = _isr_pago_extraordinario(monto - exento, sueldo, anio, mes, metodo, pasos, claves, "aguinaldo")
    return _resultado_extra({"salario_diario": _n(sd), "dias_trabajados": float(trab), "sueldo_mensual": _n(sueldo),
                             "anio": anio, "mes": mes}, monto, exento, isr, anio, mes, pasos, avisos, claves)


def prima_vacacional(salario_diario, anios_de_servicio=1, porcentaje=25, dias_por_contrato=None, sueldo_mensual=None,
                     anio=2026, mes=12, metodo="articulo-96"):
    """Prima vacacional de un periodo de vacaciones (LFT 76 y 80), su parte exenta (15 UMA) y su ISR."""
    anio, mes = _anio_mes(anio, mes)
    sd = _d(salario_diario, "Salario diario")
    n = int(_d(anios_de_servicio, "Años de servicio"))
    pct = _d(porcentaje, "Porcentaje de prima")
    if pct < 25:
        raise ValueError("Porcentaje de prima: la LFT da por lo menos 25 % (artículo 80).")
    pasos, avisos, claves = [], [], ["lft-76", "lft-80"]
    if dias_por_contrato in (None, ""):
        if n < 1:
            raise ValueError("Años de servicio: las vacaciones del artículo 76 se generan al cumplir un año; para menos, "
                             "use el finiquito (parte proporcional, artículo 79).")
        dv = Decimal(dias_de_vacaciones(n))
        _paso(pasos, f"Días de vacaciones con {n} año{'s' if n != 1 else ''} de servicio", float(dv), "lft-76")
    else:
        dv = _d(dias_por_contrato, "Días de vacaciones")
        _paso(pasos, "Días de vacaciones (los que usted escribió)", float(dv), "lft-76",
              f"La LFT da {dias_de_vacaciones(n)} con {n} año(s); un contrato puede dar más." if n >= 1 else None)
    vac = _r(sd * dv)
    _paso(pasos, "Salario de las vacaciones", float(vac), "lft-76", f"{_pesos(sd)} por {dv} días.")
    monto = _r(vac * pct / 100)
    _paso(pasos, f"Prima vacacional ({pct} %)", float(monto), "lft-80")
    exento, _u = _exencion(monto, 15, anio, mes, pasos, claves, "prima vacacional")
    isr = None
    if exento is not None:
        sueldo = _d(sueldo_mensual, "Sueldo mensual") if sueldo_mensual not in (None, "") else _r(sd * 30)
        isr = _isr_pago_extraordinario(monto - exento, sueldo, anio, mes, metodo, pasos, claves, "prima vacacional")
    return _resultado_extra({"salario_diario": _n(sd), "anios_de_servicio": n, "dias_de_vacaciones": float(dv),
                             "salario_de_vacaciones": float(vac), "porcentaje": float(pct), "anio": anio, "mes": mes},
                            monto, exento, isr, anio, mes, pasos, avisos, claves)


def ptu(monto, sueldo_mensual, anio=2026, mes=5, metodo="articulo-96"):
    """PTU que recibe una persona: parte exenta (15 UMA) y su ISR. El reparto entre trabajadores no se calcula aquí."""
    anio, mes = _anio_mes(anio, mes)
    m = _d(monto, "PTU")
    sueldo = _d(sueldo_mensual, "Sueldo mensual")
    pasos, avisos, claves = [], [], []
    _paso(pasos, "PTU que recibe la persona", _n(m))
    exento, _u = _exencion(m, 15, anio, mes, pasos, claves, "PTU")
    isr = None
    if exento is not None:
        isr = _isr_pago_extraordinario(_r(m) - exento, sueldo, anio, mes, metodo, pasos, claves, "PTU")
    return _resultado_extra({"sueldo_mensual": _n(sueldo), "anio": anio, "mes": mes}, m, exento, isr, anio, mes, pasos,
                            avisos, claves)


# ------------------------------------------------------------------------------------------------ finiquito

def _bisiesto(a):
    return a % 4 == 0 and (a % 100 != 0 or a % 400 == 0)


def _fecha(x, nombre):
    if isinstance(x, _dt.date):
        return x
    try:
        return _dt.date.fromisoformat(str(x))
    except Exception:
        raise ValueError(f"{nombre}: escriba la fecha como AAAA-MM-DD.") from None


def _mas_anios(d, n):
    try:
        return d.replace(year=d.year + n)
    except ValueError:  # 29 de febrero
        return d.replace(year=d.year + n, month=3, day=1)


def _mas_meses(d, n):
    m = d.month - 1 + n
    a, m = d.year + m // 12, m % 12 + 1
    dias = [31, 29 if _bisiesto(a) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]
    if d.day > dias:
        return _dt.date(a, m, dias) + _dt.timedelta(days=1)
    return _dt.date(a, m, d.day)


def antiguedad(fecha_de_ingreso, fecha_de_baja):
    """Años cumplidos, días desde el último aniversario y años con fracción (días / 365), contando el día de la baja."""
    ini, baja = _fecha(fecha_de_ingreso, "Fecha de ingreso"), _fecha(fecha_de_baja, "Fecha de baja")
    if baja < ini:
        raise ValueError("La fecha de baja no puede ser anterior a la de ingreso.")
    fin = baja + _dt.timedelta(days=1)
    n = 0
    while _mas_anios(ini, n + 1) <= fin:
        n += 1
    aniv = _mas_anios(ini, n)
    dias = (fin - aniv).days
    mas_de_seis = _mas_meses(aniv, 6) < fin
    return {"anios": n, "dias_desde_aniversario": dias, "ultimo_aniversario": aniv.isoformat(),
            "anios_con_fraccion": Decimal(n) + Decimal(dias) / 365, "anios_para_exencion": n + (1 if mas_de_seis else 0),
            "dias_totales": (fin - ini).days}


def finiquito(fecha_de_ingreso, fecha_de_baja, salario_diario, salario_diario_integrado=None, zona="general",
              dias_de_salario_pendientes=0, dias_de_vacaciones_pendientes=0, porcentaje_prima_vacacional=25,
              dias_de_aguinaldo=15, aguinaldo_ya_pagado=False, otros_sueldos_del_mes=0, ultimo_sueldo_mensual=None,
              prima_de_antiguedad=False, tres_meses=False, veinte_dias_por_anio=False):
    """Finiquito (partes proporcionales) y, si usted lo marca, conceptos de separación: prima de antigüedad, tres meses y
    veinte días por año. Sólo la aritmética con los datos que usted da: no dice si procede cada concepto."""
    ini, baja = _fecha(fecha_de_ingreso, "Fecha de ingreso"), _fecha(fecha_de_baja, "Fecha de baja")
    anio, mes = _anio_mes(baja.year, baja.month)
    sd = _d(salario_diario, "Salario diario")
    sdi = _d(salario_diario_integrado, "Salario diario integrado") if salario_diario_integrado not in (None, "") else sd
    if sdi < sd:
        raise ValueError("El salario diario integrado no puede ser menor que el salario diario.")
    a = antiguedad(ini, baja)
    pasos, avisos, claves = [], [], []
    conceptos = []

    def concepto(clave, nombre, monto, exento, fund, detalle):
        conceptos.append({"clave": clave, "concepto": nombre, "monto": _n(monto),
                          "exento": None if exento is None else _n(exento),
                          "gravado": None if exento is None else _n(_r(monto) - exento), "fundamento": fund,
                          "detalle": detalle})

    _paso(pasos, "Antigüedad", f"{a['anios']} años y {a['dias_desde_aniversario']} días",
          detalle=f"Del {ini.isoformat()} al {baja.isoformat()}, contando el día de la baja; con fracción, "
                  f"{a['anios_con_fraccion']:.4f} años (días entre 365).")
    u = uma_vigente(anio, mes)
    sm = salario_minimo(anio, zona)
    if u is None or sm is None:
        raise PorPublicarse(f"La UMA o el salario mínimo que rigen en {mes:02d}/{anio} todavía no se publican: por publicarse.")
    # Salarios pendientes
    sp = _r(sd * _d(dias_de_salario_pendientes, "Días de salario pendientes"))
    if sp > 0:
        concepto("salarios", "Salarios pendientes", sp, Decimal(0), ["lisr-96"], f"{_pesos(sd)} por {dias_de_salario_pendientes} días.")
    # Aguinaldo proporcional
    dias_anio = 366 if _bisiesto(anio) else 365
    inicio_anio = max(ini, _dt.date(anio, 1, 1))
    trab = (baja - inicio_anio).days + 1
    da = _d(dias_de_aguinaldo, "Días de aguinaldo")
    if not aguinaldo_ya_pagado:
        ag = _r(sd * da * trab / dias_anio)
        ex_ag = min(ag, _r(u["diaria"] * 30))
        concepto("aguinaldo", "Aguinaldo proporcional", ag, ex_ag, ["lft-87", "lisr-93-xiv"],
                 f"{_pesos(sd)} por {da} días por {trab} de {dias_anio} días del año; exento hasta 30 UMA ({_pesos(u['diaria'] * 30)}).")
        claves += ["lft-87", "lisr-93-xiv", "desindexacion", "uma"]
    # Vacaciones proporcionales y pendientes
    dv_anio = dias_de_vacaciones(a["anios"] + 1)
    vac_prop_dias = Decimal(dv_anio) * Decimal(a["dias_desde_aniversario"]) / 365
    vpd = _d(dias_de_vacaciones_pendientes, "Días de vacaciones pendientes")
    vac_dias = vac_prop_dias + vpd
    vac = _r(sd * vac_dias)
    if vac > 0:
        concepto("vacaciones", "Vacaciones (proporcionales y pendientes)", vac, Decimal(0), ["lft-76", "lft-79"],
                 f"{dv_anio} días del año de servicio en curso por {a['dias_desde_aniversario']} de 365 días"
                 f" = {vac_prop_dias:.4f} días" + (f", más {vpd} pendientes" if vpd else "") + f", por {_pesos(sd)}.")
        claves += ["lft-76", "lft-79"]
    pct = _d(porcentaje_prima_vacacional, "Porcentaje de prima vacacional")
    pv = _r(vac * pct / 100)
    if pv > 0:
        ex_pv = min(pv, _r(u["diaria"] * 15))
        concepto("prima_vacacional", "Prima vacacional", pv, ex_pv, ["lft-80", "lisr-93-xiv"],
                 f"{pct} % de las vacaciones; exento hasta 15 UMA ({_pesos(u['diaria'] * 15)}).")
        claves += ["lft-80", "lisr-93-xiv", "desindexacion", "uma"]
    # Separación
    sep = []
    if prima_de_antiguedad:
        base = min(max(sdi, sm), _r(sm * 2))
        pa = _r(base * 12 * a["anios_con_fraccion"])
        sep.append(("prima_de_antiguedad", "Prima de antigüedad", pa, ["lft-162", "lft-485", "lft-486"],
                    f"12 días por {a['anios_con_fraccion']:.4f} años por {_pesos(base)} (salario entre el mínimo y el doble del "
                    f"mínimo de la zona, {_pesos(sm)} y {_pesos(sm * 2)})."))
        claves += ["lft-162", "lft-485", "lft-486", "salario-minimo"]
    if tres_meses:
        tm = _r(sdi * 90)
        sep.append(("tres_meses", "Indemnización de tres meses", tm, ["lft-48", "lft-50", "lft-89"],
                    f"90 días (tres meses de 30 días, artículo 89) por {_pesos(sdi)}."))
        claves += ["lft-48", "lft-50", "lft-89"]
    if veinte_dias_por_anio:
        vd = _r(sdi * 20 * a["anios_con_fraccion"])
        sep.append(("veinte_dias", "Veinte días por año de servicios", vd, ["lft-50", "lft-89"],
                    f"20 días por {a['anios_con_fraccion']:.4f} años por {_pesos(sdi)}."))
        claves += ["lft-50", "lft-89"]
    total_sep = sum((x[2] for x in sep), Decimal(0))
    tope_sep = _r(u["diaria"] * 90 * a["anios_para_exencion"])
    ex_sep_total = min(total_sep, tope_sep)
    restante = ex_sep_total
    for clave, nombre, m, fund, det in sep:
        e = min(m, restante)
        restante -= e
        concepto(clave, nombre, m, e, fund + ["lisr-93-xiii"], det)
    if sep:
        claves += ["lisr-93-xiii", "desindexacion", "tesis-uma-xiii", "uma"]
        _paso(pasos, "Tope exento de los pagos por separación", float(tope_sep), ["lisr-93-xiii", "desindexacion", "tesis-uma-xiii"],
              f"90 UMA ({_pesos(u['diaria'])}) por {a['anios_para_exencion']} año(s) de servicio (toda fracción de más de seis "
              "meses cuenta como año); la exención se reparte en el orden de los conceptos.")
    for c in conceptos:
        _paso(pasos, c["concepto"], c["monto"], c["fundamento"], c["detalle"])
    total = sum((Decimal(str(c["monto"])) for c in conceptos), Decimal(0))
    # ISR
    ordinario = sum((Decimal(str(c["gravado"])) for c in conceptos if c["clave"] in ("salarios", "aguinaldo", "vacaciones", "prima_vacacional")), Decimal(0))
    gravado_sep = total_sep - ex_sep_total
    isr_ord = isr_sep = None
    tasa_sep = None
    usmo = _d(ultimo_sueldo_mensual, "Último sueldo mensual ordinario") if ultimo_sueldo_mensual not in (None, "") else _r(sd * 30)
    if tarifa(anio, "mensual") is None:
        avisos.append(f"La tarifa del ISR de {anio} todavía no se publica: el ISR queda por publicarse.")
    else:
        claves += ["lisr-96", "anexo-8", "subsidio"]
        otros = _d(otros_sueldos_del_mes, "Otros sueldos del mes")
        _, _, n1 = _neto_del_mes(otros + ordinario, anio, mes)
        _, _, n0 = _neto_del_mes(otros, anio, mes)
        isr_ord = n1 - n0
        _paso(pasos, "Gravado ordinario (salarios, vacaciones, aguinaldo y prima vacacional)", _n(ordinario), "lisr-96")
        _paso(pasos, "ISR del gravado ordinario", _n(isr_ord), ["lisr-96", "anexo-8", "subsidio"],
              "ISR del mes con el finiquito menos el ISR del mes sin él (tarifa mensual menos subsidio), sumando los "
              f"sueldos del mes ya pagados ({_pesos(otros)}).")
        if sep:
            claves += ["lisr-95"]
            _paso(pasos, "Gravado de los pagos por separación", _n(gravado_sep), "lisr-93-xiii")
            if gravado_sep <= 0:
                isr_sep = Decimal(0)
            elif gravado_sep < usmo:
                t = isr_con_tarifa(gravado_sep, anio, "mensual")
                isr_sep = t["_isr"]
                _paso(pasos, "ISR de la separación: tarifa mensual", _n(isr_sep), ["lisr-96", "anexo-8"],
                      f"El gravado es menor que el último sueldo mensual ordinario ({_pesos(usmo)}): se le aplica la tarifa "
                      "(artículo 96).")
            else:
                t = isr_con_tarifa(usmo, anio, "mensual")
                tasa_sep = t["_isr"] / usmo * 100
                isr_sep = _r(gravado_sep * t["_isr"] / usmo)
                _paso(pasos, "Tasa: ISR del último sueldo mensual ordinario entre ese sueldo", float(tasa_sep.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)),
                      ["lisr-96", "lisr-95"], f"ISR de {_pesos(usmo)} con la tarifa: {_pesos(t['_isr'])}; en por ciento.")
                _paso(pasos, "ISR de la separación: gravado por la tasa", _n(isr_sep), ["lisr-96", "lisr-95"],
                      "Criterio de esta calculadora: el artículo 96 dice que la tasa se aplica «al ingreso total por este "
                      "concepto»; aquí se aplica sólo a la parte gravada, porque lo exento (artículo 93, fracción XIII) no "
                      "causa el impuesto. Aplicada al total, la retención saldría mayor.")
    isr_total = None if isr_ord is None else isr_ord + (isr_sep or Decimal(0))
    if isr_total is not None:
        _paso(pasos, "ISR a retener", _n(isr_total))
        _paso(pasos, "Neto a pagar", _n(total - isr_total))
    if not sep:
        avisos.append("No se marcó ningún concepto de separación: es el finiquito de partes proporcionales. La prima de "
                      "antigüedad, los tres meses y los veinte días por año se agregan sólo si usted los marca; esta "
                      "calculadora no dice si proceden.")
    return {"antiguedad": {"anios": a["anios"], "dias_desde_aniversario": a["dias_desde_aniversario"],
                           "anios_con_fraccion": float(a["anios_con_fraccion"].quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)),
                           "anios_para_exencion": a["anios_para_exencion"]},
            "conceptos": conceptos, "total": _n(total),
            "exento": _n(sum((Decimal(str(c["exento"])) for c in conceptos), Decimal(0))),
            "gravado_ordinario": _n(ordinario), "gravado_separacion": _n(gravado_sep),
            "isr_ordinario": None if isr_ord is None else _n(isr_ord), "isr_separacion": None if isr_sep is None else _n(isr_sep),
            "tasa_separacion": None if tasa_sep is None else float(tasa_sep.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)),
            "isr": None if isr_total is None else _n(isr_total), "neto": None if isr_total is None else _n(total - isr_total),
            "pasos": pasos, "avisos": avisos, "fundamento": _fundamentos(claves), "aviso": AVISO}


# ------------------------------------------------------------------------------------------------ cuotas IMSS e INFONAVIT

def _rango_cesantia(sbc, sm, uma_d):
    if sbc <= sm:
        return 0
    veces = (sbc / uma_d).quantize(CENT, rounding=ROUND_HALF_UP)
    for i, lim in enumerate(("1.50", "2.00", "2.50", "3.00", "3.50", "4.00"), start=1):
        if veces <= Decimal(lim):
            return i
    return 7


def cuotas_imss(sbc_diario, dias=None, prima_riesgo=Decimal("0.54355"), anio=2026, mes=12, zona="general"):
    """Cuotas obrero-patronales del IMSS y aportación al INFONAVIT de un trabajador en un mes."""
    anio, mes = _anio_mes(anio, mes)
    sbc_in = _d(sbc_diario, "Salario base de cotización diario")
    dias_mes = (_dt.date(anio + (mes == 12), mes % 12 + 1, 1) - _dt.timedelta(days=1)).day
    dias = dias_mes if dias in (None, "") else int(_d(dias, "Días cotizados"))
    if not 0 <= dias <= 31:
        raise ValueError("Días cotizados: de 0 a 31.")
    prima = _d(prima_riesgo, "Prima de riesgo de trabajo")
    if prima > 15:
        raise ValueError("Prima de riesgo de trabajo: en por ciento (por ejemplo 0.54355).")
    u, sm = uma_vigente(anio, mes), salario_minimo(anio, zona)
    filas = [r for r in CUOTAS["registros"] if r["ejercicio"] == anio]
    faltan = [x for x, v in (("la UMA", u), ("el salario mínimo", sm), ("los porcentajes", filas or None)) if v is None]
    if faltan:
        raise PorPublicarse(f"Para {mes:02d}/{anio} falta{'n' if len(faltan) > 1 else ''} {' y '.join(faltan)}: por publicarse.")
    pasos, avisos = [], []
    claves = ["lss-28", "desindexacion", "uma", "salario-minimo"]
    tope = _r(u["diaria"] * 25)
    sbc = sbc_in
    if sbc > tope:
        sbc = tope
        avisos.append(f"El SBC excede de 25 UMA ({_pesos(tope)}): se cotiza con el tope (LSS 28).")
    if sbc < sm:
        sbc = sm
        avisos.append(f"El SBC es menor que el salario mínimo de la zona ({_pesos(sm)}): se cotiza con el mínimo (LSS 28).")
    _paso(pasos, "Salario base de cotización diario", float(sbc), "lss-28",
          f"Entre el salario mínimo ({_pesos(sm)}) y 25 UMA ({_pesos(tope)}).")
    _paso(pasos, "Días cotizados", dias)
    pct = {}
    for r in filas:
        pct[(r["ramo"], r["concepto"])] = (Decimal(r["patron_pct"]), Decimal(r["trabajador_pct"]))
    rangos = [r for r in filas if r["ramo"].startswith("Cesantía") and r["concepto"].startswith("Cuota patronal")]
    k = _rango_cesantia(sbc, sm, u["diaria"])
    ces = rangos[k]
    exc3 = max(Decimal(0), sbc - u["diaria"] * 3)
    renglones = [
        ("Enfermedades y maternidad: cuota fija", u["diaria"] * dias, pct[("Enfermedades y maternidad", "Prestaciones en especie: cuota fija por cada asegurado")], "lss-106",
         f"UMA diaria {_pesos(u['diaria'])} por {dias} días"),
        ("Enfermedades y maternidad: excedente de 3 UMA", exc3 * dias, pct[("Enfermedades y maternidad", "Prestaciones en especie: excedente de tres UMA")], "lss-106",
         f"SBC menos 3 UMA ({_pesos(exc3)}) por {dias} días"),
        ("Enfermedades y maternidad: prestaciones en dinero", sbc * dias, pct[("Enfermedades y maternidad", "Prestaciones en dinero")], "lss-107", None),
        ("Enfermedades y maternidad: gastos médicos de pensionados", sbc * dias, pct[("Enfermedades y maternidad", "Gastos médicos de pensionados y sus beneficiarios")], "lss-25", None),
        ("Riesgos de trabajo", sbc * dias, (prima, Decimal(0)), "lss-71-73", "Prima de la empresa"),
        ("Invalidez y vida", sbc * dias, pct[("Invalidez y vida", "Cuota")], "lss-147", None),
        ("Guarderías y prestaciones sociales", sbc * dias, pct[("Guarderías y prestaciones sociales", "Prima")], "lss-211", None),
        ("Retiro", sbc * dias, pct[("Retiro", "Cuota")], "lss-168", None),
        (f"Cesantía y vejez: {ces['concepto'].replace('Cuota patronal, salario base de cotización de ', 'patrón, rango ')}", sbc * dias,
         (Decimal(ces["patron_pct"]), Decimal(0)), "lss-168", None),
        ("Cesantía y vejez: trabajador", sbc * dias, pct[("Cesantía en edad avanzada y vejez", "Cuota del trabajador")], "lss-168", None),
        ("INFONAVIT", sbc * dias, pct[("Vivienda (INFONAVIT)", "Aportación patronal")], "linfonavit-29", None),
    ]
    minimo = sbc <= sm
    if minimo:
        claves.append("lss-36")
        avisos.append("El trabajador cotiza con el salario mínimo: su cuota la paga íntegra el patrón (LSS 36).")
    detalle, tp, tt = [], Decimal(0), Decimal(0)
    for nombre, base, (pp, pt), fund, det in renglones:
        cp, ct = _r(base * pp / 100), _r(base * pt / 100)
        if minimo and ct > 0:
            cp, ct = cp + ct, Decimal(0)
        tp += cp
        tt += ct
        claves.append(fund)
        detalle.append({"concepto": nombre, "base": _n(base), "patron_pct": float(pp), "trabajador_pct": float(pt),
                        "patron": float(cp), "trabajador": float(ct), "fundamento": fund})
        _paso(pasos, nombre, float(cp + ct), fund, (det + "; " if det else "") + f"patrón {pp} %, trabajador {pt} %")
    imss_p = tp - Decimal(str(detalle[-1]["patron"]))
    _paso(pasos, "Total del patrón (IMSS e INFONAVIT)", float(tp), "lss-39")
    _paso(pasos, "Total del trabajador (se le retiene)", float(tt))
    return {"sbc": float(sbc), "dias": dias, "anio": anio, "mes": mes, "rango_cesantia": ces["concepto"],
            "detalle": detalle, "total_patron": float(tp), "total_trabajador": float(tt), "imss_patron": float(imss_p),
            "infonavit": detalle[-1]["patron"], "total": float(tp + tt), "pasos": pasos, "avisos": avisos,
            "fundamento": _fundamentos(claves), "aviso": AVISO}


__all__ = ["AVISO", "PorPublicarse", "isr_sueldo", "aguinaldo", "prima_vacacional", "ptu", "finiquito", "cuotas_imss",
           "dias_de_vacaciones", "tabla_de_vacaciones", "antiguedad", "uma_vigente", "salario_minimo", "tarifa",
           "isr_con_tarifa", "subsidio_vigente", "FUNDAMENTOS", "__version__"]
