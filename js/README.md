# calculadoras-de-nomina-mx

Calculadoras de nómina de México con su procedimiento paso a paso y el fundamento de cada paso: ISR de sueldos
(artículo 96 de la LISR, tarifas de 2026) con subsidio para el empleo, aguinaldo, prima vacacional, PTU, finiquito y
liquidación, y cuotas del IMSS e INFONAVIT. Sin dependencias; ESM con tipos de TypeScript; Node 18 o posterior y
navegadores. Aritmética exacta con `BigInt`, redondeo a centavos igual que la versión de Python.

```js
import { isrSueldo, aguinaldo, finiquito } from 'calculadoras-de-nomina-mx';

isrSueldo({ ingreso: 10000, periodo: 'mensual', anio: 2026, mes: 11 }).isrARetener;              // 193.37
aguinaldo({ salarioDiario: 400, sueldoMensual: 12000, metodo: 'reglamento-174' }).isr;           // 269.79
```

Cálculo con los datos que usted escribe; no sustituye la revisión de su contador. Lo que no se ha publicado (la tarifa
de 2027, la UMA de 2027) no se estima: lanza `PorPublicarse` o vuelve `null` con su aviso. Fundamento, casos hechos a
mano y límites: [github.com/Cumplida/calculadoras-de-nomina-mx](https://github.com/Cumplida/calculadoras-de-nomina-mx).
En línea: [cumplida.github.io/calculadoras-de-nomina-mx](https://cumplida.github.io/calculadoras-de-nomina-mx/).

Licencia MIT. Hecho por [Cumplida](https://cumplida.com).
