"""
Implementación concreta del repositorio de predicciones usando Firestore.
"""
from typing import List, Optional
from datetime import datetime
from firebase_admin import firestore
from app.domain.repositories.prediccion_repository import IPrediccionRepository
from app.domain.entities.prediccion import Prediccion
from app.infrastructure.firebase_client import firebase_client


class FirestorePrediccionRepository(IPrediccionRepository):
    """Implementación de repositorio de predicciones con Firestore"""
    
    def __init__(self):
        self.db = firebase_client.db

    def _mapear_firestore_a_entidad(self, doc_id: str, data: dict) -> Prediccion:
        """Mapea datos de Firestore a entidad Prediccion"""
        return Prediccion(
            id_sensor=data.get('id_sensor', ''),
            horas_futura=data.get('horas_futura', 0),
            co2_predicho=data.get('co2_predicho', 0),
            pm10_predicho=data.get('pm10_predicho', 0),
            temperatura_predicha=data.get('temperatura_predicha', 0),
            confianza=data.get('confianza', 0.75),
            timestamp_prediccion=data.get('timestamp_prediccion', datetime.now()),
            zona=data.get('zona'),
            lat=data.get('lat'),
            lng=data.get('lng')
        )
    
    def guardar(self, prediccion: Prediccion) -> str:
        """Guarda una nueva predicción"""
        try:
            doc_ref = self.db.collection('predicciones').document()
            doc_ref.set(prediccion.to_dict())
            return doc_ref.id
        except Exception as e:
            raise Exception(f"Error guardando predicción: {str(e)}")
    
    def obtener_por_id(self, prediccion_id: str) -> Optional[Prediccion]:
        """Obtiene una predicción por su ID"""
        try:
            doc = self.db.collection('predicciones').document(prediccion_id).get()
            if doc.exists:
                return self._mapear_firestore_a_entidad(doc.id, doc.to_dict())
            return None
        except Exception as e:
            raise Exception(f"Error obteniendo predicción: {str(e)}")
    
    def obtener_por_sensor(self, id_sensor: str, limite: int = 10) -> List[Prediccion]:
        """Obtiene predicciones de un sensor específico"""
        try:
            docs = self.db.collection('predicciones')\
                .where('id_sensor', '==', id_sensor)\
                .order_by('timestamp_prediccion', direction=firestore.Query.DESCENDING)\
                .limit(limite)\
                .stream()
            
            return [self._mapear_firestore_a_entidad(doc.id, doc.to_dict()) for doc in docs]
        except Exception as e:
            raise Exception(f"Error obteniendo predicciones: {str(e)}")
    
    def obtener_ultimas(self, limite: int = 50) -> List[Prediccion]:
        """Obtiene las últimas predicciones"""
        try:
            docs = self.db.collection('predicciones')\
                .order_by('timestamp_prediccion', direction=firestore.Query.DESCENDING)\
                .limit(limite)\
                .stream()
            
            return [self._mapear_firestore_a_entidad(doc.id, doc.to_dict()) for doc in docs]
        except Exception as e:
            raise Exception(f"Error obteniendo últimas predicciones: {str(e)}")
    
    def obtener_todas(self) -> List[Prediccion]:
        """Obtiene todas las predicciones"""
        try:
            docs = self.db.collection('predicciones').stream()
            return [self._mapear_firestore_a_entidad(doc.id, doc.to_dict()) for doc in docs]
        except Exception as e:
            raise Exception(f"Error obteniendo todas las predicciones: {str(e)}")
