from fastapi import APIRouter, HTTPException, status, Query, Depends
from datetime import datetime, timezone
from typing import Optional
from app.application.services.notificacion_service import NotificacionService
from app.infrastructure.persistence.firestore_mediciones_repository import FirestoreMedicionRepository
from app.infrastructure.persistence.firestore_prediccion_repository import FirestorePrediccionRepository

router = APIRouter(prefix="/api/notificaciones", tags=["notificaciones"])

# Dependency injection
def get_notificacion_service() -> NotificacionService:
    """Crea instancia del servicio de notificaciones con sus dependencias"""
    medicion_repo = FirestoreMedicionRepository()
    prediccion_repo = FirestorePrediccionRepository()
    return NotificacionService(medicion_repo, prediccion_repo)

@router.get("/alertas-calidad")
async def obtener_alertas(
    desde: Optional[str] = Query(None, description="Timestamp ISO para filtrar alertas nuevas (ej: 2026-04-29T15:00:00)"),
    service: NotificacionService = Depends(get_notificacion_service)
):
    """
    Retorna notificaciones de calidad del aire incluyendo:
    - Todas las mediciones (excelentes, buenas, aceptables, media, alta y crítica)
    - Predicciones del día siguiente
    
    Clasificación de calidad del aire (6 estados):
    - Excelente: CO2 < 400 ppm Y PM2.5 < 0.012 µg/m³
    - Buena: CO2 < 500 ppm Y PM2.5 < 0.025 µg/m³
    - Aceptable: CO2 < 600 ppm Y PM2.5 < 0.035 µg/m³
    - Media: CO2 < 700 ppm Y PM2.5 < 0.050 µg/m³
    - Alta: CO2 < 800 ppm Y PM2.5 < 0.075 µg/m³
    - Crítica: CO2 >= 800 ppm O PM2.5 >= 0.075 µg/m³
    
    Parámetros:
    - desde: Timestamp ISO opcional. Si se proporciona, retorna solo notificaciones nuevas después de esa fecha.
    """
    try:
        desde_dt = _parse_timestamp(desde)
        return service.obtener_alertas_calidad(desde=desde_dt)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Formato de timestamp inválido: {str(e)}. Usa formato ISO: YYYY-MM-DDTHH:MM:SS o YYYY-MM-DDTHH:MM:SS+00:00"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error obteniendo alertas: {str(e)}"
        )

def _parse_timestamp(timestamp_str: Optional[str]) -> Optional[datetime]:
    """Parsea timestamp ISO con manejo de diferentes formatos"""
    if not timestamp_str:
        return None
    
    try:
        return datetime.fromisoformat(timestamp_str)
    except ValueError:
        # Manejar formato con espacio en lugar de +
        timestamp_fixed = timestamp_str.replace(' 00:00', '+00:00').replace('+00:00', 'Z').replace('+0000', 'Z')
        return datetime.fromisoformat(timestamp_fixed)
