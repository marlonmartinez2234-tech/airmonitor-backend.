from fastapi import APIRouter, HTTPException, status, Depends
from app.models import PrediccionInput
from app.application.services.prediccion_service import PrediccionService
from app.infrastructure.persistence.firestore_mediciones_repository import FirestoreMedicionRepository
from app.infrastructure.persistence.firestore_prediccion_repository import FirestorePrediccionRepository
from typing import List, Optional
from pydantic import BaseModel

router = APIRouter(prefix="/api/predicciones", tags=["predicciones"])

# Modelos para predicciones por zona
class PrediccionZonaInput(BaseModel):
    nombre_zona: str
    horas_futura: Optional[int] = 1

# Dependency injection
def get_prediccion_service() -> PrediccionService:
    """Crea instancia del servicio de predicciones con sus dependencias"""
    medicion_repo = FirestoreMedicionRepository()
    prediccion_repo = FirestorePrediccionRepository()
    return PrediccionService(medicion_repo, prediccion_repo)

@router.post("/entrenar", response_model=dict)
async def entrenar_modelo(
    service: PrediccionService = Depends(get_prediccion_service)
):
    """Lanza el proceso de entrenamiento con datos de Firebase"""
    try:
        return service.entrenar_modelo_con_datos()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.post("/zona", response_model=dict)
async def predecir_por_zona(
    entrada: PrediccionZonaInput,
    service: PrediccionService = Depends(get_prediccion_service)
):
    """Realiza una predicción de contaminación para una zona específica"""
    try:
        print(f"DEBUG: Recibiendo solicitud de predicción por zona: {entrada}")
        prediccion = service.predecir_por_zona(
            zona=entrada.nombre_zona,
            horas_futura=entrada.horas_futura
        )
        return prediccion
    except Exception as e:
        print(f"ERROR: Error en predicción por zona: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error en el servidor: {str(e)}"
        )

@router.post("/{id_sensor}", response_model=dict)
async def predecir(
    id_sensor: str,
    entrada: PrediccionInput,
    service: PrediccionService = Depends(get_prediccion_service)
):
    """Realiza una predicción de contaminación para un sensor"""
    try:
        prediccion = service.predecir(
            id_sensor=id_sensor,
            horas_futura=entrada.horas_futura
        )
        return prediccion
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error en el servidor: {str(e)}"
        )

@router.get("/{id_sensor}", response_model=List[dict])
async def obtener_predicciones(
    id_sensor: str,
    service: PrediccionService = Depends(get_prediccion_service)
):
    """Obtiene predicciones históricas de un sensor"""
    try:
        predicciones = service.obtener_predicciones_sensor(id_sensor)
        return predicciones
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.get("/estadisticas/globales")
async def obtener_estadisticas_globales(
    service: PrediccionService = Depends(get_prediccion_service)
):
    """Obtiene resumen de entrenamientos y predicciones"""
    try:
        return service.obtener_estadisticas_globales()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))