"""Copia los archivos que viven en más de un lugar (licencia, datos, biblioteca y páginas de docs/).

Los datos oficiales viven en datos/*.json (copiados de datos-fiscales-mx; fundamentos.json es propio). De ahí salen
js/src/datos.js (módulo de JavaScript), la copia del paquete de Python y docs/lib/. Las páginas de cada calculadora
(docs/<calculadora>/index.html) salen de docs/index.html. Nunca se editan a mano las copias.

    python3 herramientas/sincronizar.py            copia
    python3 herramientas/sincronizar.py --revisar  sólo revisa; sale con 1 si algo difiere (lo usa el CI)

Licencia MIT.
"""
import json
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
NOMBRE = "calculadoras-de-nomina-mx"
MODULO = "calculadoras_de_nomina_mx"
DATOS = ["tarifas-isr.json", "subsidio-para-el-empleo.json", "uma.json", "salarios-minimos.json", "cuotas-imss.json",
         "fundamentos.json"]
BASE_URL = "https://cumplida.github.io/calculadoras-de-nomina-mx/"
# calculadora → (título, descripción). La primera es docs/index.html.
PAGINAS = {
    "isr": ("ISR de un sueldo", "Calcule la retención del ISR de un sueldo mensual, quincenal, decenal, semanal o diario con la tarifa de 2026 y el subsidio para el empleo (artículo 96 de la LISR), paso a paso y con su fundamento."),
    "aguinaldo": ("Aguinaldo y su ISR", "Calcule el aguinaldo, también el proporcional, su parte exenta de 30 UMA y su ISR por el artículo 96 de la LISR o por el 174 de su Reglamento, paso a paso y con su fundamento."),
    "prima-vacacional": ("Prima vacacional y vacaciones", "Días de vacaciones por antigüedad conforme a la LFT vigente, la prima vacacional, su parte exenta de 15 UMA y su ISR, paso a paso y con su fundamento."),
    "ptu": ("PTU y su ISR", "Calcule la parte exenta de 15 UMA de la PTU que recibe una persona y su ISR por el artículo 96 de la LISR o por el 174 de su Reglamento, paso a paso y con su fundamento."),
    "finiquito": ("Finiquito y liquidación", "Calcule las partes proporcionales, la prima de antigüedad, los tres meses y los veinte días por año, la exención de 90 UMA por año y el ISR de un finiquito o una liquidación, con los datos que usted escribe."),
    "cuotas-imss": ("Cuotas del IMSS e INFONAVIT", "Calcule las cuotas obrero-patronales del IMSS por ramo y la aportación al INFONAVIT de un salario base de cotización en 2026, paso a paso y con su fundamento."),
}


def modulo_js() -> bytes:
    todo = {pathlib.Path(n).stem: json.loads((RAIZ / "datos" / n).read_text(encoding="utf-8")) for n in DATOS}
    return ("// Generado por herramientas/sincronizar.py desde datos/. No se edita a mano.\nexport default "
            + json.dumps(todo, ensure_ascii=False, indent=1) + ";\n").encode("utf-8")


def pagina(calc: str, base: str) -> str:
    """docs/<calc>/index.html a partir de docs/index.html: rutas relativas, título, descripción, canonical y pestaña."""
    titulo, desc = PAGINAS[calc]
    url = BASE_URL + f"{calc}/"
    t = base
    t = re.sub(r'(href|src)="(marca|lib|app\.js)', r'\1="../\2', t)
    t = t.replace('href="./"', 'href="../"')
    t = re.sub(r'href="(?!https?:|#|mailto:|\.\./)([a-z-]+/)"', r'href="../\1"', t)
    t = re.sub(r"<title>[^<]*</title>", f"<title>{titulo} · Calculadoras de nómina · Cumplida</title>", t)
    t = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + desc, t)
    t = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + desc, t)
    t = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + f"{titulo} · Cumplida", t)
    t = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, t)
    t = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, t)
    t = t.replace('data-calculadora="isr"', f'data-calculadora="{calc}"')
    return t


def copias():
    lic = (RAIZ / "LICENSE").read_bytes()
    yield "js/LICENSE", lic
    yield "python/LICENSE", lic
    js = modulo_js()
    yield "js/src/datos.js", js
    yield "docs/lib/datos.js", js
    for n in DATOS:
        yield f"python/src/{MODULO}/datos/{n}", (RAIZ / "datos" / n).read_bytes()
    yield f"docs/lib/{NOMBRE}.js", (RAIZ / "js" / "src" / "index.js").read_bytes()
    base = (RAIZ / "docs" / "index.html").read_text(encoding="utf-8")
    for calc in list(PAGINAS)[1:]:
        yield f"docs/{calc}/index.html", pagina(calc, base).encode("utf-8")


def main():
    revisar = "--revisar" in sys.argv
    malos = 0
    for ruta, contenido in copias():
        destino = RAIZ / ruta
        actual = destino.read_bytes() if destino.exists() else None
        if actual == contenido:
            continue
        if revisar:
            print(f"DIFIERE {ruta}: corra python3 herramientas/sincronizar.py")
            malos += 1
        else:
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_bytes(contenido)
            print(f"actualizado {ruta}")
    if revisar:
        print("copias al día" if not malos else f"{malos} copia(s) distinta(s)")
    sys.exit(1 if malos else 0)


if __name__ == "__main__":
    main()
