from fastapi import APIRouter, HTTPException, status, Query, Depends
from typing import List
from app.application.services.mapa_calor_service import MapaCalorService
from app.infrastructure.persistence.firestore_mediciones_repository import FirestoreMedicionRepository

router = APIRouter(prefix="/api/mapa-calor", tags=["mapa-calor"])

# Dependency injection
def get_mapa_calor_service() -> MapaCalorService:
    """Crea instancia del servicio de mapa de calor con sus dependencias"""
    medicion_repo = FirestoreMedicionRepository()
    return MapaCalorService(medicion_repo)

@router.get("/", response_model=dict)
async def obtener_mapa_calor(
    tipo: str = Query("co2", pattern="^(co2|pm10|temperatura)$"),
    service: MapaCalorService = Depends(get_mapa_calor_service)
):
    """
    Obtiene los puntos para el mapa de calor.
    
    Parámetros:
    - tipo: 'co2', 'pm10' o 'temperatura'
    """
    try:
        return service.obtener_puntos_mapa_calor(tipo=tipo)
    except Exception as e:
        import traceback
        error_detail = f"Error: {str(e)}\nTraceback: {traceback.format_exc()}"
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_detail
        )

@router.get("/zonas-criticas", response_model=List[dict])
async def obtener_zonas_criticas(
    umbral_co2: float = Query(800, ge=0),
    umbral_pm10: float = Query(50, ge=0),
    service: MapaCalorService = Depends(get_mapa_calor_service)
):
    """Obtiene zonas críticas de contaminación"""
    try:
        return service.obtener_zonas_criticas(
            umbral_co2=umbral_co2,
            umbral_pm10=umbral_pm10
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )