// Página de las calculadoras de nómina. Todo se calcula en el navegador con la biblioteca de lib/. Licencia MIT.
import * as lib from './lib/calculadoras-de-nomina-mx.js';

const $ = (id) => document.getElementById(id);
const CALC = document.body.dataset.calculadora || 'isr';
const PLANTILLAS = 'https://github.com/Cumplida/plantillas-fiscales-mx';
const PLANTILLA_ISR = 'https://github.com/Cumplida/plantillas-fiscales-mx/raw/main/plantillas/isr-sueldos-y-salarios.xlsx';
const CUENTA = 'https://app.cumplida.com/signup';
const HERRAMIENTAS = 'https://cumplida.com/herramientas';
const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
const hoy = new Date();
const MES_HOY = hoy.getFullYear() === 2026 ? hoy.getMonth() + 1 : 12;

const anio = { id: 'anio', etiqueta: 'Año', tipo: 'select', valor: '2026', opciones: [['2026', '2026'], ['2027', '2027 (sólo lo publicado)']] };
const mes = (valor, ayuda) => ({ id: 'mes', etiqueta: 'Mes del pago', tipo: 'select', valor: String(valor), opciones: MESES.map((m, i) => [String(i + 1), m]), ayuda });
const metodo = { id: 'metodo', etiqueta: 'Procedimiento del ISR', tipo: 'select', valor: 'articulo-96', opciones: [['articulo-96', 'Artículo 96 de la LISR'], ['reglamento-174', 'Artículo 174 del Reglamento (opcional)']] };
const sueldo = (ayuda) => ({ id: 'sueldoMensual', etiqueta: 'Sueldo mensual ordinario', tipo: 'numero', valor: '12,000.00', ayuda: ayuda || 'Lo que gana en un mes normal.' });

const CALCULADORAS = {
  isr: {
    titulo: 'ISR de un sueldo',
    bajada: 'Retención del artículo 96 de la LISR con la tarifa del periodo (Anexo 8 de la RMF para 2026) y el subsidio para el empleo.',
    campos: [
      [{ id: 'ingreso', etiqueta: 'Ingreso gravado del periodo', tipo: 'numero', valor: '10,000.00', ayuda: 'Sueldo y percepciones gravadas, sin lo exento.' },
        { id: 'periodo', etiqueta: 'Periodo de pago', tipo: 'select', valor: 'mensual', opciones: [['mensual', 'Mensual'], ['quincenal', 'Quincenal (15 días)'], ['decenal', 'Decenal (10 días)'], ['semanal', 'Semanal (7 días)'], ['diario', 'Diario']] }],
      [anio, mes(MES_HOY, 'En enero de 2026 el subsidio es otro.')],
      [{ id: 'soloSalarioMinimo', etiqueta: 'La persona percibe únicamente el salario mínimo', tipo: 'casilla', ayuda: 'Entonces no se retiene (artículo 96, primer párrafo).' }],
    ],
    calcular: (v) => lib.isrSueldo(v),
    principal: (r) => [`ISR a retener: $${mx(r.isrARetener)}`, `ISR según tarifa $${mx(r.isrTarifa)} menos subsidio para el empleo $${mx(r.subsidio)}.`],
    plantilla: [PLANTILLA_ISR, 'la plantilla de Excel «ISR de sueldos y salarios»'],
    respuesta: ['https://cumplida.com/respuestas/retenciones-de-isr', 'Retenciones de ISR'],
    respuesta2: ['https://cumplida.com/respuestas/subsidio-para-el-empleo', 'Subsidio para el empleo'],
    que: `<h2>Cómo se calcula</h2><p>Al ingreso gravado del periodo se le aplica la tarifa del Anexo 8 de su periodo: se busca el renglón, se resta el límite inferior, al excedente se le aplica su por ciento y se suma la cuota fija. Al resultado se le resta el subsidio para el empleo: en 2026, la UMA mensual por 15.02 % (15.59 % en enero), para quien en el mes gana hasta 11,492.66 pesos; en un periodo menor a un mes, esa cantidad entre 30.4 por los días del periodo. Lo que el subsidio exceda al impuesto no se entrega.</p><h2>Qué no hace</h2><p>No suma percepciones ni separa lo exento de cada una: escriba el ingreso gravado. No hace el ajuste mensual ni el cálculo anual (artículo 97), ni descuenta el impuesto local a los salarios. La tarifa de 2027 todavía no se publica.</p>`,
  },
  aguinaldo: {
    titulo: 'Aguinaldo y su ISR',
    bajada: 'Aguinaldo de la LFT, también proporcional, su parte exenta de 30 UMA y su ISR por el artículo 96 de la LISR o por el 174 de su Reglamento.',
    campos: [
      [{ id: 'salarioDiario', etiqueta: 'Salario diario', tipo: 'numero', valor: '400.00' }, { id: 'diasDeAguinaldo', etiqueta: 'Días de aguinaldo', tipo: 'numero', valor: '15', ayuda: 'La LFT da por lo menos 15.' },
        { id: 'diasTrabajados', etiqueta: 'Días trabajados en el año', tipo: 'numero', valor: '365', ayuda: 'Menos de 365 si entró este año.' }],
      [sueldo(), metodo],
      [anio, mes(12)],
    ],
    calcular: (v) => lib.aguinaldo(v),
    principal: principalExtra('Aguinaldo', 'del aguinaldo'),
    plantilla: [PLANTILLAS, 'las plantillas de Excel de Cumplida'],
    respuesta: ['https://cumplida.com/respuestas/exenciones-aguinaldo-y-ptu', 'Exenciones del aguinaldo y la PTU'],
    que: `<h2>Cómo se calcula</h2><p>Aguinaldo: salario diario por los días de aguinaldo (por lo menos 15, artículo 87 de la LFT) y, si no se trabajó el año completo, por los días trabajados entre 365. Exento: hasta 30 veces la UMA diaria en el año (artículo 93, fracción XIV, de la LISR; la ley dice «salario mínimo» y el decreto de desindexación lo refiere a la UMA). El ISR de lo gravado se calcula con el artículo 96 (se suma al sueldo del mes y se compara con el impuesto del sueldo solo) o, como opción, con el artículo 174 del Reglamento.</p><h2>Qué no hace</h2><p>No suma otras gratificaciones del año que ya hayan usado parte del tope exento: réstelas usted del tope. El artículo 174 se aplica aquí sin subsidio, como dice su texto.</p>`,
  },
  'prima-vacacional': {
    titulo: 'Prima vacacional y vacaciones',
    bajada: 'Días de vacaciones por antigüedad conforme a la LFT vigente (artículo 76), la prima vacacional, su parte exenta de 15 UMA y su ISR.',
    campos: [
      [{ id: 'salarioDiario', etiqueta: 'Salario diario', tipo: 'numero', valor: '400.00' }, { id: 'aniosDeServicio', etiqueta: 'Años de servicio cumplidos', tipo: 'numero', valor: '3' },
        { id: 'porcentaje', etiqueta: 'Prima (%)', tipo: 'numero', valor: '25', ayuda: 'La LFT da por lo menos 25 %.' }],
      [{ id: 'diasPorContrato', etiqueta: 'Días de vacaciones por contrato', tipo: 'numero', valor: '', ayuda: 'Déjelo vacío para usar los de la LFT.' }, sueldo(), metodo],
      [anio, mes(7)],
    ],
    calcular: (v) => lib.primaVacacional(v),
    principal: principalExtra('Prima vacacional', 'de la prima vacacional'),
    plantilla: [PLANTILLAS, 'las plantillas de Excel de Cumplida'],
    respuesta: ['https://cumplida.com/respuestas/nomina-y-retenciones', 'Nómina y retenciones'],
    que: `<h2>Días de vacaciones (LFT, artículo 76)</h2><table><tr><th>Años de servicio</th><th>Días</th></tr>${lib.tablaDeVacaciones(35).map((f) => `<tr><td>${f.desde === f.hasta ? f.desde : `${f.desde} a ${f.hasta}`}</td><td class="n">${f.dias}</td></tr>`).join('')}</table><p>Texto vigente desde el 28 de diciembre de 2022: doce días al cumplir un año, dos más por cada año hasta veinte y, desde el sexto año, dos más por cada cinco. La prima es por lo menos 25 % del salario de las vacaciones (artículo 80). Exenta hasta 15 UMA en el año (LISR 93, fracción XIV).</p>`,
  },
  ptu: {
    titulo: 'PTU y su ISR',
    bajada: 'Parte exenta de 15 UMA de la participación de utilidades que recibe una persona y su ISR por el artículo 96 de la LISR o por el 174 de su Reglamento.',
    campos: [
      [{ id: 'monto', etiqueta: 'PTU que recibe la persona', tipo: 'numero', valor: '8,000.00' }, sueldo(), metodo],
      [anio, mes(5)],
    ],
    calcular: (v) => lib.ptu(v),
    principal: principalExtra('PTU', 'de la PTU'),
    plantilla: [PLANTILLAS, 'las plantillas de Excel de Cumplida'],
    respuesta: ['https://cumplida.com/respuestas/ptu', 'PTU'],
    que: `<h2>Cómo se calcula</h2><p>Exenta hasta 15 veces la UMA diaria (LISR 93, fracción XIV). El ISR de lo gravado, por el artículo 96 (se suma al sueldo del mes) o por el 174 del Reglamento.</p><h2>Qué no hace</h2><p>No reparte la utilidad entre los trabajadores (LFT 117 a 131: mitad por días trabajados y mitad por salarios) ni determina la renta gravable de la empresa: escriba lo que le toca a la persona.</p>`,
  },
  finiquito: {
    titulo: 'Finiquito y liquidación',
    bajada: 'Partes proporcionales y, si usted los marca, prima de antigüedad, tres meses y veinte días por año, con la exención de 90 UMA por año y el ISR. Sólo la aritmética con los datos que usted escribe: no dice si procede cada concepto.',
    campos: [
      [{ id: 'fechaDeIngreso', etiqueta: 'Fecha de ingreso', tipo: 'fecha', valor: '2020-03-16' }, { id: 'fechaDeBaja', etiqueta: 'Fecha de baja', tipo: 'fecha', valor: '2026-11-30' },
        { id: 'zona', etiqueta: 'Zona del salario mínimo', tipo: 'select', valor: 'general', opciones: [['general', 'General'], ['frontera', 'Frontera norte']] }],
      [{ id: 'salarioDiario', etiqueta: 'Salario diario', tipo: 'numero', valor: '500.00' }, { id: 'salarioDiarioIntegrado', etiqueta: 'Salario diario integrado', tipo: 'numero', valor: '530.00', ayuda: 'Para la indemnización (LFT 84 y 89).' },
        { id: 'ultimoSueldoMensual', etiqueta: 'Último sueldo mensual ordinario', tipo: 'numero', valor: '', ayuda: 'Vacío: salario diario por 30.' }],
      [{ id: 'diasDeSalarioPendientes', etiqueta: 'Días de salario por pagar', tipo: 'numero', valor: '15' }, { id: 'diasDeVacacionesPendientes', etiqueta: 'Días de vacaciones no disfrutadas de años anteriores', tipo: 'numero', valor: '0' },
        { id: 'porcentajePrimaVacacional', etiqueta: 'Prima vacacional (%)', tipo: 'numero', valor: '25' }],
      [{ id: 'diasDeAguinaldo', etiqueta: 'Días de aguinaldo', tipo: 'numero', valor: '15' }, { id: 'otrosSueldosDelMes', etiqueta: 'Sueldos del mes ya pagados', tipo: 'numero', valor: '0', ayuda: 'Para el ISR del mes.' }],
      [{ id: 'aguinaldoYaPagado', etiqueta: 'El aguinaldo de este año ya se pagó', tipo: 'casilla' }],
      [{ id: 'primaDeAntiguedad', etiqueta: 'Incluir prima de antigüedad', tipo: 'casilla', valor: true, ayuda: 'Doce días por año, con el salario topado al doble del mínimo (LFT 162, 485 y 486). La fracción III del artículo 162 dice cuándo se paga.' },
        { id: 'tresMeses', etiqueta: 'Incluir indemnización de tres meses', tipo: 'casilla', valor: true, ayuda: 'Noventa días de salario integrado (LFT 48 y 50, fracción III).' },
        { id: 'veinteDiasPorAnio', etiqueta: 'Incluir veinte días por año', tipo: 'casilla', valor: false, ayuda: 'LFT 50, fracción II.' }],
    ],
    calcular: (v) => lib.finiquito(v),
    principal: (r) => [`Total: $${mx(r.total)}`, r.isr === null ? 'ISR por publicarse.' : `ISR a retener $${mx(r.isr)}; neto a pagar $${mx(r.neto)}. Exento $${mx(r.exento)}.`],
    conceptos: true,
    plantilla: [PLANTILLAS, 'las plantillas de Excel de Cumplida'],
    respuesta: ['https://cumplida.com/respuestas/isr-del-finiquito', 'ISR del finiquito'],
    que: `<h2>Cómo se calcula</h2><p>Antigüedad contando el día de la baja; los años con fracción son los días entre 365. Aguinaldo: salario por días de aguinaldo por días trabajados en el año entre 365. Vacaciones: los días del año de servicio en curso (LFT 76) por la parte del año transcurrida (LFT 79), más las pendientes, con su prima. Prima de antigüedad: 12 días por año con el salario entre el mínimo y el doble del mínimo de la zona. Tres meses: 90 días de salario integrado; veinte días por año, por los años con fracción. Exentos: aguinaldo hasta 30 UMA y prima vacacional hasta 15 UMA (LISR 93, fracción XIV); los pagos por separación hasta 90 UMA por año de servicio, y la fracción de más de seis meses cuenta como año (fracción XIII). ISR: lo ordinario con la tarifa mensual y el subsidio; lo gravado de la separación con la tasa del último sueldo mensual ordinario (LISR 96 y 95) o, si es menor que ese sueldo, con la tarifa.</p><h2>Qué no hace</h2><p>No dice si el despido o la separación proceden ni cuál de los conceptos corresponde: eso depende de la causa y, en su caso, de lo que resuelva la autoridad laboral. No calcula salarios vencidos ni intereses (LFT 48), ni el cálculo anual del artículo 95.</p>`,
  },
  'cuotas-imss': {
    titulo: 'Cuotas del IMSS e INFONAVIT',
    bajada: 'Cuotas obrero-patronales del IMSS por ramo y aportación al INFONAVIT de un trabajador en un mes, con los porcentajes de 2026.',
    campos: [
      [{ id: 'sbcDiario', etiqueta: 'Salario base de cotización diario', tipo: 'numero', valor: '500.00' }, { id: 'dias', etiqueta: 'Días cotizados', tipo: 'numero', valor: '', ayuda: 'Vacío: los días del mes.' },
        { id: 'primaRiesgo', etiqueta: 'Prima de riesgos de trabajo (%)', tipo: 'numero', valor: '0.54355', ayuda: 'La de su empresa; 0.54355 es la prima media de la clase I.' }],
      [anio, mes(MES_HOY), { id: 'zona', etiqueta: 'Zona del salario mínimo', tipo: 'select', valor: 'general', opciones: [['general', 'General'], ['frontera', 'Frontera norte']] }],
    ],
    calcular: (v) => lib.cuotasImss(v),
    principal: (r) => [`Patrón: $${mx(r.totalPatron)} · Trabajador: $${mx(r.totalTrabajador)}`, `IMSS del patrón $${mx(r.imssPatron)} e INFONAVIT $${mx(r.infonavit)}; ${r.dias} días con SBC de $${mx(r.sbc)}.`],
    cuotas: true,
    plantilla: [PLANTILLAS, 'las plantillas de Excel de Cumplida'],
    respuesta: ['https://cumplida.com/respuestas/salario-base-de-cotizacion', 'Salario base de cotización'],
    que: `<h2>Cómo se calcula</h2><p>Cada ramo es su por ciento sobre el salario base de cotización por los días, salvo la cuota fija (20.40 % de la UMA por día) y el excedente de tres UMA. El SBC se topa en 25 UMA y no baja del salario mínimo (LSS 28). La cuota patronal de cesantía y vejez depende del SBC en veces la UMA (a dos decimales); en 2026 va de 3.150 % a 7.513 %. Si el trabajador gana el salario mínimo, su cuota la paga el patrón (LSS 36).</p><h2>Qué no hace</h2><p>No integra el SBC (LSS 27): escríbalo ya integrado. No calcula ausencias ni incapacidades, ni el bimestre de retiro y vivienda. Para 2027 ya se publicó la tabla de cesantía (de 3.150 % a 8.603 %), pero no la UMA ni el salario mínimo: el cálculo de 2027 queda por publicarse.</p>`,
  },
};

function principalExtra(nombre, de) {
  return (r) => [r.isr === null ? `${nombre}: $${mx(r.monto)}` : `ISR ${de}: $${mx(r.isr)}`,
    r.exento === null ? 'Exento e ISR por publicarse.' : `${nombre} $${mx(r.monto)}: exento $${mx(r.exento)}, gravado $${mx(r.gravado)}${r.isr === null ? '; ISR por publicarse.' : `; neto $${mx(r.neto)}.`}`];
}
function mx(n) { return Number(n).toLocaleString('es-MX', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
function el(tag, cls, txt) { const n = document.createElement(tag); if (cls) n.className = cls; if (txt !== undefined && txt !== null) n.textContent = txt; return n; }
function enlace(url, txt) { const a = el('a', '', txt); a.href = url; return a; }

const c = CALCULADORAS[CALC];
$('titulo').textContent = c.titulo;
$('bajada').textContent = c.bajada;
for (const a of document.querySelectorAll('nav.pestanas a')) if (a.dataset.calc === CALC) a.setAttribute('aria-current', 'page');

function campo(f) {
  const div = el('div');
  if (f.tipo === 'casilla') {
    const lab = el('label', 'casilla'); const i = el('input'); i.type = 'checkbox'; i.id = f.id; i.checked = !!f.valor;
    const s = el('span', '', f.etiqueta); if (f.ayuda) s.append(el('small', '', f.ayuda));
    lab.append(i, s); div.append(lab); return div;
  }
  const lab = el('label', '', f.etiqueta); lab.htmlFor = f.id;
  if (f.ayuda) lab.append(el('small', '', f.ayuda));
  let i;
  if (f.tipo === 'select') { i = el('select'); for (const [v, t] of f.opciones) { const o = el('option', '', t); o.value = v; i.append(o); } i.value = f.valor; } else {
    i = el('input'); i.type = f.tipo === 'fecha' ? 'date' : 'text'; if (f.tipo === 'numero') i.inputMode = 'decimal'; i.value = f.valor ?? '';
  }
  i.id = f.id; div.append(lab, i); return div;
}
const forma = $('forma');
for (const grupo of c.campos) {
  const fila = el('div', grupo.every((f) => f.tipo === 'casilla') ? 'casillas' : 'fila');
  for (const f of grupo) fila.append(campo(f));
  forma.append(fila);
}
$('que').innerHTML = c.que;
const sig = $('siguiente');
sig.append(el('p', 'nota', lib.AVISO));
const p1 = el('p'); p1.append('Para hacerlo en Excel con su cartera: ', enlace(c.plantilla[0], c.plantilla[1]), '. Para que la nómina timbrada de un cliente se revise contra lo declarado: ', enlace(CUENTA, 'cuenta gratis para un RFC en Cumplida'), '.');
const p2 = el('p'); p2.append('Lea también: ', enlace(c.respuesta[0], c.respuesta[1]));
if (c.respuesta2) p2.append(' · ', enlace(c.respuesta2[0], c.respuesta2[1]));
p2.append(' · ', enlace(HERRAMIENTAS, 'Todas las herramientas de Cumplida'));
sig.append(p1, p2);

function valores() {
  const v = {};
  for (const grupo of c.campos) for (const f of grupo) {
    const i = $(f.id);
    v[f.id] = f.tipo === 'casilla' ? i.checked : f.tipo === 'numero' ? i.value.replace(/[\s$,]/g, '') : i.value;
    if (f.tipo === 'numero' && v[f.id] === '') v[f.id] = null;
  }
  if ('anio' in v) { v.anio = Number(v.anio); v.mes = Number(v.mes); }
  for (const k of Object.keys(v)) if (v[k] === null) delete v[k];
  return v;
}
function formato(p) {
  if (typeof p.valor !== 'number') return p.valor;
  if (/^Días/.test(p.concepto)) return String(p.valor);
  if (/tasa/i.test(p.concepto)) return `${p.valor.toFixed(4)} %`;
  return mx(p.valor);
}
function citas(claves) {
  const s = el('small');
  (claves || []).forEach((k, i) => { const f = lib.FUNDAMENTOS[k]; if (!f) return; if (i) s.append(' · '); s.append(enlace(f.url, f.cita)); });
  return s;
}
function pintar() {
  const salida = $('resultado');
  salida.replaceChildren();
  let r;
  try { r = c.calcular(valores()); } catch (e) {
    salida.append(el('p', e.name === 'PorPublicarse' ? 'aviso' : 'error', e.message));
    return;
  }
  const [t, d] = c.principal(r);
  salida.append(el('p', 'total', t), el('p', 'detalle', d));
  for (const a of r.avisos) salida.append(el('p', 'aviso', a));
  if (c.conceptos) {
    salida.append(el('h2', '', 'Conceptos'));
    const tabla = el('table'); const cab = el('tr'); cab.append(el('th', '', 'Concepto'), el('th', 'n', 'Importe'), el('th', 'n', 'Exento')); tabla.append(cab);
    for (const x of r.conceptos) { const tr = el('tr'); const td = el('td', '', x.concepto); td.append(el('small', '', x.detalle), citas(x.fundamento)); tr.append(td, el('td', 'n', mx(x.monto)), el('td', 'n', mx(x.exento))); tabla.append(tr); }
    const tr = el('tr', 'suma'); tr.append(el('td', '', 'Total'), el('td', 'n', mx(r.total)), el('td', 'n', mx(r.exento))); tabla.append(tr);
    salida.append(tabla);
  }
  if (c.cuotas) {
    salida.append(el('h2', '', 'Por ramo'));
    const tabla = el('table'); const cab = el('tr'); cab.append(el('th', '', 'Ramo'), el('th', 'n', 'Patrón'), el('th', 'n', 'Trabajador')); tabla.append(cab);
    for (const x of r.detalle) { const tr = el('tr'); const td = el('td', '', x.concepto); td.append(el('small', '', `${x.patronPct} % y ${x.trabajadorPct} % sobre ${mx(x.base)}`), citas([x.fundamento])); tr.append(td, el('td', 'n', mx(x.patron)), el('td', 'n', mx(x.trabajador))); tabla.append(tr); }
    const tr = el('tr', 'suma'); tr.append(el('td', '', 'Total'), el('td', 'n', mx(r.totalPatron)), el('td', 'n', mx(r.totalTrabajador))); tabla.append(tr);
    salida.append(tabla);
  }
  salida.append(el('h2', '', 'Paso a paso'));
  const tabla = el('table');
  for (const p of r.pasos) {
    const tr = el('tr'); const td = el('td', '', p.concepto);
    if (p.detalle) td.append(el('small', '', p.detalle));
    if (p.fundamento) td.append(citas(p.fundamento));
    tr.append(td, el('td', 'n', formato(p)));
    tabla.append(tr);
  }
  salida.append(tabla);
  const det = el('details'); det.append(el('summary', '', `Fundamento (textos leídos el 1 de diciembre de 2026)`));
  const ul = el('ul', 'fund');
  for (const f of r.fundamento) { const li = el('li'); li.append(enlace(f.url, f.cita), el('small', '', `${f.texto} ${f.vigencia}`)); ul.append(li); }
  det.append(ul); salida.append(det);
}
forma.addEventListener('input', pintar);
forma.addEventListener('change', pintar);
forma.addEventListener('submit', (e) => { e.preventDefault(); pintar(); });
pintar();
