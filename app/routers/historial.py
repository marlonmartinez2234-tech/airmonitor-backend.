from fastapi import APIRouter

router = APIRouter(prefix="/api/historial", tags=["historial"])

@router.get("/")
async def ver_historial():
    return {"mensaje": "Endpoint de historial activo pero en construcción"}
