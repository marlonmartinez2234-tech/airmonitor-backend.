"""
Entidad de dominio para Mediciones.
Representa una medición de calidad del aire con lógica de negocio encapsulada.
"""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional
from app.shared.constants.quality_thresholds import QualityThresholds
from app.config import settings


class EstadoAire(str, Enum):
    """Estados posibles de la calidad del aire"""
    EXCELENTE = "excelente"
    BUENA = "buena"
    ACEPTABLE = "aceptable"
    MEDIA = "media"
    ALTA = "alta"
    CRITICA = "crítica"


@dataclass
class Medicion:
    """Entidad que representa una medición de calidad del aire"""
    id: Optional[str]
    id_sensor: str
    co2: float
    pm10: float
    temperatura: float
    hum: Optional[float]
    lat: float
    lng: float
    zona: str
    timestamp: datetime
    
    def __post_init__(self):
        """Valida y normaliza los datos después de la inicialización"""
        self.co2 = max(QualityThresholds.CO2_MINIMO, self.co2)
        self.pm10 = max(QualityThresholds.PM10_MINIMO, self.pm10)
        self.temperatura = max(QualityThresholds.TEMPERATURA_MINIMA, self.temperatura)
    
    def determinar_estado(self) -> EstadoAire:
        """
        Determina el estado de la calidad del aire usando los límites del backend.
        Usa pesos para determinar el estado general.
        """
        try:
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
                try:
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
                except Exception:
                    return 'buena'
            
            estado_co2 = _determinar_estado_individual(self.co2, 'co2')
            estado_pm10 = _determinar_estado_individual(self.pm10, 'pm10')
            estado_temp = _determinar_estado_individual(self.temperatura, 'temperatura')
            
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
        except Exception:
            # Fallback en caso de error
            return EstadoAire.BUENA
    
    def es_critica(self) -> bool:
        """Determina si la medición representa una situación crítica"""
        estado = self.determinar_estado()
        return estado in [EstadoAire.ALTA, EstadoAire.CRITICA]
    
    def to_dict(self) -> dict:
        """Convierte la entidad a diccionario"""
        return {
            'id': self.id,
            'id_sensor': self.id_sensor,
            'co2': self.co2,
            'pm10': self.pm10,
            'temperatura': self.temperatura,
            'hum': self.hum,
            'lat': self.lat,
            'lng': self.lng,
            'zona': self.zona,
            'estado': self.determinar_estado().value,
            'timestamp': self.timestamp
        }
