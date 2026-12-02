# Cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/); versiones según
[SemVer](https://semver.org/lang/es/).

## Sin publicar

### Cambiado

- El paso a paso y el README dicen con claridad dos criterios de interpretación que no son texto de la ley, a pedido de
  una revisión independiente (el cálculo no cambia): en la separación, la tasa del artículo 96 de la LISR se aplica sólo
  a la parte gravada, aunque el artículo dice «al ingreso total por este concepto»; y en un pago no mensual, el tope del
  subsidio para el empleo se mide llevando el pago a mes, aunque el decreto habla de los ingresos del mes.

## [0.1.0] — 2026-12-01

Primera versión.

- Seis calculadoras en línea, una por página: ISR de un sueldo (mensual, quincenal, decenal, semanal y diario) con el
  subsidio para el empleo, aguinaldo, prima vacacional y vacaciones, PTU, finiquito y liquidación, y cuotas del IMSS e
  INFONAVIT. Cada resultado con su procedimiento paso a paso, el fundamento de cada paso y el aviso de que es un cálculo
  con los datos que se escriben.
- Biblioteca de JavaScript (ESM con tipos, aritmética exacta con `BigInt`) y de Python (biblioteca estándar) con la
  misma batería `casos.json`.
- Datos de datos-fiscales-mx: tarifas del Anexo 8 de la RMF para 2026, subsidio para el empleo de 2026, UMA 2025 y
  2026, salarios mínimos de 2026 y porcentajes del IMSS de 2026 y 2027. Lo de 2027 no publicado queda «por publicarse».
- Fundamento leído el 1 de diciembre de 2026 en la Biblioteca fiscal de Cumplida (`datos/fundamentos.json`).
