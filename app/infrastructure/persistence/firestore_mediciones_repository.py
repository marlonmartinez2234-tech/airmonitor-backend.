"""
Implementación concreta del repositorio de mediciones usando Firestore.
"""
from typing import List, Optional
from datetime import datetime
from firebase_admin import firestore
from app.domain.repositories.medicion_repository import IMedicionRepository
from app.domain.entities.medicion import Medicion
from app.infrastructure.firebase_client import firebase_client


class FirestoreMedicionRepository(IMedicionRepository):
    """Implementación de repositorio de mediciones con Firestore"""
    
    def __init__(self):
        self.db = firebase_client.db

    def _mapear_firestore_a_entidad(self, doc_id: str, data: dict) -> Medicion:
        """Mapea datos de Firestore a entidad Medicion"""
        print(f"DEBUG: Mapeando documento {doc_id}, tiene 'fields': {'fields' in data}")
        print(f"DEBUG: Datos crudos: {data}")
        
        # Verificar si tiene estructura de Firestore con 'fields'
        if 'fields' in data:
            fields = data['fields']
            co2 = self._extraer_valor_firestore(fields.get('co2'))
            temperatura = self._extraer_valor_firestore(fields.get('temp'))
            hum = self._extraer_valor_firestore(fields.get('hum'))
            pm10 = self._extraer_valor_firestore(fields.get('dust'))
            zona = self._extraer_valor_firestore(fields.get('zona'))
            timestamp = self._extraer_valor_firestore(fields.get('timestamp'))
            
            print(f"DEBUG: Valores extraídos (fields): co2={co2}, temp={temperatura}, dust={pm10}")
            
            # Extraer geopoint - manejar ambos formatos
            posicion = fields.get('posicion')
            lat, lng = self._extraer_geopoint(posicion)
            
            id_sensor = data.get('id_sensor', doc_id)
        else:
            # Estructura antigua o SDK nativo directo
            co2 = data.get('co2', 0)
            temperatura = data.get('temp', data.get('temperatura', 0))
            hum = data.get('hum')
            pm10 = data.get('dust', data.get('pm10', 0))
            
            print(f"DEBUG: Valores extraídos (SDK): co2={co2}, temp={temperatura}, dust={pm10}")
            
            # Extraer geopoint - manejar ambos formatos
            posicion = data.get('posicion')
            lat, lng = self._extraer_geopoint(posicion)
            
            # Si no hay posicion, intentar con lat/lng directos
            if lat == 0 and lng == 0:
                lat = data.get('lat', 0)
                lng = data.get('lng', 0)
            
            zona = data.get('zona', '')
            timestamp = data.get('timestamp', datetime.now())
            id_sensor = data.get('id_sensor', doc_id)
        
        return Medicion(
            id=doc_id,
            id_sensor=id_sensor,
            co2=co2,
            pm10=pm10,
            temperatura=temperatura,
            hum=hum,
            lat=lat,
            lng=lng,
            zona=zona,
            timestamp=timestamp if isinstance(timestamp, datetime) else datetime.now()
        )
    
    def _extraer_geopoint(self, posicion) -> tuple:
        """Extrae lat/lng de un geopoint en cualquier formato"""
        if posicion is None:
            return 0, 0
        
        # Si es un objeto GeoPoint de Firestore SDK
        if hasattr(posicion, 'latitude') and hasattr(posicion, 'longitude'):
            return float(posicion.latitude), float(posicion.longitude)
        
        # Si es un diccionario con geoPointValue (API REST)
        if isinstance(posicion, dict):
            if 'geoPointValue' in posicion:
                geo = posicion['geoPointValue']
                return float(geo.get('latitude', 0)), float(geo.get('longitude', 0))
            elif 'latitude' in posicion and 'longitude' in posicion:
                return float(posicion['latitude']), float(posicion['longitude'])
        
        return 0, 0
    
    def _extraer_valor_firestore(self, campo: Optional[dict]) -> any:
        """Extrae valor de campo Firestore independientemente del tipo"""
        if not campo or not isinstance(campo, dict):
            return None
        
        for tipo_valor in ['integerValue', 'doubleValue', 'stringValue', 'booleanValue', 'timestampValue']:
            if tipo_valor in campo:
                valor = campo[tipo_valor]
                if tipo_valor == 'integerValue' and valor:
                    return int(valor)
                elif tipo_valor == 'doubleValue' and valor:
                    return float(valor)
                return valor
        return None
    
    def guardar(self, medicion: Medicion) -> str:
        """Guarda una nueva medición"""
        try:
            doc_ref = self.db.collection('mediciones_01').document()
            doc_ref.set(medicion.to_dict())
            return doc_ref.id
        except Exception as e:
            raise Exception(f"Error guardando medición: {str(e)}")
    
    def obtener_por_id(self, medicion_id: str) -> Optional[Medicion]:
        """Obtiene una medición por su ID"""
        try:
            doc = self.db.collection('mediciones_01').document(medicion_id).get()
            if doc.exists:
                return self._mapear_firestore_a_entidad(doc.id, doc.to_dict())
            return None
        except Exception as e:
            raise Exception(f"Error obteniendo medición: {str(e)}")
    
    def obtener_por_sensor(self, id_sensor: str, limite: int = 100) -> List[Medicion]:
        """Obtiene mediciones de un sensor específico"""
        try:
            docs = self.db.collection('mediciones_01')\
                .where('id_sensor', '==', id_sensor)\
                .order_by('timestamp', direction=firestore.Query.DESCENDING)\
                .limit(limite)\
                .stream()
            
            return [self._mapear_firestore_a_entidad(doc.id, doc.to_dict()) for doc in docs]
        except Exception as e:
            raise Exception(f"Error obteniendo mediciones: {str(e)}")
    
    def obtener_ultimas(self, limite: int = 100) -> List[Medicion]:
        """Obtiene las últimas mediciones de todos los sensores"""
        try:
            docs = self.db.collection('mediciones_01')\
                .order_by('timestamp', direction=firestore.Query.DESCENDING)\
                .limit(limite)\
                .stream()
            
            return [self._mapear_firestore_a_entidad(doc.id, doc.to_dict()) for doc in docs]
        except Exception as e:
            error_msg = str(e)
            if '429' in error_msg or 'Quota exceeded' in error_msg:
                raise Exception(f"Error obteniendo últimas mediciones: Cuota de Firebase excedida. Por favor reduce la frecuencia de las solicitudes.")
            raise Exception(f"Error obteniendo últimas mediciones: {str(e)}")
    
    def obtener_entre_fechas(
        self, 
        fecha_inicio: datetime, 
        fecha_fin: datetime,
        id_sensor: Optional[str] = None
    ) -> List[Medicion]:
        """Obtiene mediciones en un rango de fechas"""
        try:
            query = self.db.collection('mediciones_01')\
                .where('timestamp', '>=', fecha_inicio)\
                .where('timestamp', '<=', fecha_fin)
            
            if id_sensor:
                query = query.where('id_sensor', '==', id_sensor)
            
            docs = query.order_by('timestamp', direction=firestore.Query.DESCENDING).stream()
            return [self._mapear_firestore_a_entidad(doc.id, doc.to_dict()) for doc in docs]
        except Exception as e:
            raise Exception(f"Error obteniendo mediciones entre fechas: {str(e)}")
    
    def obtener_por_zona(self, zona: str, limite: int = None) -> List[Medicion]:
        """Obtiene las últimas mediciones de una zona específica"""
        try:
            # Obtener todas las mediciones ordenadas por timestamp (sin índice compuesto)
            # Si limite es None, traer todas las mediciones
            query = self.db.collection('mediciones_01')\
                .order_by('timestamp', direction=firestore.Query.DESCENDING)
            
            if limite is not None:
                query = query.limit(limite)
            
            docs = query.stream()
            
            # Filtrar por zona en Python
            mediciones = []
            zonas_encontradas = set()
            for doc in docs:
                medicion = self._mapear_firestore_a_entidad(doc.id, doc.to_dict())
                zonas_encontradas.add(medicion.zona)
                if medicion.zona == zona:
                    mediciones.append(medicion)
                    if limite is not None and len(mediciones) >= limite:
                        break
            
            print(f"DEBUG: Buscando zona '{zona}'")
            print(f"DEBUG: Zonas encontradas en mediciones: {zonas_encontradas}")
            print(f"DEBUG: Mediciones con zona '{zona}': {len(mediciones)}")
            print(f"DEBUG: Zona '{zona}' está en zonas_encontradas: {zona in zonas_encontradas}")
            
            return mediciones
        except Exception as e:
            raise Exception(f"Error obteniendo mediciones por zona: {str(e)}")
    
    def obtener_todas_por_zonas(self, limite: int = 100) -> dict:
        """Obtiene las últimas mediciones agrupadas por zona (incluye 'sin zona')"""
        try:
            # Obtener todas las mediciones
            docs = self.db.collection('mediciones_01')\
                .order_by('timestamp', direction=firestore.Query.DESCENDING)\
                .stream()
            
            # Agrupar por zona
            zonas = {}
            for doc in docs:
                medicion = self._mapear_firestore_a_entidad(doc.id, doc.to_dict())
                zona = medicion.zona if medicion.zona else 'sin zona'
                
                if zona not in zonas:
                    zonas[zona] = []
                
                if len(zonas[zona]) < limite:
                    zonas[zona].append(medicion)
            
            return zonas
        except Exception as e:
            raise Exception(f"Error obteniendo mediciones por zonas: {str(e)}")
    
    def obtener_tendencia_dia(self) -> List[dict]:
        """Obtiene el promedio de CO2 por hora del día actual"""
        try:
            from datetime import datetime, timedelta
            
            # Obtener inicio del día actual
            hoy = datetime.now()
            inicio_dia = hoy.replace(hour=0, minute=0, second=0, microsecond=0)
            
            # Obtener mediciones del día actual
            docs = self.db.collection('mediciones_01')\
                .where('timestamp', '>=', inicio_dia)\
                .order_by('timestamp', direction=firestore.Query.ASCENDING)\
                .stream()
            
            # Agrupar por hora (6am, 9am, 12pm, 3pm, 6pm, 9pm)
            horas = {
                6: [],
                9: [],
                12: [],
                15: [],
                18: [],
                21: []
            }
            
            for doc in docs:
                medicion = self._mapear_firestore_a_entidad(doc.id, doc.to_dict())
                hora = medicion.timestamp.hour
                
                # Asignar a la hora más cercana
                for h in horas.keys():
                    if abs(hora - h) <= 2:
                        horas[h].append(medicion.co2)
                        break
            
            # Calcular promedio por hora
            tendencia = []
            for hora, valores in horas.items():
                if valores:
                    promedio = float(sum(valores) / len(valores))
                    etiqueta_hora = f"{hora}am" if hora < 12 else f"{hora-12}pm"
                    tendencia.append({
                        "hora": etiqueta_hora,
                        "valor": promedio
                    })
            
            # Ordenar por hora
            orden_horas = {6: 0, 9: 1, 12: 2, 15: 3, 18: 4, 21: 5}
            tendencia.sort(key=lambda x: orden_horas.get(int(x["hora"].replace("am", "").replace("pm", "").replace("12", "12")), 0))
            
            # Si no hay datos, retornar datos simulados
            if not tendencia:
                return [
                    {"hora": "6am", "valor": 380},
                    {"hora": "9am", "valor": 450},
                    {"hora": "12pm", "valor": 620},
                    {"hora": "3pm", "valor": 710},
                    {"hora": "6pm", "valor": 680},
                    {"hora": "9pm", "valor": 540}
                ]
            
            return tendencia
        except Exception as e:
            raise Exception(f"Error obteniendo tendencia del día: {str(e)}")
