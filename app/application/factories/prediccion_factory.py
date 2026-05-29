"""
Patrón Factory para creación de predicciones.
Centraliza la lógica de creación de predicciones.
"""
from datetime import datetime
from app.domain.entities.prediccion import Prediccion
from app.shared.constants.quality_thresholds import MLConfig


class PrediccionFactory:
    """Factory para crear predicciones de calidad del aire"""
    
    @staticmethod
    def crear_prediccion_cnn(
        id_sensor: str,
        horas_futura: int,
        co2_predicho: float,
        pm10_predicho: float,
        temperatura_predicha: float,
        zona: str = None,
        lat: float = None,
        lng: float = None
    ) -> Prediccion:
        """Crea una predicción basada en modelo CNN"""
        return Prediccion(
            id_sensor=id_sensor,
            horas_futura=horas_futura,
            co2_predicho=co2_predicho,
            pm10_predicho=pm10_predicho,
            temperatura_predicha=temperatura_predicha,
            confianza=MLConfig.CONFIDENCE_BASE,
            timestamp_prediccion=datetime.now(),
            zona=zona,
            lat=lat,
            lng=lng
        )
    
    @staticmethod
    def crear_prediccion_simple(
        id_sensor: str,
        horas_futura: int,
        co2_actual: float,
        pm10_actual: float,
        temperatura_actual: float,
        zona: str = None,
        lat: float = None,
        lng: float = None
    ) -> Prediccion:
        """
        Crea una predicción simple basada en tendencia.
        Usa un factor de crecimiento del 5% por hora.
        """
        factor = 1.0 + (0.05 * horas_futura)
        
        return Prediccion(
            id_sensor=id_sensor,
            horas_futura=horas_futura,
            co2_predicho=co2_actual * factor,
            pm10_predicho=pm10_actual * factor,
            temperatura_predicha=temperatura_actual + (0.5 * horas_futura),
            confianza=MLConfig.CONFIDENCE_SIMPLE,
            timestamp_prediccion=datetime.now(),
            zona=zona,
            lat=lat,
            lng=lng
        )
    
    @staticmethod
    def crear_prediccion_fallback(
        id_sensor: str,
        horas_futura: int,
        zona: str = None,
        lat: float = None,
        lng: float = None
    ) -> Prediccion:
        """
        Crea una predicción fallback cuando no hay datos suficientes.
        Usa valores por defecto.
        """
        from app.shared.constants.quality_thresholds import QualityThresholds
        
        return Prediccion(
            id_sensor=id_sensor,
            horas_futura=horas_futura,
            co2_predicho=QualityThresholds.CO2_DEFAULT,
            pm10_predicho=QualityThresholds.PM10_DEFAULT,
            temperatura_predicha=QualityThresholds.TEMPERATURA_DEFAULT,
            confianza=MLConfig.CONFIDENCE_FALLBACK,
            timestamp_prediccion=datetime.now(),
            zona=zona,
            lat=lat,
            lng=lng
        )
