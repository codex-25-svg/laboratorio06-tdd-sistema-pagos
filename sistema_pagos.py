"""
Sistema de Procesamiento de Pagos
Laboratorio 06 - IS489 Pruebas y Aseguramiento de Calidad de Software
Implementación siguiendo el ciclo TDD: Rojo → Verde → Refactorizar
"""

from datetime import date
from typing import Optional


# ===========================================================================
# CONSTANTES DEL SISTEMA
# ===========================================================================
TASA_IGV = 0.18          # Impuesto General a las Ventas (18%)
MONTO_MINIMO_PAGO = 1.00  # S/ 1.00
LIMITE_DIARIO = 5000.00   # S/ 5,000.00 por día
PORCENTAJE_REEMBOLSO = 1.0  # Reembolso del 100% por defecto


class ErrorPago(Exception):
    """Excepción base para errores del sistema de pagos."""
    pass


class ErrorMontoInvalido(ErrorPago):
    """Monto fuera del rango permitido."""
    pass


class ErrorLimiteDiarioExcedido(ErrorPago):
    """Se superó el límite de pagos diario."""
    pass


class ErrorReembolsoInvalido(ErrorPago):
    """Reembolso no permitido."""
    pass


# ===========================================================================
# CLASE: CalculadoraImpuestos
# ===========================================================================
class CalculadoraImpuestos:
    """
    Responsable de calcular impuestos sobre montos de pago.
    Ciclo TDD aplicado: prueba fallida → implementación mínima → refactorización.
    """

    def calcular_igv(self, subtotal: float) -> float:
        """Calcula el IGV (18%) sobre el subtotal."""
        if subtotal < 0:
            raise ErrorMontoInvalido("El subtotal no puede ser negativo.")
        return round(subtotal * TASA_IGV, 2)

    def calcular_total(self, subtotal: float) -> float:
        """Retorna el total con IGV incluido."""
        return round(subtotal + self.calcular_igv(subtotal), 2)

    def desglosar_igv(self, total_con_igv: float) -> dict:
        """
        Dado un total que ya incluye IGV, desglosa subtotal e impuesto.
        Útil para boletas donde el precio ya incluye el impuesto.
        """
        if total_con_igv < 0:
            raise ErrorMontoInvalido("El total no puede ser negativo.")
        subtotal = round(total_con_igv / (1 + TASA_IGV), 2)
        igv = round(total_con_igv - subtotal, 2)
        return {"subtotal": subtotal, "igv": igv, "total": total_con_igv}


# ===========================================================================
# CLASE: ValidadorPago
# ===========================================================================
class ValidadorPago:
    """
    Valida restricciones de pago: monto mínimo y límite diario.
    """

    def __init__(self):
        self._pagos_del_dia: list[float] = []
        self._fecha_actual: date = date.today()

    def _reiniciar_si_nuevo_dia(self):
        hoy = date.today()
        if hoy != self._fecha_actual:
            self._pagos_del_dia = []
            self._fecha_actual = hoy

    def validar_monto_minimo(self, monto: float) -> bool:
        """Retorna True si el monto supera el mínimo permitido."""
        return monto >= MONTO_MINIMO_PAGO

    def total_pagado_hoy(self) -> float:
        """Suma de todos los pagos registrados hoy."""
        self._reiniciar_si_nuevo_dia()
        return round(sum(self._pagos_del_dia), 2)

    def registrar_pago(self, monto: float):
        """
        Registra un pago validando monto mínimo y límite diario.
        Lanza excepciones específicas si no se cumplen las restricciones.
        """
        self._reiniciar_si_nuevo_dia()

        if not self.validar_monto_minimo(monto):
            raise ErrorMontoInvalido(
                f"El monto S/ {monto:.2f} es menor al mínimo permitido S/ {MONTO_MINIMO_PAGO:.2f}."
            )

        nuevo_total = self.total_pagado_hoy() + monto
        if nuevo_total > LIMITE_DIARIO:
            raise ErrorLimiteDiarioExcedido(
                f"El pago excedería el límite diario de S/ {LIMITE_DIARIO:.2f}. "
                f"Acumulado actual: S/ {self.total_pagado_hoy():.2f}."
            )

        self._pagos_del_dia.append(monto)

    def resetear_para_pruebas(self):
        """Solo para pruebas: reinicia el estado interno."""
        self._pagos_del_dia = []
        self._fecha_actual = date.today()


# ===========================================================================
# CLASE: GestorReembolsos
# ===========================================================================
class GestorReembolsos:
    """
    Gestiona reembolsos según las políticas establecidas.
    Política: reembolso total dentro de los 30 días; parcial (50%) hasta 60 días.
    """

    DIAS_REEMBOLSO_TOTAL = 30
    DIAS_REEMBOLSO_PARCIAL = 60
    PORCENTAJE_PARCIAL = 0.50

    def calcular_reembolso(self, monto_original: float, dias_transcurridos: int) -> float:
        """
        Calcula el monto a reembolsar según los días transcurridos desde el pago.
        """
        if monto_original <= 0:
            raise ErrorReembolsoInvalido("El monto original debe ser mayor a cero.")
        if dias_transcurridos < 0:
            raise ErrorReembolsoInvalido("Los días transcurridos no pueden ser negativos.")

        if dias_transcurridos <= self.DIAS_REEMBOLSO_TOTAL:
            return round(monto_original * PORCENTAJE_REEMBOLSO, 2)
        elif dias_transcurridos <= self.DIAS_REEMBOLSO_PARCIAL:
            return round(monto_original * self.PORCENTAJE_PARCIAL, 2)
        else:
            return 0.0

    def es_reembolsable(self, dias_transcurridos: int) -> bool:
        """Indica si aún aplica algún tipo de reembolso."""
        return dias_transcurridos <= self.DIAS_REEMBOLSO_PARCIAL
