"""
Umbrales de calidad del aire según estándares internacionales.
Centralizados para evitar duplicación y facilitar configuración.
"""

class QualityThresholds:
    """Umbrales para clasificación de calidad del aire"""
    
    # CO2 (ppm)
    CO2_BUENA_MAX = 550
    CO2_MODERADA_MAX = 800
    
    # PM10 (µg/m³)
    PM10_BUENA_MAX = 25
    PM10_MODERADA_MAX = 50
    
    # Temperatura (°C)
    TEMPERATURA_ALTA = 35
    
    # Valores por defecto para predicciones
    CO2_MINIMO = 0
    PM10_MINIMO = 0
    TEMPERATURA_MINIMA = 0
    
    # Valores por defecto para predicciones simples
    CO2_DEFAULT = 400
    PM10_DEFAULT = 15
    TEMPERATURA_DEFAULT = 25


class MLConfig:
    """Configuración de modelos de Machine Learning"""
    
    # Configuración de entrenamiento
    EPOCHS = 50
    BATCH_SIZE = 8
    MIN_TRAINING_SAMPLES = 20
    
    # Configuración del modelo CNN
    CONV1_FILTERS = 64
    CONV1_KERNEL_SIZE = 3
    CONV2_FILTERS = 32
    CONV2_KERNEL_SIZE = 3
    DENSE_128_UNITS = 128
    DENSE_64_UNITS = 64
    DROPOUT_RATE = 0.2
    
    # Configuración de series temporales
    TIME_WINDOW = 12  # Ventana de 12 mediciones
    INPUT_FEATURES = 3  # CO2, PM2.5, Temperatura
    OUTPUT_FEATURES = 3  # CO2, PM2.5, Temperatura
    
    # Confianza base
    CONFIDENCE_BASE = 0.75
    CONFIDENCE_SIMPLE = 0.5
    CONFIDENCE_FALLBACK = 0.3


class MapConfig:
    """Configuración de mapas y visualización"""
    
    # Configuración de interpolación
    GRID_POINTS = 10
    MIN_POINTS_FOR_INTERPOLATION = 3
    IDW_POWER = 2
    INTERPOLATED_WEIGHT = 0.6
    ORIGINAL_WEIGHT = 1.0
    
    # Configuración de mapa
    DEFAULT_ZOOM = 13
    MAX_MEASUREMENTS_FOR_MAP = 200


class NotificationConfig:
    """Configuración de notificaciones"""
    
    # Filtros de tiempo
    MAX_PREDICTION_HOURS = 48
    MIN_PREDICTION_HOURS_FOR_ALERT = 12
    
    # Límites de consulta
    MAX_MEASUREMENTS = 100
    MAX_PREDICTIONS = 50


class AuthConfig:
    """Configuración de autenticación"""
    
    # Configuración de tokens
    ACCESS_TOKEN_EXPIRE_MINUTES = 30
    REFRESH_TOKEN_EXPIRE_DAYS = 7
    
    # Configuración biométrica
    DEFAULT_DEVICE_NAME = "Dispositivo desconocido"
