"""
Servicio para preparación de datos.
Responsable de preparar datos para entrenamiento y predicción.
"""
from typing import List, Dict, Tuple
import numpy as np
from app.shared.constants.quality_thresholds import MLConfig, QualityThresholds


class DataPreparer:
    """Servicio para preparación de datos de entrenamiento y predicción"""
    
    @staticmethod
    def preparar_datos_entrenamiento(datos: List[Dict]) -> Tuple[np.ndarray, np.ndarray]:
        """
        Prepara datos para entrenamiento del modelo.
        
        Args:
            datos: Lista de diccionarios con datos de mediciones
            
        Returns:
            Tupla con (X_train, y_train)
        """
        X_train = []
        y_train = []
        
        for i in range(len(datos) - MLConfig.TIME_WINDOW):
            ventana = [[
                d.get('co2', QualityThresholds.CO2_DEFAULT),
                d.get('pm10', QualityThresholds.PM10_DEFAULT),
                d.get('temperatura', QualityThresholds.TEMPERATURA_DEFAULT)
            ] for d in datos[i:i+MLConfig.TIME_WINDOW]]
            
            objetivo = [
                datos[i+MLConfig.TIME_WINDOW].get('co2', QualityThresholds.CO2_DEFAULT),
                datos[i+MLConfig.TIME_WINDOW].get('pm10', QualityThresholds.PM10_DEFAULT),
                datos[i+MLConfig.TIME_WINDOW].get('temperatura', QualityThresholds.TEMPERATURA_DEFAULT)
            ]
            
            X_train.append(ventana)
            y_train.append(objetivo)
        
        return np.array(X_train), np.array(y_train)
    
    @staticmethod
    def preparar_datos_prediccion(mediciones: List) -> np.ndarray:
        """
        Prepara datos para predicción del modelo.
        
        Args:
            mediciones: Lista de entidades Medicion
            
        Returns:
            Array numpy con datos preparados para predicción
        """
        datos = [[
            m.co2,
            m.pm10,
            m.temperatura
        ] for m in mediciones[-MLConfig.TIME_WINDOW:]]
        
        return np.array(datos)
    
    @staticmethod
    def calcular_efectividad(history, y_train) -> float:
        """
        Calcula la efectividad del modelo basado en MAE.
        
        Args:
            history: Historial del entrenamiento
            y_train: Datos de entrenamiento
            
        Returns:
            Efectividad del modelo en porcentaje
        """
        mae_final = float(history.history['mae'][-1])
        promedio_valor = np.mean(y_train) if len(y_train) > 0 else 500
        error_relativo = (mae_final / promedio_valor) if promedio_valor > 0 else 0
        efectividad = max(0, min(100, (1 - error_relativo) * 100))
        return round(efectividad, 1)
