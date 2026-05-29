"""
Entidad de dominio para Sensores.
Representa un sensor de monitoreo de calidad del aire.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Sensor:
    """Entidad que representa un sensor de calidad del aire"""
    id_sensor: str
    zona: str
    lat: float
    lng: float
    co2: float
    pm10: float
    temperatura: float
    timestamp: datetime
    
    def to_dict(self) -> dict:
        """Convierte la entidad a diccionario"""
        return {
            'id_sensor': self.id_sensor,
            'zona': self.zona,
            'lat': self.lat,
            'lng': self.lng,
            'co2': self.co2,
            'pm25': self.pm25,
            'temperatura': self.temperatura,
            'timestamp': self.timestamp
        }
