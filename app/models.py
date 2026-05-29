from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

class EstadoAire(str, Enum):
    EXCELENTE = "excelente"
    BUENA = "buena"
    ACEPTABLE = "aceptable"
    MEDIA = "media"
    ALTA = "alta"
    CRITICA = "crítica"

# ==================== MODELOS DE ENTRADA ====================

class SensorInput(BaseModel):
    id_sensor: str
    zona: str
    lat: float
    lng: float
    co2: float
    pm10: float
    temperatura: float

class SensorCreate(SensorInput):
    pass

class SensorUpdate(BaseModel):
    zona: Optional[str] = None
    lat: Optional[float] = None
    lng: Optional[float] = None
    co2: Optional[float] = None
    pm25: Optional[float] = None
    temperatura: Optional[float] = None

# ==================== MODELOS DE SENSOR ====================

class Sensor(BaseModel):
    id_sensor: str
    zona: str
    lat: float
    lng: float
    co2: float
    pm10: float
    temperatura: float
    estado: EstadoAire
    timestamp: datetime
    
    class Config:
        from_attributes = True

class SensorResponse(Sensor):
    pass

# ==================== MODELOS DE MEDICIÓN ====================

class Medicion(BaseModel):
    id: Optional[str] = None
    id_sensor: str
    co2: float
    pm10: float
    temperatura: float
    hum: Optional[float] = None
    lat: float
    lng: float
    zona: str
    estado: EstadoAire
    timestamp: datetime
    
    class Config:
        from_attributes = True

class MedicionResponse(Medicion):
    pass

# ==================== MODELOS DE PREDICCIÓN ====================

class PrediccionInput(BaseModel):
    id_sensor: str
    horas_futura: int = Field(1, ge=1, le=48)  # 1 a 48 horas

class Prediccion(BaseModel):
    id_sensor: str
    horas_futura: int
    co2_predicho: float
    pm10_predicho: float
    temperatura_predicha: float
    estado_predicho: EstadoAire
    confianza: float  # 0-1
    timestamp_prediccion: datetime
    
    class Config:
        from_attributes = True

class PrediccionResponse(Prediccion):
    pass

# ==================== MODELOS DE USUARIO ====================

class UsuarioRegistro(BaseModel):
    email: str
    password: str
    nombre: str

class UsuarioLogin(BaseModel):
    email: str
    password: str

class UsuarioResponse(BaseModel):
    uid: str
    email: str
    nombre: str
    created_at: datetime
    ultima_conexion: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    usuario: UsuarioResponse

# ==================== MODELOS DE AUTENTICACIÓN BIOMÉTRICA ====================

class BiometricEnableRequest(BaseModel):
    uid: str  # UID del usuario (obtenido del login previo)
    device_id: str
    device_name: Optional[str] = None  # Ej: "iPhone de Juan"

class BiometricLoginRequest(BaseModel):
    refresh_token: str
    device_id: str

class RefreshTokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
    usuario: UsuarioResponse

# ==================== MODELOS DE MAPA DE CALOR ====================

class DatoMapaCalor(BaseModel):
    lat: float
    lng: float
    valor: float  # CO2, PM2.5, etc
    peso: float = 1.0

class MapaCalorResponse(BaseModel):
    tipo: str  # "co2", "pm25", "temperatura"
    puntos: List[DatoMapaCalor]
    timestamp: datetime
    zoom_recomendado: int = 13
    
    class Config:
        from_attributes = True

# ==================== MODELOS DE HISTORIAL ====================

class HistorialResponse(BaseModel):
    mediciones: List[MedicionResponse]
    total: int
    fecha_inicio: datetime
    fecha_fin: datetime
    
    class Config:
        from_attributes = True

# ==================== MODELOS DE NOTIFICACIONES ====================

class AlertaCalidad(BaseModel):
    tipo: str  # "medicion_actual" o "prediccion_futura"
    id_sensor: str
    zona: str
    lat: float
    lng: float
    co2: float
    pm10: float
    temperatura: float
    estado: EstadoAire
    timestamp: Optional[datetime] = None  # Para mediciones
    horas_futura: Optional[int] = None  # Para predicciones
    
    class Config:
        from_attributes = True

class AlertasResponse(BaseModel):
    alertas: List[AlertaCalidad]
    total_alertas: int
    timestamp: datetime
    ultima_alerta_timestamp: Optional[datetime] = None