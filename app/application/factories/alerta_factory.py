"""
Patrón Factory para creación de alertas de calidad del aire.
Centraliza la lógica de creación de alertas.
"""
from datetime import datetime
from typing import Optional
from app.domain.entities.medicion import Medicion, EstadoAire
from app.domain.entities.prediccion import Prediccion
from app.application.strategies.quality_classifier import QualityClassifierContext


class AlertaFactory:
    """Factory para crear alertas de calidad del aire"""
    
    def __init__(self, classifier: QualityClassifierContext = None):
        """
        Inicializa el factory con un clasificador de calidad.
        Por defecto usa el clasificador estándar.
        """
        self.classifier = classifier or QualityClassifierContext()
    
    def crear_alerta_desde_medicion(self, medicion: Medicion) -> dict:
        """
        Crea una alerta a partir de una medición.
        Incluye todas las mediciones (excelentes, buenas, aceptables, media, alta y crítica).
        """
        estado = self.classifier.clasificar(medicion.co2, medicion.pm10)
        
        return {
            "tipo": "medicion_actual",
            "id_sensor": medicion.id_sensor,
            "zona": medicion.zona,
            "lat": float(medicion.lat),
            "lng": float(medicion.lng),
            "co2": float(medicion.co2),
            "pm10": float(medicion.pm10),
            "temperatura": float(medicion.temperatura),
            "estado": estado.value,
            "timestamp": medicion.timestamp
        }
    
    def crear_alerta_desde_prediccion(self, prediccion: Prediccion) -> Optional[dict]:
        """
        Crea una alerta a partir de una predicción.
        Solo crea alerta si es del día siguiente (>= 12 horas).
        """
        if prediccion.horas_futura < 12:
            return None
        
        estado = self.classifier.clasificar(prediccion.co2_predicho, prediccion.pm10_predicho)
        
        return {
            "tipo": "prediccion_futura",
            "id_sensor": prediccion.id_sensor,
            "zona": prediccion.zona,
            "lat": float(prediccion.lat),
            "lng": float(prediccion.lng),
            "co2": float(prediccion.co2_predicho),
            "pm10": float(prediccion.pm10_predicho),
            "temperatura": float(prediccion.temperatura_predicha),
            "estado": estado.value,
            "timestamp": prediccion.timestamp_prediccion,
            "horas_futura": prediccion.horas_futura
        }
    
    def crear_alerta_desde_dict(self, datos: dict, tipo: str) -> dict:
        """
        Crea una alerta a partir de un diccionario.
        Útil para datos que vienen de fuentes externas.
        """
        if tipo == "medicion":
            estado = self.classifier.clasificar(
                datos.get('co2', 0),
                datos.get('pm10', 0)
            )
            return {
                "tipo": "medicion_actual",
                "id_sensor": datos.get('id_sensor', ''),
                "zona": datos.get('zona', ''),
                "lat": float(datos.get('lat', 0)),
                "lng": float(datos.get('lng', 0)),
                "co2": float(datos.get('co2', 0)),
                "pm10": float(datos.get('pm10', 0)),
                "temperatura": float(datos.get('temperatura', 0)),
                "estado": estado.value,
                "timestamp": datos.get('timestamp')
            }
        elif tipo == "prediccion":
            estado = self.classifier.clasificar(
                datos.get('co2_predicho', 0),
                datos.get('pm10_predicho', 0)
            )
            return {
                "tipo": "prediccion_futura",
                "id_sensor": datos.get('id_sensor', ''),
                "zona": datos.get('zona', ''),
                "lat": float(datos.get('lat', 0)),
                "lng": float(datos.get('lng', 0)),
                "co2": float(datos.get('co2_predicho', 0)),
                "pm10": float(datos.get('pm10_predicho', 0)),
                "temperatura": float(datos.get('temperatura_predicha', 0)),
                "estado": estado.value,
                "timestamp": datos.get('timestamp_prediccion'),
                "horas_futura": datos.get('horas_futura', 0)
            }
        return {}
