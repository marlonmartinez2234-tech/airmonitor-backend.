"""
Servicio de aplicación para Zonas.
Procesa mediciones y las agrupa por zona con promedios.
"""
from typing import List, Dict
from datetime import datetime, date, timedelta
from collections import defaultdict
from app.domain.repositories.medicion_repository import IMedicionRepository
from app.domain.entities.zona import Zona


class ZonaService:
    """Servicio de aplicación para gestión de zonas derivadas de mediciones"""
    
    def __init__(self, medicion_repository: IMedicionRepository):
        """
        Inicializa el servicio con inyección de dependencias.
        """
        self.medicion_repository = medicion_repository
    
    def obtener_zonas_con_promedios(self) -> List[Zona]:
        """
        Obtiene todas las zonas con sus promedios históricos.
        
        Proceso:
        1. Obtiene todas las mediciones
        2. Agrupa por zona
        3. Calcula promedios históricos (todas las mediciones)
        4. Ordena alfabéticamente por nombre de zona para consistencia
        """
        try:
            # Obtener todas las mediciones
            mediciones = self.medicion_repository.obtener_ultimas(limite=10000)
            print(f"DEBUG: Total mediciones obtenidas: {len(mediciones)}")
            
            if not mediciones:
                print("DEBUG: No se encontraron mediciones")
                return []
            
            # Agrupar mediciones por zona
            zonas_data = defaultdict(lambda: {
                'mediciones': [],
                'lats': [],
                'lngs': [],
                'nombre': None
            })
            
            for med in mediciones:
                # Manejar mediciones sin zona
                if not med.zona or med.zona.strip() == '':
                    zona_key = 'sin_zona'
                    nombre_zona = 'Sin zona'
                else:
                    zona_key = med.zona.lower().strip()
                    nombre_zona = med.zona
                
                # Guardar nombre de la zona
                if zonas_data[zona_key]['nombre'] is None:
                    zonas_data[zona_key]['nombre'] = nombre_zona
                
                # Acumular lat/lng para calcular promedio después
                zonas_data[zona_key]['lats'].append(med.lat)
                zonas_data[zona_key]['lngs'].append(med.lng)
                zonas_data[zona_key]['mediciones'].append(med)
            
            print(f"DEBUG: Total zonas encontradas: {len(zonas_data)}")
            
            # Crear entidades Zona con promedios
            zonas = []
            hoy = date.today()
            for zona_key, data in zonas_data.items():
                # Calcular promedio de lat/lng de todas las mediciones de la zona
                lat_promedio = sum(data['lats']) / len(data['lats'])
                lng_promedio = sum(data['lngs']) / len(data['lngs'])
                
                # Calcular promedios históricos
                co2_historico = sum(m.co2 for m in data['mediciones']) / len(data['mediciones'])
                pm10_historico = sum(m.pm10 for m in data['mediciones']) / len(data['mediciones'])
                temp_historico = sum(m.temperatura for m in data['mediciones']) / len(data['mediciones'])
                mediciones_total = len(data['mediciones'])
                
                print(f"DEBUG: Zona {zona_key}: co2_historico={co2_historico}, pm10_historico={pm10_historico}, temp_historico={temp_historico}")
                
                # Crear entidad Zona (usar promedios históricos como valores del día también)
                zona = Zona(
                    id=zona_key.replace(' ', '_'),
                    nombre=data['nombre'],
                    lat=lat_promedio,
                    lng=lng_promedio,
                    co2_promedio_dia=co2_historico,
                    pm10_promedio_dia=pm10_historico,
                    temperatura_promedio_dia=temp_historico,
                    mediciones_dia=mediciones_total,
                    co2_promedio_historico=co2_historico,
                    pm10_promedio_historico=pm10_historico,
                    temperatura_promedio_historico=temp_historico,
                    mediciones_total=mediciones_total,
                    ultima_actualizacion=datetime.now(),
                    fecha_dia=hoy
                )
                
                zonas.append(zona)
            
            # Ordenar alfabéticamente por nombre de zona para consistencia
            zonas.sort(key=lambda z: z.nombre.lower())
            
            return zonas
            
        except Exception as e:
            print(f"Error obteniendo zonas: {e}")
            return []
    
    def obtener_zona_por_nombre(self, nombre_zona: str) -> Zona:
        """
        Obtiene una zona específica por su nombre.
        """
        zonas = self.obtener_zonas_con_promedios()
        for zona in zonas:
            if zona.nombre.lower() == nombre_zona.lower():
                return zona
        raise ValueError(f"Zona '{nombre_zona}' no encontrada")
