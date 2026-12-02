// Batería compartida con Python: ../../casos.json. Licencia MIT.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as lib from '../src/index.js';

const casos = JSON.parse(readFileSync(new URL('../../casos.json', import.meta.url), 'utf8'));
const camel = (s) => s.replace(/_([a-z0-9])/g, (_, c) => c.toUpperCase());
const entrada = (e) => Object.fromEntries(Object.entries(e).map(([k, v]) => [camel(k), v]));
const FUNC = { isr_sueldo: lib.isrSueldo, aguinaldo: lib.aguinaldo, prima_vacacional: lib.primaVacacional, ptu: lib.ptu, finiquito: lib.finiquito, cuotas_imss: lib.cuotasImss };

function comun(r) {
  assert.equal(r.aviso, lib.AVISO, 'cada resultado trae el aviso');
  assert.ok(r.pasos.length >= 2, 'trae el procedimiento');
  assert.ok(r.fundamento.length >= 1 && r.fundamento.every((f) => f.cita && f.url), 'cada fundamento con cita y liga');
  for (const p of r.pasos) for (const f of p.fundamento || []) assert.ok(lib.FUNDAMENTOS[f], `fundamento conocido: ${f}`);
}

for (const c of casos.isr_sueldo) {
  test(`ISR de un sueldo: ${c.nombre}`, () => {
    const r = lib.isrSueldo(entrada(c.entrada));
    const e = c.esperado;
    assert.equal(r.tarifa ? r.tarifa.renglon : null, e.renglon);
    for (const k of ['isr_tarifa', 'subsidio', 'isr_a_retener', 'subsidio_no_entregado']) assert.equal(r[camel(k)], e[k], k);
    comun(r);
  });
}
for (const lista of ['aguinaldo', 'prima_vacacional', 'ptu']) {
  for (const c of casos[lista]) {
    test(`${lista}: ${c.nombre}`, () => {
      const r = FUNC[lista](entrada(c.entrada));
      for (const [k, v] of Object.entries(c.esperado)) assert.equal(r[camel(k)], v, k);
      comun(r);
    });
  }
}
for (const c of casos.finiquito) {
  test(`Finiquito: ${c.nombre}`, () => {
    const r = lib.finiquito(entrada(c.entrada));
    const e = c.esperado;
    assert.deepEqual(r.antiguedad, entrada(e.antiguedad));
    assert.deepEqual(Object.fromEntries(r.conceptos.map((x) => [x.clave, [x.monto, x.exento]])), e.conceptos);
    for (const k of ['total', 'exento', 'isr_ordinario', 'isr_separacion', 'tasa_separacion', 'isr', 'neto']) assert.equal(r[camel(k)], e[k], k);
    comun(r);
  });
}
for (const c of casos.cuotas_imss) {
  test(`Cuotas del IMSS: ${c.nombre}`, () => {
    const r = lib.cuotasImss(entrada(c.entrada));
    const e = c.esperado;
    for (const k of ['sbc', 'dias', 'rango_cesantia', 'total_patron', 'total_trabajador', 'infonavit']) assert.equal(r[camel(k)], e[k], k);
    assert.deepEqual(r.detalle.map((x) => [x.patron, x.trabajador]), e.detalle);
    comun(r);
  });
}
test('Días de vacaciones (LFT 76)', () => {
  for (const c of casos.vacaciones) assert.equal(lib.diasDeVacaciones(c.anios), c.dias, `${c.anios} años`);
});
for (const c of casos.por_publicarse) {
  test(`Por publicarse: ${c.nombre}`, () => {
    const f = FUNC[c.funcion];
    if (c.error_contiene) {
      assert.throws(() => f(entrada(c.entrada)), (err) => err instanceof lib.PorPublicarse && err.message.includes(c.error_contiene));
    } else {
      const r = f(entrada(c.entrada));
      for (const [k, v] of Object.entries(c.esperado)) assert.equal(r[camel(k)], v, k);
      assert.ok(r.avisos.some((a) => a.includes('publica')), 'avisa lo que falta');
    }
  });
}
for (const c of casos.errores) {
  test(`Error: ${c.nombre}`, () => {
    assert.throws(() => FUNC[c.funcion](entrada(c.entrada)), (err) => err.message.includes(c.error_contiene));
  });
}
test('Tabla de vacaciones agrupada', () => {
  const t = lib.tablaDeVacaciones(20);
  assert.deepEqual(t[5], { desde: 6, hasta: 10, dias: 22 });
  assert.equal(t.at(-1).dias, 26);
});
