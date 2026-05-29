"""
Entidad de dominio para Predicciones.
Representa una predicción de calidad del aire futura.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from app.domain.entities.medicion import EstadoAire
from app.shared.constants.quality_thresholds import QualityThresholds
from app.config import settings


@dataclass
class Prediccion:
    """Entidad que representa una predicción de calidad del aire"""
    id_sensor: str
    horas_futura: int
    co2_predicho: float
    pm10_predicho: float
    temperatura_predicha: float
    confianza: float
    timestamp_prediccion: datetime
    zona: Optional[str] = None
    lat: Optional[float] = None
    lng: Optional[float] = None
    
    def __post_init__(self):
        """Valida y normaliza los datos después de la inicialización"""
        self.co2_predicho = max(QualityThresholds.CO2_MINIMO, self.co2_predicho)
        self.pm10_predicho = max(QualityThresholds.PM10_MINIMO, self.pm10_predicho)
        self.temperatura_predicha = max(QualityThresholds.TEMPERATURA_MINIMA, self.temperatura_predicha)
        self.confianza = max(0.0, min(1.0, self.confianza))
    
    def determinar_estado_predicho(self) -> EstadoAire:
        """Determina el estado predicho de la calidad del aire usando los límites del backend"""
        # Asignar pesos numéricos a cada estado
        pesos = {
            'excelente': 0,
            'buena': 1,
            'aceptable': 2,
            'media': 3,
            'alta': 4,
            'crítica': 5,
        }
        
        # Determinar estado individual de cada valor
        def _determinar_estado_individual(valor, tipo):
            if tipo == 'co2':
                if valor < settings.CO2_EXCELENTE:
                    return 'excelente'
                elif valor < settings.CO2_BUENA:
                    return 'buena'
                elif valor < settings.CO2_ACEPTABLE:
                    return 'aceptable'
                elif valor < settings.CO2_MEDIA:
                    return 'media'
                elif valor < settings.CO2_ALTA:
                    return 'alta'
                else:
                    return 'crítica'
            elif tipo == 'pm10':
                if valor < settings.PM10_EXCELENTE:
                    return 'excelente'
                elif valor < settings.PM10_BUENA:
                    return 'buena'
                elif valor < settings.PM10_ACEPTABLE:
                    return 'aceptable'
                elif valor < settings.PM10_MEDIA:
                    return 'media'
                elif valor < settings.PM10_ALTA:
                    return 'alta'
                else:
                    return 'crítica'
            elif tipo == 'temperatura':
                if valor < settings.TEMP_EXCELENTE:
                    return 'excelente'
                elif valor < settings.TEMP_BUENA:
                    return 'buena'
                elif valor < settings.TEMP_ACEPTABLE:
                    return 'aceptable'
                elif valor < settings.TEMP_MEDIA:
                    return 'media'
                elif valor < settings.TEMP_ALTA:
                    return 'alta'
                else:
                    return 'crítica'
            return 'buena'
        
        estado_co2 = _determinar_estado_individual(self.co2_predicho, 'co2')
        estado_pm10 = _determinar_estado_individual(self.pm10_predicho, 'pm10')
        estado_temp = _determinar_estado_individual(self.temperatura_predicha, 'temperatura')
        
        peso_co2 = pesos[estado_co2]
        peso_pm10 = pesos[estado_pm10]
        peso_temp = pesos[estado_temp]
        
        peso_promedio = (peso_co2 + peso_pm10 + peso_temp) / 3
        
        # Determinar estado basado en el peso promedio
        # Ajustado para ser más estricto: si 2 o más son críticas, es crítica
        if peso_promedio >= 4.0:  # Bajado de 4.5 a 4.0
            return EstadoAire.CRITICA
        elif peso_promedio >= 3.0:  # Bajado de 3.5 a 3.0
            return EstadoAire.ALTA
        elif peso_promedio >= 2.0:  # Bajado de 2.5 a 2.0
            return EstadoAire.MEDIA
        elif peso_promedio >= 1.0:  # Bajado de 1.5 a 1.0
            return EstadoAire.ACEPTABLE
        elif peso_promedio >= 0.0:  # Bajado de 0.5 a 0.0
            return EstadoAire.BUENA
        else:
            return EstadoAire.EXCELENTE
    
    def es_alerta(self) -> bool:
        """Determina si la predicción representa una alerta"""
        estado = self.determinar_estado_predicho()
        return estado in [EstadoAire.ALTA, EstadoAire.CRITICA]
    
    def to_dict(self) -> dict:
        """Convierte la entidad a diccionario"""
        return {
            'id_sensor': self.id_sensor,
            'horas_futura': self.horas_futura,
            'co2_predicho': self.co2_predicho,
            'pm10_predicho': self.pm10_predicho,
            'temperatura_predicha': self.temperatura_predicha,
            'estado_predicho': self.determinar_estado_predicho().value,
            'confianza': self.confianza,
            'timestamp_prediccion': self.timestamp_prediccion,
            'zona': self.zona,
            'lat': self.lat,
            'lng': self.lng
        }
