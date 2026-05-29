"""
Implementación concreta del repositorio de sensores usando Firestore.
"""
from typing import List, Optional
from datetime import datetime
from firebase_admin import firestore
from app.domain.repositories.sensor_repository import ISensorRepository
from app.domain.entities.sensor import Sensor
from app.infrastructure.firebase_client import firebase_client


class FirestoreSensorRepository(ISensorRepository):
    """Implementación de repositorio de sensores con Firestore"""
    
    def __init__(self):
        self.db = firebase_client.db

    def _mapear_firestore_a_entidad(self, doc_id: str, data: dict) -> Sensor:
        """Mapea datos de Firestore a entidad Sensor"""
        return Sensor(
            id_sensor=doc_id,
            zona=data.get('zona', ''),
            lat=data.get('lat', 0),
            lng=data.get('lng', 0),
            co2=data.get('co2', 0),
            pm10=data.get('pm10', 0),
            temperatura=data.get('temperatura', 0),
            timestamp=data.get('timestamp', datetime.now())
        )
    
    def guardar(self, sensor: Sensor) -> str:
        """Guarda un nuevo sensor"""
        try:
            doc_ref = self.db.collection('sensores').document(sensor.id_sensor)
            sensor_data = sensor.to_dict()
            sensor_data['created_at'] = datetime.now()
            doc_ref.set(sensor_data)
            return sensor.id_sensor
        except Exception as e:
            raise Exception(f"Error guardando sensor: {str(e)}")
    
    def obtener_por_id(self, id_sensor: str) -> Optional[Sensor]:
        """Obtiene un sensor por su ID"""
        try:
            doc = self.db.collection('sensores').document(id_sensor).get()
            if doc.exists:
                return self._mapear_firestore_a_entidad(doc.id, doc.to_dict())
            return None
        except Exception as e:
            raise Exception(f"Error obteniendo sensor: {str(e)}")
    
    def obtener_todos(self) -> List[Sensor]:
        """Obtiene todos los sensores"""
        try:
            docs = self.db.collection('sensores').stream()
            return [self._mapear_firestore_a_entidad(doc.id, doc.to_dict()) for doc in docs]
        except Exception as e:
            raise Exception(f"Error obteniendo sensores: {str(e)}")
    
    def actualizar(self, id_sensor: str, datos: dict) -> bool:
        """Actualiza un sensor"""
        try:
            datos['updated_at'] = datetime.now()
            self.db.collection('sensores').document(id_sensor).update(datos)
            return True
        except Exception as e:
            raise Exception(f"Error actualizando sensor: {str(e)}")
    
    def eliminar(self, id_sensor: str) -> bool:
        """Elimina un sensor"""
        try:
            self.db.collection('sensores').document(id_sensor).delete()
            return True
        except Exception as e:
            raise Exception(f"Error eliminando sensor: {str(e)}")
