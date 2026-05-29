from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Firebase
    FIREBASE_PROJECT_ID: str
    FIREBASE_PRIVATE_KEY_ID: str
    FIREBASE_PRIVATE_KEY: str
    FIREBASE_CLIENT_EMAIL: str
    FIREBASE_CLIENT_ID: str
    FIREBASE_AUTH_URI: str
    FIREBASE_TOKEN_URI: str
    FIREBASE_AUTH_PROVIDER_CERT_URL: str
    FIREBASE_CLIENT_CERT_URL: str
    
    # API
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # Server
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # Límites de calidad del aire - CO2 (ppm) - Ajustado según especificaciones
    CO2_EXCELENTE: float = 400
    CO2_BUENA: float = 500
    CO2_ACEPTABLE: float = 600
    CO2_MEDIA: float = 700
    CO2_ALTA: float = 800
    CO2_CRITICA: float = 1000
    
    # Límites de calidad del aire - PM10 (mg/m³) - Umbrales según escala AQI de la EPA (convertidos de µg/m³)
    PM10_EXCELENTE: float = 0.054
    PM10_BUENA: float = 0.154
    PM10_ACEPTABLE: float = 0.254
    PM10_MEDIA: float = 0.354
    PM10_ALTA: float = 0.424
    PM10_CRITICA: float = 0.500
    
    # Límites de calidad del aire - Temperatura (°C) - Ajustado según especificaciones
    TEMP_EXCELENTE: float = 22
    TEMP_BUENA: float = 25
    TEMP_ACEPTABLE: float = 28
    TEMP_MEDIA: float = 32
    TEMP_ALTA: float = 35
    TEMP_CRITICA: float = 40
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()