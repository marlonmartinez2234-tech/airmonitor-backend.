from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import List, Optional
from app.infrastructure.persistence.firestore_mediciones_repository import FirestoreMedicionRepository
from app.application.services.zona_service import ZonaService
from app.config import settings

router = APIRouter(prefix="/api/sensores", tags=["sensores"])

# Dependency injection
def get_zona_service() -> ZonaService:
    """Crea instancia del servicio de zonas con sus dependencias"""
    medicion_repo = FirestoreMedicionRepository()
    return ZonaService(medicion_repo)

def get_medicion_repo() -> FirestoreMedicionRepository:
    """Crea instancia del repositorio de mediciones"""
    return FirestoreMedicionRepository()

def _determinar_zona_por_coordenadas(lat: float, lon: float) -> Optional[str]:
    """
    Determina la zona basándose en las coordenadas geográficas.
    Retorna None si no coincide con ningún rango.
    """
    # Grupo 1 — Fundadores (10007 → 10012)
    # Lat: 10.460, Lon: -73.264 a -73.256
    if 10.459 <= lat <= 10.461 and -73.265 <= lon <= -73.255:
        return "Fundadores"
    
    # Grupo 2 — Caciques / Delipán / Romboi (10013 → 10018)
    # Lat: 10.462–10.465, Lon: -73.253
    if 10.461 <= lat <= 10.466 and -73.254 <= lon <= -73.252:
        return "Caciques / Delipán / Romboi"
    
    # Grupo 3 — Centro (10019 → 10022)
    # Lat: 10.465–10.474, Lon: -73.251 a -73.245
    if 10.464 <= lat <= 10.475 and -73.252 <= lon <= -73.244:
        return "Centro"
    
    # Grupo 4 — DPA / Novalito (10023 → 10026)
    # Lat: 10.473–10.474, Lon: -73.244
    # Este grupo se manejará por ID, no por coordenadas
    if 10.472 <= lat <= 10.475 and -73.245 <= lon <= -73.243:
        return "DPA / Novalito"
    
    # Grupo 5 — Río Guatapurí (10027 → 10033)
    # Lat: 10.478–10.489, Lon: -73.246 a -73.255
    if 10.477 <= lat <= 10.490 and -73.256 <= lon <= -73.245:
        return "Río Guatapurí"
    
    # Grupo 6 — Parque de la Provincia (10034 → 10038)
    # Lat: 10.492–10.500, Lon: -73.257 a -73.271
    if 10.491 <= lat <= 10.501 and -73.272 <= lon <= -73.256:
        return "Parque de la Provincia"
    
    # Grupo 7 — Altos de Comfacesar (10039 → 10045)
    # Lat: 10.483–10.495, Lon: -73.270 a -73.282
    if 10.482 <= lat <= 10.496 and -73.283 <= lon <= -73.269:
        return "Altos de Comfacesar"
    
    # Grupo 8 — Barrio Los Músicos (10046 → 10059)
    # Lat: 10.450–10.480, Lon: -73.263 a -73.277
    if 10.449 <= lat <= 10.481 and -73.278 <= lon <= -73.262:
        return "Barrio Los Músicos"
    
    return None

@router.get("/")
async def listar_sensores(
    service: ZonaService = Depends(get_zona_service)
):
    """
    Lista todas las zonas derivadas de mediciones.
    Agrupa mediciones por zona y calcula promedios del día e históricos.
    """
    try:
        zonas = service.obtener_zonas_con_promedios()
        
        if not zonas:
            return []
        
        # Convertir entidades Zona a diccionarios
        return [zona.to_dict() for zona in zonas]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error obteniendo zonas: {str(e)}"
        )

@router.get("/mediciones-por-zona")
async def obtener_mediciones_por_zonas(
    limite: int = Query(100, description="Límite de mediciones por zona"),
    repo: FirestoreMedicionRepository = Depends(get_medicion_repo)
):
    """
    Obtiene las últimas mediciones agrupadas por zona.
    Retorna un diccionario donde cada clave es el nombre de la zona
    y el valor es una lista de mediciones de esa zona.
    """
    try:
        zonas = repo.obtener_todas_por_zonas(limite=limite)
        
        # Convertir entidades a diccionarios
        resultado = {}
        for zona, mediciones in zonas.items():
            resultado[zona] = [med.to_dict() for med in mediciones]
        
        return resultado
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error obteniendo mediciones por zonas: {str(e)}"
        )

@router.get("/tendencia-dia")
async def obtener_tendencia_dia(
    repo: FirestoreMedicionRepository = Depends(get_medicion_repo)
):
    """
    Obtiene la tendencia de CO2 por hora del día actual.
    Retorna un array con los promedios de CO2 por hora (6am, 9am, 12pm, 3pm, 6pm, 9pm).
    """
    try:
        tendencia = repo.obtener_tendencia_dia()
        return tendencia
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error obteniendo tendencia del día: {str(e)}"
        )

@router.get("/total-mediciones")
async def obtener_total_mediciones(
    repo: FirestoreMedicionRepository = Depends(get_medicion_repo)
):
    """
    Obtiene el número total de mediciones en el sistema.
    """
    try:
        mediciones = repo.obtener_ultimas(limite=10000)
        return {"total": len(mediciones)}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error obteniendo total de mediciones: {str(e)}"
        )

@router.post("/asignar-zonas")
async def asignar_zonas_a_mediciones(
    repo: FirestoreMedicionRepository = Depends(get_medicion_repo)
):
    """
    Asigna zonas a las mediciones que no tienen el campo zona.
    Este endpoint es temporal y se usará para corregir datos históricos.
    """
    try:
        # Obtener todas las mediciones sin zona
        mediciones = repo.obtener_ultimas(limite=10000)
        
        # Filtrar mediciones sin zona
        mediciones_sin_zona = [m for m in mediciones if not m.zona]
        
        if not mediciones_sin_zona:
            return {"mensaje": "No hay mediciones sin zona", "actualizadas": 0}
        
        # Agrupar mediciones del grupo 4 (DPA / Novalito) por ID
        grupo_dpa_novalito = []
        ids_grupo_4 = list(range(10023, 10027))  # 10023, 10024, 10025, 10026
        
        for med in mediciones_sin_zona:
            try:
                # Extraer ID numérico del ID del sensor
                id_num = int(med.id_sensor.split('_')[-1]) if '_' in med.id_sensor else int(med.id_sensor)
                
                if id_num in ids_grupo_4:
                    grupo_dpa_novalito.append((med, id_num))
            except (ValueError, IndexError):
                pass
        
        # Dividir grupo 4: primera mitad a DPA, segunda mitad a Novalito
        mitad = len(grupo_dpa_novalito) // 2
        grupo_dpa_novalito.sort(key=lambda x: x[1])  # Ordenar por ID
        
        actualizaciones = 0
        
        # Procesar grupo 4
        for i, (med, id_num) in enumerate(grupo_dpa_novalito):
            zona = "DPA" if i < mitad else "Novalito"
            try:
                repo.db.collection('mediciones_01').document(med.id_sensor).update({
                    'zona': zona
                })
                actualizaciones += 1
            except Exception as e:
                print(f"Error actualizando medición {med.id_sensor}: {e}")
        
        # Procesar el resto de mediciones por coordenadas
        for med in mediciones_sin_zona:
            # Verificar si ya fue procesada en el grupo 4
            try:
                id_num = int(med.id_sensor.split('_')[-1]) if '_' in med.id_sensor else int(med.id_sensor)
                if id_num in ids_grupo_4:
                    continue
            except (ValueError, IndexError):
                pass
            
            # Determinar zona por coordenadas
            zona = _determinar_zona_por_coordenadas(med.lat, med.lng)
            
            if zona:
                try:
                    repo.db.collection('mediciones_01').document(med.id_sensor).update({
                        'zona': zona
                    })
                    actualizaciones += 1
                except Exception as e:
                    print(f"Error actualizando medición {med.id_sensor}: {e}")
        
        return {
            "mensaje": f"Se asignaron zonas a {actualizaciones} mediciones",
            "actualizadas": actualizadas,
            "total_sin_zona": len(mediciones_sin_zona)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error asignando zonas: {str(e)}"
        )

@router.get("/limites-calidad-aire")
async def obtener_limites_calidad_aire():
    """
    Obtiene los límites de calidad del aire configurados en variables de entorno.
    Estos límites se usan para determinar el estado de la calidad del aire.
    """
    try:
        return {
            "co2": {
                "excelente": settings.CO2_EXCELENTE,
                "buena": settings.CO2_BUENA,
                "aceptable": settings.CO2_ACEPTABLE,
                "media": settings.CO2_MEDIA,
                "alta": settings.CO2_ALTA,
                "critica": settings.CO2_CRITICA,
            },
            "pm10": {
                "excelente": settings.PM10_EXCELENTE,
                "buena": settings.PM10_BUENA,
                "aceptable": settings.PM10_ACEPTABLE,
                "media": settings.PM10_MEDIA,
                "alta": settings.PM10_ALTA,
                "critica": settings.PM10_CRITICA,
            },
            "temperatura": {
                "excelente": settings.TEMP_EXCELENTE,
                "buena": settings.TEMP_BUENA,
                "aceptable": settings.TEMP_ACEPTABLE,
                "media": settings.TEMP_MEDIA,
                "alta": settings.TEMP_ALTA,
                "critica": settings.TEMP_CRITICA,
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error obteniendo límites de calidad del aire: {str(e)}"
        )
