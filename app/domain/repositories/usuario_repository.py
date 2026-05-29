"""
Interfaz del repositorio de Usuarios.
Define el contrato para acceso a datos de usuarios.
"""
from abc import ABC, abstractmethod
from typing import Optional, Dict


class IUsuarioRepository(ABC):
    """Interfaz para repositorio de usuarios"""
    
    @abstractmethod
    def crear(self, email: str, password_hash: str, nombre: str, uid: str) -> Dict:
        """Crea un nuevo usuario"""
        pass
    
    @abstractmethod
    def obtener_por_uid(self, uid: str) -> Optional[Dict]:
        """Obtiene un usuario por su UID"""
        pass
    
    @abstractmethod
    def obtener_por_email(self, email: str) -> Optional[Dict]:
        """Obtiene un usuario por su email"""
        pass
    
    @abstractmethod
    def actualizar_ultima_conexion(self, uid: str) -> None:
        """Actualiza la fecha de última conexión"""
        pass
    
    @abstractmethod
    def habilitar_biometrico(self, uid: str, device_id: str) -> bool:
        """Marca un usuario con autenticación biométrica habilitada"""
        pass
    
    @abstractmethod
    def deshabilitar_biometrico(self, uid: str) -> bool:
        """Desmarca un usuario con autenticación biométrica"""
        pass
