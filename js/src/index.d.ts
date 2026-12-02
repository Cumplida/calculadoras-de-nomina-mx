/** Número o texto con punto decimal (se aceptan comas de miles). */
export type Monto = number | string;
export type Periodo = 'diario' | 'semanal' | 'decenal' | 'quincenal' | 'mensual';
export type Metodo = 'articulo-96' | 'reglamento-174';
export type Zona = 'general' | 'frontera';

export const VERSION: string;
/** «Cálculo con los datos que usted escribe; no sustituye la revisión de su contador.» */
export const AVISO: string;

export interface Fundamento { cita: string; texto: string; vigencia: string; url: string; }
export const FUNDAMENTOS: Record<string, Fundamento>;

export interface Paso { concepto: string; valor: number | string; detalle?: string; fundamento?: string[]; }
interface Comun { pasos: Paso[]; avisos: string[]; fundamento: (Fundamento & { clave: string })[]; aviso: string; }

/** Falta un dato oficial que todavía no se publica (por ejemplo, la tarifa o la UMA de 2027). */
export class PorPublicarse extends Error {}

export interface RenglonDeTarifa { base: number; renglon: number | null; limiteInferior: number; excedente: number; tasa: number; impuestoMarginal: number; cuotaFija: number; isr: number; }

export interface ResultadoIsr extends Comun {
  ingreso: number; periodo: Periodo; anio: number; mes: number; tarifa: RenglonDeTarifa | null;
  isrTarifa: number; subsidio: number; isrARetener: number; subsidioNoEntregado: number;
}
/** Retención del ISR de un pago de sueldo del periodo (LISR 96, Anexo 8, regla 3.12.2) con el subsidio para el empleo. */
export function isrSueldo(e: { ingreso: Monto; periodo?: Periodo; anio?: number; mes?: number; soloSalarioMinimo?: boolean }): ResultadoIsr;

export interface ResultadoPago extends Comun {
  monto: number; exento: number | null; gravado: number | null; isr: number | null; tasa: number | null; metodo: Metodo | null; neto: number | null; anio: number; mes: number;
}
/** Aguinaldo (LFT 87), parte exenta de 30 UMA (LISR 93, fr. XIV) e ISR. */
export function aguinaldo(e: { salarioDiario: Monto; diasTrabajados?: Monto; diasDeAguinaldo?: Monto; sueldoMensual?: Monto | null; anio?: number; mes?: number; metodo?: Metodo }): ResultadoPago & { salarioDiario: number; diasTrabajados: number; sueldoMensual: number };
/** Prima vacacional (LFT 76 y 80), parte exenta de 15 UMA e ISR. */
export function primaVacacional(e: { salarioDiario: Monto; aniosDeServicio?: Monto; porcentaje?: Monto; diasPorContrato?: Monto | null; sueldoMensual?: Monto | null; anio?: number; mes?: number; metodo?: Metodo }): ResultadoPago & { diasDeVacaciones: number; salarioDeVacaciones: number; porcentaje: number };
/** PTU que recibe una persona: parte exenta de 15 UMA e ISR. */
export function ptu(e: { monto: Monto; sueldoMensual: Monto; anio?: number; mes?: number; metodo?: Metodo }): ResultadoPago;

export interface Concepto { clave: string; concepto: string; monto: number; exento: number | null; gravado: number | null; fundamento: string[]; detalle: string; }
export interface ResultadoFiniquito extends Comun {
  antiguedad: { anios: number; diasDesdeAniversario: number; aniosConFraccion: number; aniosParaExencion: number };
  conceptos: Concepto[]; total: number; exento: number; gravadoOrdinario: number; gravadoSeparacion: number;
  isrOrdinario: number | null; isrSeparacion: number | null; tasaSeparacion: number | null; isr: number | null; neto: number | null;
}
/** Finiquito y, si se marcan, conceptos de separación. Sólo la aritmética: no dice si procede cada concepto. */
export function finiquito(e: {
  fechaDeIngreso: string; fechaDeBaja: string; salarioDiario: Monto; salarioDiarioIntegrado?: Monto | null; zona?: Zona;
  diasDeSalarioPendientes?: Monto; diasDeVacacionesPendientes?: Monto; porcentajePrimaVacacional?: Monto; diasDeAguinaldo?: Monto;
  aguinaldoYaPagado?: boolean; otrosSueldosDelMes?: Monto; ultimoSueldoMensual?: Monto | null;
  primaDeAntiguedad?: boolean; tresMeses?: boolean; veinteDiasPorAnio?: boolean;
}): ResultadoFiniquito;

export interface Ramo { concepto: string; base: number; patronPct: number; trabajadorPct: number; patron: number; trabajador: number; fundamento: string; }
export interface ResultadoCuotas extends Comun {
  sbc: number; dias: number; anio: number; mes: number; rangoCesantia: string; detalle: Ramo[];
  totalPatron: number; totalTrabajador: number; imssPatron: number; infonavit: number; total: number;
}
/** Cuotas obrero-patronales del IMSS y aportación al INFONAVIT de un trabajador en un mes. */
export function cuotasImss(e: { sbcDiario: Monto; dias?: Monto | null; primaRiesgo?: Monto; anio?: number; mes?: number; zona?: Zona }): ResultadoCuotas;

export function diasDeVacaciones(anios: number): number;
export function tablaDeVacaciones(hasta?: number): { desde: number; hasta: number; dias: number }[];
export function antiguedad(fechaDeIngreso: string, fechaDeBaja: string): { anios: number; diasDesdeAniversario: number; ultimoAniversario: string; aniosConFraccion: number; aniosParaExencion: number; diasTotales: number };
export function isrConTarifa(base: Monto, anio: number, periodo?: Periodo): RenglonDeTarifa;
export function tarifa(anio: number, periodo?: Periodo): object[] | null;
export function umaVigente(anio: number, mes: number): object | null;
export function salarioMinimo(anio: number, zona?: Zona): object | null;
export function subsidioVigente(anio: number, mes: number): object | null;
export const PERIODOS: Record<Periodo, [string, number | null]>;
