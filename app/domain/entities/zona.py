"""
Entidad de dominio para Zonas.
Representa una zona geográfica con estadísticas agregadas de mediciones.
"""
from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional
from app.shared.constants.quality_thresholds import QualityThresholds


class EstadoAire(str):
    """Estados posibles de la calidad del aire"""
    EXCELENTE = "excelente"
    BUENA = "buena"
    ACEPTABLE = "aceptable"
    MEDIA = "media"
    ALTA = "alta"
    CRITICA = "crítica"


@dataclass
class Zona:
    """Entidad que representa una zona con estadísticas agregadas"""
    id: str
    nombre: str
    lat: float
    lng: float
    
    # Promedios del día
    co2_promedio_dia: float
    pm10_promedio_dia: float
    temperatura_promedio_dia: float
    mediciones_dia: int
    
    # Promedios históricos
    co2_promedio_historico: float
    pm10_promedio_historico: float
    temperatura_promedio_historico: float
    mediciones_total: int
    
    # Timestamps
    ultima_actualizacion: datetime
    fecha_dia: date
    
    def __post_init__(self):
        """Valida y normaliza los datos después de la inicialización"""
        self.co2_promedio_dia = max(QualityThresholds.CO2_MINIMO, self.co2_promedio_dia)
        self.pm10_promedio_dia = max(QualityThresholds.PM10_MINIMO, self.pm10_promedio_dia)
        self.temperatura_promedio_dia = max(QualityThresholds.TEMPERATURA_MINIMA, self.temperatura_promedio_dia)
    
    def determinar_estado(self) -> str:
        """
        Determina el estado de la calidad del aire basado en promedios del día.
        Usa los 6 estados: excelente, buena, aceptable, media, alta, crítica.
        """
        from app.config import settings
        
        if (self.co2_promedio_dia >= settings.CO2_CRITICA or 
            self.pm10_promedio_dia >= settings.PM10_CRITICA):
            return EstadoAire.CRITICA
        elif (self.co2_promedio_dia >= settings.CO2_ALTA or 
              self.pm10_promedio_dia >= settings.PM10_ALTA):
            return EstadoAire.ALTA
        elif (self.co2_promedio_dia >= settings.CO2_MEDIA or 
              self.pm10_promedio_dia >= settings.PM10_MEDIA):
            return EstadoAire.MEDIA
        elif (self.co2_promedio_dia >= settings.CO2_ACEPTABLE or 
              self.pm10_promedio_dia >= settings.PM10_ACEPTABLE):
            return EstadoAire.ACEPTABLE
        elif (self.co2_promedio_dia >= settings.CO2_BUENA or 
              self.pm10_promedio_dia >= settings.PM10_BUENA):
            return EstadoAire.BUENA
        return EstadoAire.EXCELENTE
    
    def to_dict(self) -> dict:
        """Convierte la entidad a diccionario compatible con frontend"""
        return {
            'id': self.id,
            'zona': self.nombre,
            'lat': float(self.lat),
            'lng': float(self.lng),
            'co2': float(self.co2_promedio_dia),
            'pm10': float(self.pm10_promedio_dia),
            'temperatura': float(self.temperatura_promedio_dia),
            'estado': self.determinar_estado(),
            'mediciones_dia': self.mediciones_dia,
            'co2_historico': float(self.co2_promedio_historico),
            'pm10_historico': float(self.pm10_promedio_historico),
            'temperatura_historico': float(self.temperatura_promedio_historico),
            'mediciones_total': self.mediciones_total,
            'ultima_actualizacion': self.ultima_actualizacion.isoformat()
        }
