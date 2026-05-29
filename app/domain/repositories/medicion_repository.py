"""
Interfaz del repositorio de Mediciones.
Define el contrato para acceso a datos de mediciones.
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from datetime import datetime
from app.domain.entities.medicion import Medicion


class IMedicionRepository(ABC):
    """Interfaz para repositorio de mediciones"""
    
    @abstractmethod
    def guardar(self, medicion: Medicion) -> str:
        """Guarda una nueva medición y retorna su ID"""
        pass
    
    @abstractmethod
    def obtener_por_id(self, medicion_id: str) -> Optional[Medicion]:
        """Obtiene una medición por su ID"""
        pass
    
    @abstractmethod
    def obtener_por_sensor(self, id_sensor: str, limite: int = 100) -> List[Medicion]:
        """Obtiene mediciones de un sensor específico"""
        pass
    
    @abstractmethod
    def obtener_ultimas(self, limite: int = 100) -> List[Medicion]:
        """Obtiene las últimas mediciones de todos los sensores"""
        pass
    
    @abstractmethod
    def obtener_entre_fechas(
        self, 
        fecha_inicio: datetime, 
        fecha_fin: datetime,
        id_sensor: Optional[str] = None
    ) -> List[Medicion]:
        """Obtiene mediciones en un rango de fechas"""
        pass
    
    @abstractmethod
    def obtener_por_zona(self, zona: str, limite: int = 100) -> List[Medicion]:
        """Obtiene las últimas mediciones de una zona específica"""
        pass
    
    @abstractmethod
    def obtener_todas_por_zonas(self, limite: int = 100) -> dict:
        """Obtiene las últimas mediciones agrupadas por zona (incluye 'sin zona')"""
        pass
