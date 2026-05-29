"""
Punto de entrada principal de la aplicación FastAPI.
Configura la aplicación, middleware CORS y routers.
"""
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routers import auth, sensores, predicciones, mapa_calor, historial, notificaciones
from datetime import datetime

# Configurar logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Crear aplicación FastAPI
app = FastAPI(
    title="Air Quality Monitoring API",
    description="""
    Backend para sistema de monitoreo de calidad del aire.
    
    ## Características
    - Monitoreo de sensores en tiempo real
    - Predicciones de calidad del aire usando CNN
    - Mapas de calor de contaminación
    - Sistema de alertas y notificaciones
    - Autenticación JWT
    """,
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar orígenes
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(auth.router)
app.include_router(sensores.router)
app.include_router(predicciones.router)
app.include_router(mapa_calor.router)
app.include_router(historial.router)
app.include_router(notificaciones.router)

# Rutas de prueba
@app.get("/", tags=["Sistema"])
async def root():
    """Endpoint raíz para verificar que la API está funcionando"""
    return {
        "message": "Air Quality Monitoring API",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "status": "online"
    }

@app.get("/health", tags=["Sistema"])
async def health_check():
    """Endpoint de health check para monitoreo"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )