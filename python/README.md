# calculadoras-de-nomina-mx

Calculadoras de nómina de México con su procedimiento paso a paso y el fundamento de cada paso: ISR de sueldos
(artículo 96 de la LISR, tarifas de 2026) con subsidio para el empleo, aguinaldo, prima vacacional, PTU, finiquito y
liquidación, y cuotas del IMSS e INFONAVIT. Sólo la biblioteca estándar (`decimal`, redondeo `ROUND_HALF_UP`).

```python
from calculadoras_de_nomina_mx import isr_sueldo, aguinaldo, cuotas_imss

isr_sueldo(10000, "mensual", 2026, 11)["isr_a_retener"]                       # 193.37
aguinaldo(400, sueldo_mensual=12000, metodo="reglamento-174")["isr"]           # 269.79
cuotas_imss(500, anio=2026, mes=11)["total_patron"]                            # 3700.28
```

Cálculo con los datos que usted escribe; no sustituye la revisión de su contador. Lo que no se ha publicado no se
estima: lanza `PorPublicarse` o vuelve `None` con su aviso. Fundamento, casos hechos a mano y límites:
[github.com/Cumplida/calculadoras-de-nomina-mx](https://github.com/Cumplida/calculadoras-de-nomina-mx).

Licencia MIT. Hecho por [Cumplida](https://cumplida.com).
