<!-- cumplida:cabecera -->
<p align="center">
  <a href="https://cumplida.com">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/marca/logo-oscuro.svg">
      <img src=".github/marca/logo-claro.svg" alt="Cumplida" width="176">
    </picture>
  </a>
</p>

<h1 align="center">calculadoras-de-nomina-mx</h1>

<p align="center">Calculadoras de nómina en línea y biblioteca de JavaScript y Python: ISR de sueldos con subsidio, aguinaldo, prima vacacional, PTU, finiquito y liquidación, y cuotas del IMSS e INFONAVIT.</p>

<p align="center">
  <a href="https://github.com/Cumplida/calculadoras-de-nomina-mx/actions/workflows/ci.yml"><img alt="Pruebas" src="https://img.shields.io/github/actions/workflow/status/Cumplida/calculadoras-de-nomina-mx/ci.yml?branch=main&label=pruebas&style=flat-square&labelColor=67645c&color=1a2b4a"></a>
  <a href="https://github.com/Cumplida/calculadoras-de-nomina-mx/blob/main/LICENSE"><img alt="Licencia" src="https://img.shields.io/badge/licencia-MIT-1a2b4a?style=flat-square&labelColor=67645c"></a>
  <a href="https://github.com/Cumplida/calculadoras-de-nomina-mx/blob/main/CHANGELOG.md"><img alt="Versión" src="https://img.shields.io/github/package-json/v/Cumplida/calculadoras-de-nomina-mx?filename=js%2Fpackage.json&label=versi%C3%B3n&style=flat-square&labelColor=67645c&color=1a2b4a"></a>
</p>

<p align="center">
  <a href="https://cumplida.github.io/calculadoras-de-nomina-mx/">Calculadoras en línea</a> ·
  <a href="#fundamento-legal">Fundamento legal</a> ·
  <a href="#límites">Límites</a> ·
  <a href="#cómo-citar">Cómo citar</a>
</p>
<!-- /cumplida:cabecera -->

## Para qué sirve y para quién

Seis calculadoras de nómina de México que muestran el procedimiento paso a paso y el artículo de cada paso: el ISR de
un sueldo con el subsidio para el empleo, el aguinaldo, la prima vacacional, la PTU, el finiquito o la liquidación y las
cuotas del IMSS e INFONAVIT. Son para el contador, el encargado de nómina y quien quiere revisar su recibo: se usan en
línea, sin instalar nada y sin programar. Quien programa tiene la misma cuenta como biblioteca de JavaScript y de
Python, con una sola batería de casos para las dos.

**Cálculo con los datos que usted escribe; no sustituye la revisión de su contador.**

## Las calculadoras en línea

| Calculadora | Qué calcula | Dirección |
| --- | --- | --- |
| ISR de un sueldo | Retención del artículo 96 de la LISR mensual, quincenal, decenal, semanal o diaria, con la tarifa del Anexo 8 y el subsidio para el empleo de 2026 | [cumplida.github.io/calculadoras-de-nomina-mx](https://cumplida.github.io/calculadoras-de-nomina-mx/) |
| Aguinaldo | Aguinaldo completo o proporcional, parte exenta de 30 UMA e ISR por el artículo 96 o por el 174 del Reglamento | [/aguinaldo/](https://cumplida.github.io/calculadoras-de-nomina-mx/aguinaldo/) |
| Prima vacacional | Días de vacaciones por antigüedad (LFT 76 vigente), prima, parte exenta de 15 UMA e ISR | [/prima-vacacional/](https://cumplida.github.io/calculadoras-de-nomina-mx/prima-vacacional/) |
| PTU | Parte exenta de 15 UMA de la PTU que recibe una persona y su ISR | [/ptu/](https://cumplida.github.io/calculadoras-de-nomina-mx/ptu/) |
| Finiquito y liquidación | Partes proporcionales y, si usted los marca, prima de antigüedad, tres meses y veinte días por año; exención de 90 UMA por año e ISR con la tasa del último sueldo | [/finiquito/](https://cumplida.github.io/calculadoras-de-nomina-mx/finiquito/) |
| Cuotas IMSS e INFONAVIT | Cuotas obrero-patronales por ramo y aportación al INFONAVIT de un SBC en un mes de 2026 | [/cuotas-imss/](https://cumplida.github.io/calculadoras-de-nomina-mx/cuotas-imss/) |

Todo corre en su navegador: lo que escribe no sale de su computadora. Para hacerlo en Excel, la plantilla
[«ISR de sueldos y salarios»](https://github.com/Cumplida/plantillas-fiscales-mx) de plantillas-fiscales-mx usa los
mismos datos.

## Uso en cinco líneas

```js
import { isrSueldo, aguinaldo } from 'calculadoras-de-nomina-mx';

isrSueldo({ ingreso: 10000, periodo: 'mensual', anio: 2026, mes: 11 }).isrARetener;  // 193.37
aguinaldo({ salarioDiario: 400, sueldoMensual: 12000, anio: 2026, mes: 12 }).isr;     // 366.29
```

```python
from calculadoras_de_nomina_mx import isr_sueldo, finiquito

isr_sueldo(10000, "mensual", 2026, 11)["isr_a_retener"]   # 193.37
```

### Instalación

Todavía no está publicada en npm ni en PyPI. Se instala desde este repositorio:

```sh
git clone https://github.com/Cumplida/calculadoras-de-nomina-mx.git && npm install ./calculadoras-de-nomina-mx/js   # JavaScript
pip install "git+https://github.com/Cumplida/calculadoras-de-nomina-mx.git#subdirectory=python"                    # Python
```

Sin dependencias: JavaScript (Node 18 o posterior, o el navegador) y Python 3.10 o posterior con la biblioteca
estándar. En JavaScript la aritmética es exacta (fracciones con `BigInt`) y redondea a centavos como Python
(`ROUND_HALF_UP`): las dos versiones dan el mismo centavo.

## Funciones

| JavaScript | Python | Devuelve |
| --- | --- | --- |
| `isrSueldo({ ingreso, periodo, anio, mes, soloSalarioMinimo })` | `isr_sueldo(...)` | Renglón de la tarifa, ISR según tarifa, subsidio, ISR a retener y subsidio no entregado |
| `aguinaldo({ salarioDiario, diasTrabajados, diasDeAguinaldo, sueldoMensual, anio, mes, metodo })` | `aguinaldo(...)` | Monto, exento, gravado, ISR, tasa (artículo 174) y neto |
| `primaVacacional({ salarioDiario, aniosDeServicio, porcentaje, diasPorContrato, sueldoMensual, anio, mes, metodo })` | `prima_vacacional(...)` | Días de vacaciones, prima, exento, gravado, ISR y neto |
| `ptu({ monto, sueldoMensual, anio, mes, metodo })` | `ptu(...)` | Exento, gravado, ISR y neto |
| `finiquito({ fechaDeIngreso, fechaDeBaja, salarioDiario, salarioDiarioIntegrado, zona, ..., primaDeAntiguedad, tresMeses, veinteDiasPorAnio })` | `finiquito(...)` | Antigüedad, conceptos con su exento, ISR ordinario, ISR de la separación, tasa, total y neto |
| `cuotasImss({ sbcDiario, dias, primaRiesgo, anio, mes, zona })` | `cuotas_imss(...)` | SBC usado, rango de cesantía, cuota de cada ramo del patrón y del trabajador, totales |
| `diasDeVacaciones(anios)`, `tablaDeVacaciones()` | `dias_de_vacaciones`, `tabla_de_vacaciones` | Días de la LFT 76 por años de servicio |

Cada resultado trae `pasos` (concepto, valor, detalle y las claves de su fundamento), `avisos`, `fundamento` (cita,
texto, vigencia y liga de cada disposición usada) y `aviso` («Cálculo con los datos que usted escribe; no sustituye la
revisión de su contador»). `metodo` es `articulo-96` (por omisión) o `reglamento-174`. Lo que falta por publicar
lanza `PorPublicarse` o vuelve `null` con su aviso; los datos mal escritos lanzan un error con el campo y el motivo.

## Casos hechos a mano

Con la tarifa mensual de 2026 del Anexo 8 y el decreto del subsidio:

- **Sueldo mensual de 10,000 en noviembre de 2026.** Renglón 3 (límite inferior 7,168.52; cuota fija 420.95;
  10.88 %). Excedente 2,831.48 × 10.88 % = 308.07; ISR según tarifa 729.02. Subsidio: UMA mensual 3,566.22 × 15.02 %
  = 535.65 (el ingreso no pasa de 11,492.66). Retención: 729.02 − 535.65 = **193.37**.
- **Aguinaldo de 15 días de 400 con sueldo de 12,000.** Aguinaldo 6,000; exento 30 × 117.31 = 3,519.30; gravado
  2,480.70. Artículo 96: ISR de 14,480.70 (renglón 4) = 1,312.91 menos ISR de 12,000 (renglón 3) = 946.62, sin
  subsidio porque los dos pasan del tope: **366.29**. Artículo 174 del Reglamento: 2,480.70 / 365 × 30.4 = 206.61;
  ISR de 12,206.61 = 969.09; menos 946.62 = 22.47; tasa 22.47 / 206.61 = 10.8756 %; ISR = **269.79**.
- **Liquidación del 16 de marzo de 2020 al 30 de noviembre de 2026** (salario 500, integrado 530): seis años y 260
  días; exención de los pagos por separación 90 × 117.31 × 7 años = 73,905.30 (la fracción pasa de seis meses); tasa
  del último sueldo de 15,000: 1,402.82 / 15,000 = 9.3521 %; ISR de la separación **8,195.82**.

Todos los casos, con sus entradas y lo esperado, están en [`casos.json`](casos.json).

## Fundamento legal

Textos leídos el **1 de diciembre de 2026** en la [Biblioteca fiscal de Cumplida](https://github.com/Cumplida/biblioteca-fiscal-mcp)
(edición abierta, `https://mcp.cumplida.com/mcp`, herramienta `leer_disposicion`), en su versión vigente a esa fecha.
La cita, el texto y la liga de cada uno están en [`datos/fundamentos.json`](datos/fundamentos.json) y en cada resultado.

- **LISR, artículo 96** (vigente desde el 1 de enero de 2014, DOF del 11 de diciembre de 2013): retención mensual con la
  tarifa; no se retiene a quien sólo gana el salario mínimo; pagos por separación con la tasa del último sueldo mensual
  ordinario. La tarifa del texto se publicó como imagen; las de 2026 son las del **Anexo 8 de la RMF para 2026** (DOF
  del 28 de diciembre de 2025), por la **regla 3.12.2** para periodos.
- **LISR, artículo 95** (DOF del 11 de diciembre de 2013): impuesto de los pagos por separación.
- **LISR, artículo 93, fracciones XIII y XIV** (vigente desde el 1 de enero de 2016, DOF del 18 de noviembre de 2015):
  90 veces el salario mínimo por año de servicio, con la fracción de más de seis meses como año; 30 días para la
  gratificación anual; 15 días para la prima vacacional y para la PTU.
- **Decreto de desindexación del salario mínimo, artículo Tercero transitorio** (DOF del 27 de enero de 2016): esas
  menciones al salario mínimo se entienden hechas a la UMA. Para la fracción XIII, también la jurisprudencia
  **III.5o.A. J/1 A (11a.)**, registro 2029120, de un tribunal colegiado (obliga en su circuito).
- **Reglamento de la LISR, artículo 174** (DOF del 8 de octubre de 2015): procedimiento opcional para la gratificación
  anual, la PTU y las primas vacacionales.
- **Decreto que otorga el subsidio para el empleo, artículo Segundo y Segundo transitorio** (DOF del 31 de diciembre de
  2025): 15.02 % de la UMA mensual (15.59 % en enero de 2026), tope de 11,492.66 pesos, periodos menores a un mes.
- **LFT, artículos 76** (DOF del 27 de diciembre de 2022), **79, 80, 84, 87, 89, 48** (DOF del 1 de mayo de 2019),
  **50** (DOF del 24 de diciembre de 2024), **162, 485 y 486**: vacaciones, prima vacacional, aguinaldo, salario de la
  indemnización, tres meses, veinte días por año, prima de antigüedad y sus topes.
- **LSS, artículos 25, 28, 36, 39, 71, 73, 106, 107, 147, 168 y 211**, y **Ley del INFONAVIT, artículo 29**: cuotas por
  ramo, topes del SBC, cuota obrera a cargo del patrón con salario mínimo y aportación del 5 %.
- **Leído fuera de la biblioteca:** el artículo Décimo Noveno transitorio de la LSS (DOF del 21 de diciembre de 1995),
  que lleva la cuota fija a 20.40 % y el excedente a 1.10 % y 0.40 %, se leyó en la compilación oficial de la LSS de la
  Cámara de Diputados; la tabla gradual de la cuota patronal de cesantía y vejez (artículo Segundo transitorio del
  decreto del 16 de diciembre de 2020) está publicada como imagen en el DOF y se leyó ahí.

Los datos (tarifas, subsidio, UMA, salarios mínimos y porcentajes del IMSS) son copia de
[datos-fiscales-mx](https://github.com/Cumplida/datos-fiscales-mx), donde cada registro lleva su liga al DOF.

## Límites

- **No dice si un concepto procede.** El finiquito sólo suma lo que usted marca; si el despido es justificado, si hay
  prima de antigüedad o indemnización, lo decide la causa de la separación y, en su caso, la autoridad laboral.
- **Años:** 2026 completo. De 2027 sólo hay lo ya publicado: la tabla de cesantía y vejez y la UMA 2026 que rige en
  enero. La tarifa del ISR, el subsidio, la UMA y los salarios mínimos de 2027 están **por publicarse**: el resultado lo
  dice y no los estima.
- **Criterios aritméticos que usted debe conocer** (se muestran en el paso a paso): tres meses = 90 días (LFT 89, mes
  de 30 días); años con fracción = días entre 365; vacaciones proporcionales con los días del año de servicio en curso;
  la exención de la separación se reparte en el orden prima de antigüedad, tres meses, veinte días; el artículo 174 se
  calcula sin subsidio.
- **Dos criterios de interpretación, no de la ley** (también se dicen en el paso a paso):
  - *Separación:* el artículo 96 manda aplicar la tasa del último sueldo mensual ordinario «al ingreso total por este
    concepto»; la calculadora la aplica sólo a la parte gravada, porque lo exento (artículo 93, fracción XIII) no causa el
    impuesto. Si usted sostiene aplicarla al total, la retención sale mayor.
  - *Subsidio en pagos no mensuales:* el decreto del subsidio para el empleo mide el tope con los ingresos del mes. En un
    pago semanal, decenal o quincenal la calculadora decide si hay subsidio llevando el pago a mes (entre los días del
    periodo por 30.4), porque los ingresos del mes todavía no se conocen; revise el tope con los ingresos reales del mes
    al cerrarlo. La prima de antigüedad usa el salario integrado topado entre el mínimo y
  el doble del mínimo de la zona.
- No calcula salarios vencidos ni intereses, el ajuste anual de sueldos (artículo 97), el cálculo anual del artículo 95,
  el reparto de la PTU, la integración del SBC ni el impuesto local sobre nóminas o salarios.
- Los topes exentos son por año de calendario: si ya pagó otra gratificación, prima o PTU en el año, reste lo que ya
  usó.

## Cómo citar

> Cumplida (2026). *calculadoras-de-nomina-mx: calculadoras de nómina de México con su procedimiento y su fundamento*
> (versión 0.1.0). https://github.com/Cumplida/calculadoras-de-nomina-mx

También en [`CITATION.cff`](CITATION.cff).

## Desarrollo

```sh
cd js && node --test
cd python && python -m unittest discover -s tests
python3 herramientas/sincronizar.py   # después de editar datos/ o docs/index.html: copias y páginas de cada calculadora
```

Las dos versiones corren la misma batería, [`casos.json`](casos.json). Cómo contribuir:
[`CONTRIBUTING.md`](CONTRIBUTING.md). Soporte: [`SUPPORT.md`](SUPPORT.md). Seguridad: [`SECURITY.md`](SECURITY.md).

## English summary

Mexican payroll calculators with step-by-step procedure and the legal basis of every step: income tax withholding on
wages (LISR art. 96, 2026 tables) with the employment subsidy, year-end bonus (aguinaldo), vacation premium, profit
sharing (PTU), severance and settlement (finiquito y liquidación), and IMSS and INFONAVIT social security contributions.
Online for non-programmers and as dependency-free JavaScript and Python libraries sharing one test suite. 2026 is
complete; for 2027 only what has been published is used, the rest is reported as pending. It does arithmetic with the
data you enter and does not say whether a severance item is owed. MIT license. Made by [Cumplida](https://cumplida.com).

<!-- cumplida:pie -->
---

## Sobre Cumplida

Cumplida es software de auditoría y cumplimiento fiscal para despachos contables de México. Con la e.firma de cada cliente descarga del SAT sus CFDI y declaraciones y los concilia todos los días para decirle al despacho qué falta, qué no cuadra y qué riesgo tiene.

[cumplida.com](https://cumplida.com) · [Biblioteca fiscal](https://cumplida.com/biblioteca) · [Respuesta: ISR del finiquito](https://cumplida.com/respuestas/isr-del-finiquito) · [Todas las herramientas abiertas](https://github.com/Cumplida) · [hola@cumplida.com](mailto:hola@cumplida.com)

### Otras herramientas abiertas de Cumplida

| Repositorio | Qué hace | Para quién |
| --- | --- | --- |
| [biblioteca-fiscal-mcp](https://github.com/Cumplida/biblioteca-fiscal-mcp) | Ley fiscal y jurisprudencia de México por MCP, vigentes a una fecha y listas para citar. Sin cuenta, sólo lectura. | Asistentes de inteligencia artificial |
| [rfc-mx](https://github.com/Cumplida/rfc-mx) | Valida RFC y CURP con su dígito verificador y explica por qué no son válidos. JavaScript, Python y línea de comandos. | Contadores y fiscalistas · Quienes programan |
| [dias-habiles-fiscales](https://github.com/Cumplida/dias-habiles-fiscales) | Cuenta plazos fiscales en días hábiles conforme al artículo 12 del CFF, con los días inhábiles del SAT. JavaScript y Python. | Contadores y fiscalistas · Quienes programan |
| [recargos-y-actualizacion](https://github.com/Cumplida/recargos-y-actualizacion) | Calcula la actualización y los recargos de una contribución (CFF 17-A y 21) con el INPC y las tasas oficiales. JavaScript y Python. | Contadores y fiscalistas · Quienes programan |
| [datos-fiscales-mx](https://github.com/Cumplida/datos-fiscales-mx) | Datos fiscales de fuente oficial en JSON, CSV y Excel: tarifas del ISR y del RESICO, UMA, salarios mínimos, INPC, recargos, cuotas del IMSS y el calendario fiscal 2027. | Contadores y fiscalistas · Quienes programan |
| [herramientas-fiscales-mcp](https://github.com/Cumplida/herramientas-fiscales-mcp) | Servidor MCP local para su asistente de inteligencia artificial: valida RFC y CURP, cuenta plazos en días hábiles, calcula recargos, lee CFDI, cruza el 69-B y calcula ISR de sueldos, aguinaldo y finiquito, con su fundamento. | Asistentes de inteligencia artificial |
| [skills-fiscales-mx](https://github.com/Cumplida/skills-fiscales-mx) | Skills para Claude: consulta de ley fiscal con la versión vigente a la fecha del hecho, explicar un CFDI, contar un plazo fiscal y revisar proveedores en el 69-B. | Asistentes de inteligencia artificial |
| [listas-69b-mx](https://github.com/Cumplida/listas-69b-mx) | Las listas de los artículos 69 y 69-B del CFF publicadas por el SAT, normalizadas y con historial. | Contadores y fiscalistas · Quienes programan |
| [cfdi-lector](https://github.com/Cumplida/cfdi-lector) | Lee CFDI 4.0 y 3.3 (ingreso, egreso, traslado, pago y nómina) con sus complementos y los entrega como datos. JavaScript, Python y línea de comandos. | Quienes programan |
| [xml-a-excel](https://github.com/Cumplida/xml-a-excel) | Convierte los XML de sus CFDI, sueltos o en ZIP, a un Excel con comprobantes, conceptos, pagos, nómina y resumen por mes. En su navegador, sin subir nada. | Contadores y fiscalistas |
| [plantillas-fiscales-mx](https://github.com/Cumplida/plantillas-fiscales-mx) | Plantillas de Excel y formatos de Word para contadores: control de cartera, recargos, plazos en días hábiles, IVA mensual, ISR de sueldos y validación de RFC, sin macros y con su fundamento. | Contadores y fiscalistas |

<sub>© 2026 Cumplida · Zapopan, Jalisco, México · Licencia de este repositorio: [MIT](LICENSE) · No constituye asesoría fiscal ni legal.</sub>
<!-- /cumplida:pie -->
