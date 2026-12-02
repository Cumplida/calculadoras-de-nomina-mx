"""Batería compartida con JavaScript: ../../casos.json. Licencia MIT."""
import json
import pathlib
import sys
import unittest

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "src"))
import calculadoras_de_nomina_mx as lib  # noqa: E402

CASOS = json.loads((AQUI.parent.parent / "casos.json").read_text(encoding="utf-8"))
FUNC = {"isr_sueldo": lib.isr_sueldo, "aguinaldo": lib.aguinaldo, "prima_vacacional": lib.prima_vacacional, "ptu": lib.ptu,
        "finiquito": lib.finiquito, "cuotas_imss": lib.cuotas_imss}


class Casos(unittest.TestCase):
    def comun(self, r):
        self.assertEqual(r["aviso"], lib.AVISO)
        self.assertGreaterEqual(len(r["pasos"]), 2)
        self.assertTrue(r["fundamento"] and all(f["cita"] and f["url"] for f in r["fundamento"]))
        for p in r["pasos"]:
            for f in p.get("fundamento", []):
                self.assertIn(f, lib.FUNDAMENTOS)

    def test_isr_sueldo(self):
        for c in CASOS["isr_sueldo"]:
            with self.subTest(c["nombre"]):
                r = lib.isr_sueldo(**c["entrada"])
                e = c["esperado"]
                self.assertEqual(r["tarifa"]["renglon"] if r["tarifa"] else None, e["renglon"])
                for k in ("isr_tarifa", "subsidio", "isr_a_retener", "subsidio_no_entregado"):
                    self.assertEqual(r[k], e[k], k)
                self.comun(r)

    def test_pagos_anuales(self):
        for lista in ("aguinaldo", "prima_vacacional", "ptu"):
            for c in CASOS[lista]:
                with self.subTest(f"{lista}: {c['nombre']}"):
                    r = FUNC[lista](**c["entrada"])
                    for k, v in c["esperado"].items():
                        self.assertEqual(r[k], v, k)
                    self.comun(r)

    def test_finiquito(self):
        for c in CASOS["finiquito"]:
            with self.subTest(c["nombre"]):
                r = lib.finiquito(**c["entrada"])
                e = c["esperado"]
                self.assertEqual(r["antiguedad"], e["antiguedad"])
                self.assertEqual({x["clave"]: [x["monto"], x["exento"]] for x in r["conceptos"]}, e["conceptos"])
                for k in ("total", "exento", "isr_ordinario", "isr_separacion", "tasa_separacion", "isr", "neto"):
                    self.assertEqual(r[k], e[k], k)
                self.comun(r)

    def test_cuotas_imss(self):
        for c in CASOS["cuotas_imss"]:
            with self.subTest(c["nombre"]):
                r = lib.cuotas_imss(**c["entrada"])
                e = c["esperado"]
                for k in ("sbc", "dias", "rango_cesantia", "total_patron", "total_trabajador", "infonavit"):
                    self.assertEqual(r[k], e[k], k)
                self.assertEqual([[x["patron"], x["trabajador"]] for x in r["detalle"]], e["detalle"])
                self.comun(r)

    def test_vacaciones(self):
        for c in CASOS["vacaciones"]:
            self.assertEqual(lib.dias_de_vacaciones(c["anios"]), c["dias"], c["anios"])
        t = lib.tabla_de_vacaciones(20)
        self.assertEqual(t[5], {"desde": 6, "hasta": 10, "dias": 22})

    def test_por_publicarse(self):
        for c in CASOS["por_publicarse"]:
            with self.subTest(c["nombre"]):
                f = FUNC[c["funcion"]]
                if "error_contiene" in c:
                    with self.assertRaises(lib.PorPublicarse) as e:
                        f(**c["entrada"])
                    self.assertIn(c["error_contiene"], str(e.exception))
                else:
                    r = f(**c["entrada"])
                    for k, v in c["esperado"].items():
                        self.assertEqual(r[k], v, k)
                    self.assertTrue(any("publica" in a for a in r["avisos"]))

    def test_errores(self):
        for c in CASOS["errores"]:
            with self.subTest(c["nombre"]):
                with self.assertRaises(ValueError) as e:
                    FUNC[c["funcion"]](**c["entrada"])
                self.assertIn(c["error_contiene"], str(e.exception))


if __name__ == "__main__":
    unittest.main()
