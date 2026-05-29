"""
Servicio para normalización de datos.
Responsable de aplicar normalización z-score a los datos de entrada.
"""
from typing import List, Tuple
import numpy as np
from app.domain.entities.medicion import Medicion


class DataNormalizer:
    """Servicio para normalización de datos usando z-score"""
    
    @staticmethod
    def normalizar_datos(mediciones: List[Medicion]) -> Tuple[np.ndarray, dict]:
        """
        Normaliza los datos de mediciones usando z-score.
        
        Args:
            mediciones: Lista de mediciones a normalizar
            
        Returns:
            Tupla con (datos normalizados, estadísticas de normalización)
        """
        if not mediciones:
            return np.array([]), {}
        
        # Extraer valores
        co2_values = [m.co2 for m in mediciones]
        pm10_values = [m.pm10 for m in mediciones]
        temp_values = [m.temperatura for m in mediciones]
        
        # Calcular estadísticas
        co2_mean = np.mean(co2_values)
        co2_std = np.std(co2_values) if len(co2_values) > 1 else 1
        
        pm10_mean = np.mean(pm10_values)
        pm10_std = np.std(pm10_values) if len(pm10_values) > 1 else 1
        
        temp_mean = np.mean(temp_values)
        temp_std = np.std(temp_values) if len(temp_values) > 1 else 1
        
        # Normalizar datos (z-score)
        datos_normalizados = np.array([[
            (m.co2 - co2_mean) / co2_std if co2_std > 0 else 0,
            (m.pm10 - pm10_mean) / pm10_std if pm10_std > 0 else 0,
            (m.temperatura - temp_mean) / temp_std if temp_std > 0 else 0
        ] for m in mediciones])
        
        # Guardar estadísticas para desnormalización
        estadisticas = {
            'co2_mean': co2_mean,
            'co2_std': co2_std,
            'pm10_mean': pm10_mean,
            'pm10_std': pm10_std,
            'temp_mean': temp_mean,
            'temp_std': temp_std
        }
        
        return datos_normalizados, estadisticas
    
    @staticmethod
    def desnormalizar_prediccion(prediccion_normalizada: list, estadisticas: dict) -> Tuple[float, float, float]:
        """
        Desnormaliza una predicción usando las estadísticas de normalización.
        
        Args:
            prediccion_normalizada: Predicción normalizada del modelo
            estadisticas: Estadísticas usadas para normalización
            
        Returns:
            Tupla con (co2_predicho, pm10_predicho, temperatura_predicha)
        """
        co2_predicho = prediccion_normalizada[0] * estadisticas['co2_std'] + estadisticas['co2_mean']
        pm10_predicho = prediccion_normalizada[1] * estadisticas['pm10_std'] + estadisticas['pm10_mean']
        temperatura_predicha = prediccion_normalizada[2] * estadisticas['temp_std'] + estadisticas['temp_mean']
        
        # Validar que los valores sean positivos
        co2_predicho = max(0, float(co2_predicho))
        pm10_predicho = max(0, float(pm10_predicho))
        temperatura_predicha = float(temperatura_predicha)
        
        return co2_predicho, pm10_predicho, temperatura_predicha
    
    @staticmethod
    def rellenar_ventana(datos: np.ndarray, target_size: int) -> np.ndarray:
        """
        Rellena los datos para alcanzar el tamaño de ventana requerido.
        
        Args:
            datos: Datos actuales
            target_size: Tamaño objetivo de la ventana
            
        Returns:
            Datos rellenados al tamaño objetivo
        """
        if len(datos) >= target_size:
            return datos[:target_size]
        
        # Repetir datos hasta alcanzar el tamaño objetivo
        repeticiones = (target_size // len(datos)) + 1
        datos_rellenados = np.vstack([datos] * repeticiones)[:target_size]
        
        return datos_rellenados
