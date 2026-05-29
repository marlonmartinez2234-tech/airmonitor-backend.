"""
Servicio de aplicación para mapa de calor.
Orquesta la lógica de mapas de calor usando repositorios.
"""
from typing import Dict, List
from datetime import datetime
import numpy as np
from app.domain.repositories.medicion_repository import IMedicionRepository
from app.shared.constants.quality_thresholds import MapConfig


class MapaCalorService:
    """Servicio de aplicación para gestión de mapas de calor"""
    
    def __init__(self, medicion_repository: IMedicionRepository):
        """
        Inicializa el servicio con inyección de dependencias.
        """
        self.medicion_repository = medicion_repository
    
    def obtener_puntos_mapa_calor(self, tipo: str = 'co2') -> Dict:
        """
        Obtiene puntos para el mapa de calor.
        
        Args:
            tipo: 'co2', 'pm10' o 'temperatura'
        """
        try:
            mediciones = self.medicion_repository.obtener_ultimas(
                limite=MapConfig.MAX_MEASUREMENTS_FOR_MAP
            )
            
            if not mediciones:
                return self._respuesta_vacia(tipo)
            
            puntos = self._extraer_puntos_por_tipo(mediciones, tipo)
            
            # Interpolación para generar grid suave
            if len(puntos) >= MapConfig.MIN_POINTS_FOR_INTERPOLATION:
                puntos_interpolados = self._interpolar_puntos(puntos)
                puntos.extend(puntos_interpolados)
            
            return {
                'tipo': tipo,
                'puntos': puntos,
                'timestamp': datetime.now().isoformat(),
                'zoom_recomendado': MapConfig.DEFAULT_ZOOM,
            }
        except Exception as e:
            import traceback
            print(f"Error en obtener_puntos_mapa_calor: {str(e)}")
            print(f"Traceback: {traceback.format_exc()}")
            return self._respuesta_vacia(tipo)
    
    def obtener_zonas_criticas(self, umbral_co2: float = 800, umbral_pm10: float = 50) -> List[Dict]:
        """Identifica zonas críticas de contaminación"""
        try:
            mediciones = self.medicion_repository.obtener_ultimas()
            zonas_criticas = []
            
            for medicion in mediciones:
                if medicion.co2 > umbral_co2 or medicion.pm10 > umbral_pm10:
                    zonas_criticas.append({
                        'id_sensor': medicion.id_sensor,
                        'zona': medicion.zona,
                        'lat': medicion.lat,
                        'lng': medicion.lng,
                        'co2': medicion.co2,
                        'pm10': medicion.pm10,
                        'timestamp': medicion.timestamp,
                    })
            
            return sorted(zonas_criticas, key=lambda x: x['co2'] + x['pm10'], reverse=True)
        except Exception as e:
            import traceback
            print(f"Error en obtener_zonas_criticas: {str(e)}")
            print(f"Traceback: {traceback.format_exc()}")
            return []
    
    def _respuesta_vacia(self, tipo: str) -> Dict:
        """Retorna respuesta vacía cuando no hay datos"""
        return {
            'tipo': tipo,
            'puntos': [],
            'timestamp': datetime.now().isoformat(),
            'zoom_recomendado': MapConfig.DEFAULT_ZOOM,
        }
    
    def _extraer_puntos_por_tipo(self, mediciones: List, tipo: str) -> List[Dict]:
        """Extrae puntos filtrados por tipo de dato"""
        puntos = []
        
        for medicion in mediciones:
            valor = self._obtener_valor_por_tipo(medicion, tipo)
            
            if valor is not None:
                puntos.append({
                    'lat': medicion.lat,
                    'lng': medicion.lng,
                    'valor': valor,
                    'peso': MapConfig.ORIGINAL_WEIGHT,
                })
        
        return puntos
    
    def _obtener_valor_por_tipo(self, medicion, tipo: str) -> float:
        """Obtiene el valor según el tipo solicitado"""
        if tipo == 'co2':
            return medicion.co2
        elif tipo == 'pm10':
            return medicion.pm10
        elif tipo == 'temperatura':
            return medicion.temperatura
        return None
    
    def _interpolar_puntos(self, puntos: List[Dict]) -> List[Dict]:
        """Interpola puntos usando IDW para suavizar el mapa de calor"""
        try:
            lats = [p['lat'] for p in puntos]
            lngs = [p['lng'] for p in puntos]
            valores = [p['valor'] for p in puntos]
            
            if len(lats) < MapConfig.MIN_POINTS_FOR_INTERPOLATION:
                return []
            
            # Crear grid
            lat_min, lat_max = min(lats), max(lats)
            lng_min, lng_max = min(lngs), max(lngs)
            
            lat_grid = np.linspace(lat_min, lat_max, MapConfig.GRID_POINTS)
            lng_grid = np.linspace(lng_min, lng_max, MapConfig.GRID_POINTS)
            
            # Interpolar usando IDW
            puntos_originales = np.column_stack((lats, lngs))
            puntos_interpolados = []
            
            for lat in lat_grid:
                for lng in lng_grid:
                    punto = np.array([lat, lng])
                    distancias = np.linalg.norm(puntos_originales - punto, axis=1)
                    
                    if min(distancias) < 0.001:
                        valor_interpolado = valores[np.argmin(distancias)]
                    else:
                        pesos = 1 / (distancias ** MapConfig.IDW_POWER)
                        valor_interpolado = np.sum(np.array(valores) * pesos) / np.sum(pesos)
                    
                    # Validar que el valor no sea NaN o Infinity
                    if not np.isfinite(valor_interpolado):
                        continue
                    
                    puntos_interpolados.append({
                        'lat': float(lat),
                        'lng': float(lng),
                        'valor': float(valor_interpolado),
                        'peso': MapConfig.INTERPOLATED_WEIGHT,
                    })
            
            return puntos_interpolados
        except Exception:
            return []
