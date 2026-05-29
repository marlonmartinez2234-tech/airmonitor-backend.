"""
Implementación concreta del repositorio de usuarios usando Firestore.
"""
from typing import Optional, Dict
from datetime import datetime
from firebase_admin import firestore, auth
from app.domain.repositories.usuario_repository import IUsuarioRepository
from app.infrastructure.firebase_client import firebase_client


class FirestoreUsuarioRepository(IUsuarioRepository):
    """Implementación de repositorio de usuarios con Firestore"""
    
    def __init__(self):
        self.db = firebase_client.db

    def crear(self, email: str, password_hash: str, nombre: str, uid: str) -> Dict:
        """Crea un nuevo usuario"""
        try:
            usuario_data = {
                'uid': uid,
                'email': email,
                'nombre': nombre,
                'password_hash': password_hash,
                'created_at': datetime.now(),
            }
            self.db.collection('usuarios').document(uid).set(usuario_data)
            return usuario_data
        except Exception as e:
            raise Exception(f"Error creando usuario: {str(e)}")
    
    def obtener_por_uid(self, uid: str) -> Optional[Dict]:
        """Obtiene un usuario por su UID"""
        try:
            doc = self.db.collection('usuarios').document(uid).get()
            if doc.exists:
                return doc.to_dict()
            return None
        except Exception as e:
            raise Exception(f"Error obteniendo usuario: {str(e)}")
    
    def obtener_por_email(self, email: str) -> Optional[Dict]:
        """Obtiene un usuario por su email"""
        try:
            docs = self.db.collection('usuarios').where('email', '==', email).limit(1).stream()
            for doc in docs:
                return doc.to_dict()
            return None
        except Exception as e:
            raise Exception(f"Error obteniendo usuario por email: {str(e)}")
    
    def actualizar_ultima_conexion(self, uid: str) -> None:
        """Actualiza la fecha de última conexión"""
        try:
            doc_ref = self.db.collection('usuarios').document(uid)
            doc_ref.update({'ultima_conexion': datetime.now()})
        except Exception as e:
            raise Exception(f"Error actualizando última conexión: {str(e)}")
    
    def habilitar_biometrico(self, uid: str, device_id: str) -> bool:
        """Marca un usuario con autenticación biométrica habilitada"""
        try:
            self.db.collection('usuarios').document(uid).update({
                "biometric_enabled": True,
                "biometric_device_id": device_id,
                "biometric_enabled_at": datetime.now()
            })
            return True
        except Exception as e:
            raise Exception(f"Error habilitando biométrico: {str(e)}")
    
    def deshabilitar_biometrico(self, uid: str) -> bool:
        """Desmarca un usuario con autenticación biométrica"""
        try:
            self.db.collection('usuarios').document(uid).update({
                "biometric_enabled": False,
                "biometric_disabled_at": datetime.now()
            })
            return True
        except Exception as e:
            raise Exception(f"Error deshabilitando biométrico: {str(e)}")
