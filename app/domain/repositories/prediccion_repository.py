"""
Interfaz del repositorio de Predicciones.
Define el contrato para acceso a datos de predicciones.
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from app.domain.entities.prediccion import Prediccion


class IPrediccionRepository(ABC):
    """Interfaz para repositorio de predicciones"""
    
    @abstractmethod
    def guardar(self, prediccion: Prediccion) -> str:
        """Guarda una nueva predicción y retorna su ID"""
        pass
    
    @abstractmethod
    def obtener_por_id(self, prediccion_id: str) -> Optional[Prediccion]:
        """Obtiene una predicción por su ID"""
        pass
    
    @abstractmethod
    def obtener_por_sensor(self, id_sensor: str, limite: int = 10) -> List[Prediccion]:
        """Obtiene predicciones de un sensor específico"""
        pass
    
    @abstractmethod
    def obtener_ultimas(self, limite: int = 50) -> List[Prediccion]:
        """Obtiene las últimas predicciones"""
        pass
    
    @abstractmethod
    def obtener_todas(self) -> List[Prediccion]:
        """Obtiene todas las predicciones"""
        pass
