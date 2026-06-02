"""
SUITE DE PRUEBAS - Sistema de Procesamiento de Pagos
Laboratorio 06 - IS489
Ciclo TDD: cada prueba fue escrita ANTES de implementar la funcionalidad.

Estructura:
  - ROJO   → Prueba escrita, falla porque el código no existe aún.
  - VERDE  → Se escribe el mínimo código para que la prueba pase.
  - REFACT → Se mejora la implementación sin romper las pruebas.
"""

import pytest
from sistema_pagos import (
    CalculadoraImpuestos,
    ValidadorPago,
    GestorReembolsos,
    ErrorMontoInvalido,
    ErrorLimiteDiarioExcedido,
    ErrorReembolsoInvalido,
    TASA_IGV,
    MONTO_MINIMO_PAGO,
    LIMITE_DIARIO,
)


# ===========================================================================
# TESTS: CalculadoraImpuestos
# ===========================================================================
class TestCalculadoraImpuestos:
    """
    Pruebas para validar que los cálculos de impuestos se realicen correctamente.
    Caso propuesto: Sistema de procesamiento de pagos.
    """

    def setup_method(self):
        self.calc = CalculadoraImpuestos()

    # --- ROJO: estas pruebas se escribieron primero, antes de implementar ---

    def test_igv_sobre_subtotal_basico(self):
        """IGV del 18% sobre S/ 100.00 debe dar S/ 18.00."""
        resultado = self.calc.calcular_igv(100.00)
        assert resultado == 18.00

    def test_igv_sobre_subtotal_con_decimales(self):
        """IGV sobre S/ 250.50 debe dar S/ 45.09."""
        resultado = self.calc.calcular_igv(250.50)
        assert resultado == 45.09

    def test_igv_sobre_cero(self):
        """IGV sobre S/ 0.00 debe ser S/ 0.00."""
        assert self.calc.calcular_igv(0.00) == 0.00

    def test_igv_subtotal_negativo_lanza_excepcion(self):
        """Subtotal negativo debe lanzar ErrorMontoInvalido."""
        with pytest.raises(ErrorMontoInvalido):
            self.calc.calcular_igv(-50.00)

    def test_total_con_igv_basico(self):
        """Total de S/ 100.00 con IGV debe ser S/ 118.00."""
        assert self.calc.calcular_total(100.00) == 118.00

    def test_total_con_igv_monto_grande(self):
        """Total de S/ 1000.00 con IGV debe ser S/ 1180.00."""
        assert self.calc.calcular_total(1000.00) == 1180.00

    def test_desglosar_igv_total_118(self):
        """Desglosar S/ 118.00 debe dar subtotal=100.00 e igv=18.00."""
        desglose = self.calc.desglosar_igv(118.00)
        assert desglose["subtotal"] == 100.00
        assert desglose["igv"] == 18.00
        assert desglose["total"] == 118.00

    def test_desglosar_igv_total_negativo_lanza_excepcion(self):
        """Total negativo en desglose debe lanzar ErrorMontoInvalido."""
        with pytest.raises(ErrorMontoInvalido):
            self.calc.desglosar_igv(-10.00)

    # Pruebas parametrizadas (equivalente al @ParameterizedTest de JUnit)
    @pytest.mark.parametrize("subtotal,igv_esperado", [
        (50.00,   9.00),
        (200.00,  36.00),
        (500.00,  90.00),
        (1000.00, 180.00),
        (0.01,    0.00),   # redondeo
    ])
    def test_igv_parametrizado(self, subtotal, igv_esperado):
        """Prueba parametrizada de IGV con múltiples valores."""
        assert self.calc.calcular_igv(subtotal) == igv_esperado

    def test_tasa_igv_es_18_por_ciento(self):
        """La tasa de IGV definida en el sistema debe ser 18%."""
        assert TASA_IGV == 0.18


# ===========================================================================
# TESTS: ValidadorPago
# ===========================================================================
class TestValidadorPago:
    """
    Pruebas para restricciones de pago: montos mínimos y límites diarios.
    """

    def setup_method(self):
        self.validador = ValidadorPago()
        self.validador.resetear_para_pruebas()

    def test_monto_minimo_valido(self):
        """Un monto igual al mínimo debe ser aceptado."""
        assert self.validador.validar_monto_minimo(MONTO_MINIMO_PAGO) is True

    def test_monto_por_encima_del_minimo(self):
        """Un monto por encima del mínimo debe ser aceptado."""
        assert self.validador.validar_monto_minimo(10.00) is True

    def test_monto_por_debajo_del_minimo(self):
        """Un monto menor al mínimo debe ser rechazado."""
        assert self.validador.validar_monto_minimo(0.50) is False

    def test_monto_cero_rechazado(self):
        """El monto de S/ 0.00 debe ser rechazado."""
        assert self.validador.validar_monto_minimo(0.00) is False

    def test_registrar_pago_valido(self):
        """Registrar un pago válido incrementa el total del día."""
        self.validador.registrar_pago(100.00)
        assert self.validador.total_pagado_hoy() == 100.00

    def test_registrar_multiples_pagos_acumula_total(self):
        """Varios pagos se acumulan correctamente."""
        self.validador.registrar_pago(200.00)
        self.validador.registrar_pago(300.00)
        self.validador.registrar_pago(150.00)
        assert self.validador.total_pagado_hoy() == 650.00

    def test_pago_menor_al_minimo_lanza_excepcion(self):
        """Pago por debajo del mínimo lanza ErrorMontoInvalido."""
        with pytest.raises(ErrorMontoInvalido) as excinfo:
            self.validador.registrar_pago(0.50)
        assert "mínimo" in str(excinfo.value).lower()

    def test_pago_que_excede_limite_diario_lanza_excepcion(self):
        """Pago que supera el límite diario lanza ErrorLimiteDiarioExcedido."""
        self.validador.registrar_pago(4000.00)
        with pytest.raises(ErrorLimiteDiarioExcedido) as excinfo:
            self.validador.registrar_pago(1500.00)  # total sería 5500 > 5000
        assert "límite" in str(excinfo.value).lower()

    def test_pago_exactamente_en_limite_diario_es_aceptado(self):
        """Un pago que llega exacto al límite diario debe ser aceptado."""
        self.validador.registrar_pago(LIMITE_DIARIO)
        assert self.validador.total_pagado_hoy() == LIMITE_DIARIO

    def test_total_inicial_es_cero(self):
        """Sin pagos registrados, el total del día debe ser S/ 0.00."""
        assert self.validador.total_pagado_hoy() == 0.00

    @pytest.mark.parametrize("monto", [1.00, 50.00, 500.00, 4999.99])
    def test_pagos_individuales_validos(self, monto):
        """Pagos dentro del rango permitido no deben lanzar excepción."""
        self.validador.resetear_para_pruebas()
        self.validador.registrar_pago(monto)
        assert self.validador.total_pagado_hoy() == monto


# ===========================================================================
# TESTS: GestorReembolsos
# ===========================================================================
class TestGestorReembolsos:
    """
    Pruebas para la política de reembolsos del sistema.
    """

    def setup_method(self):
        self.gestor = GestorReembolsos()

    def test_reembolso_total_dentro_de_30_dias(self):
        """Dentro de 30 días se debe reembolsar el 100%."""
        assert self.gestor.calcular_reembolso(200.00, 15) == 200.00

    def test_reembolso_total_exactamente_dia_30(self):
        """En el día 30 exacto aún corresponde reembolso total."""
        assert self.gestor.calcular_reembolso(500.00, 30) == 500.00

    def test_reembolso_parcial_entre_31_y_60_dias(self):
        """Entre el día 31 y 60 se reembolsa el 50%."""
        assert self.gestor.calcular_reembolso(400.00, 45) == 200.00

    def test_reembolso_parcial_exactamente_dia_60(self):
        """En el día 60 exacto aún aplica reembolso parcial del 50%."""
        assert self.gestor.calcular_reembolso(300.00, 60) == 150.00

    def test_sin_reembolso_despues_de_60_dias(self):
        """Pasados los 60 días no corresponde ningún reembolso."""
        assert self.gestor.calcular_reembolso(500.00, 61) == 0.00

    def test_sin_reembolso_muy_tarde(self):
        """Con 365 días de antigüedad no hay reembolso."""
        assert self.gestor.calcular_reembolso(1000.00, 365) == 0.00

    def test_monto_original_cero_lanza_excepcion(self):
        """Monto original de S/ 0.00 no es válido para reembolso."""
        with pytest.raises(ErrorReembolsoInvalido):
            self.gestor.calcular_reembolso(0.00, 5)

    def test_monto_original_negativo_lanza_excepcion(self):
        """Monto negativo no es válido para reembolso."""
        with pytest.raises(ErrorReembolsoInvalido):
            self.gestor.calcular_reembolso(-100.00, 5)

    def test_dias_negativos_lanza_excepcion(self):
        """Días transcurridos negativos no son válidos."""
        with pytest.raises(ErrorReembolsoInvalido):
            self.gestor.calcular_reembolso(100.00, -1)

    def test_es_reembolsable_dentro_del_plazo(self):
        """Debe retornar True si está dentro del período de reembolso."""
        assert self.gestor.es_reembolsable(30) is True
        assert self.gestor.es_reembolsable(60) is True

    def test_no_es_reembolsable_fuera_del_plazo(self):
        """Debe retornar False si superó el período de reembolso."""
        assert self.gestor.es_reembolsable(61) is False

    @pytest.mark.parametrize("dias,monto,esperado", [
        (0,  100.00, 100.00),   # día del pago
        (1,  100.00, 100.00),   # 1 día después
        (30, 100.00, 100.00),   # último día de reembolso total
        (31, 100.00,  50.00),   # primer día de reembolso parcial
        (60, 100.00,  50.00),   # último día de reembolso parcial
        (61, 100.00,   0.00),   # sin reembolso
    ])
    def test_reembolso_parametrizado_por_dias(self, dias, monto, esperado):
        """Prueba parametrizada que cubre todas las etapas de la política."""
        assert self.gestor.calcular_reembolso(monto, dias) == esperado
