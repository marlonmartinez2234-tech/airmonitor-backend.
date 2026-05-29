"""
Interfaz del repositorio de Sensores.
Define el contrato para acceso a datos de sensores.
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from app.domain.entities.sensor import Sensor


class ISensorRepository(ABC):
    """Interfaz para repositorio de sensores"""
    
    @abstractmethod
    def guardar(self, sensor: Sensor) -> str:
        """Guarda un nuevo sensor y retorna su ID"""
        pass
    
    @abstractmethod
    def obtener_por_id(self, id_sensor: str) -> Optional[Sensor]:
        """Obtiene un sensor por su ID"""
        pass
    
    @abstractmethod
    def obtener_todos(self) -> List[Sensor]:
        """Obtiene todos los sensores"""
        pass
    
    @abstractmethod
    def actualizar(self, id_sensor: str, datos: dict) -> bool:
        """Actualiza un sensor"""
        pass
    
    @abstractmethod
    def eliminar(self, id_sensor: str) -> bool:
        """Elimina un sensor"""
        pass
