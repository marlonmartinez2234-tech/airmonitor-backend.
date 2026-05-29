"""
Servicio de aplicación para notificaciones.
Orquesta la lógica de notificaciones usando repositorios y factories.
"""
from typing import Dict, List, Optional
from datetime import datetime
from app.domain.repositories.medicion_repository import IMedicionRepository
from app.domain.repositories.prediccion_repository import IPrediccionRepository
from app.application.factories.alerta_factory import AlertaFactory
from app.application.strategies.quality_classifier import QualityClassifierContext
from app.shared.constants.quality_thresholds import NotificationConfig


class NotificacionService:
    """Servicio de aplicación para gestión de notificaciones"""
    
    def __init__(
        self,
        medicion_repository: IMedicionRepository,
        prediccion_repository: IPrediccionRepository,
        alerta_factory: AlertaFactory = None,
        classifier: QualityClassifierContext = None
    ):
        """
        Inicializa el servicio con inyección de dependencias.
        """
        self.medicion_repository = medicion_repository
        self.prediccion_repository = prediccion_repository
        self.alerta_factory = alerta_factory or AlertaFactory(classifier)
        self.classifier = classifier or QualityClassifierContext()
    
    def obtener_alertas_calidad(self, desde: Optional[datetime] = None) -> Dict:
        """
        Retorna notificaciones de calidad del aire incluyendo:
        - Todas las mediciones (excelentes, buenas, aceptables, media, alta y crítica)
        - Predicciones del día siguiente
        
        Args:
            desde: Timestamp para filtrar solo notificaciones nuevas
        """
        alertas = []
        timestamps_alertas = []
        
        # Asegurar que desde sea offset-aware si los timestamps lo son
        if desde and desde.tzinfo is None:
            from datetime import timezone
            desde = desde.replace(tzinfo=timezone.utc)
        
        # Obtener y procesar últimas mediciones
        mediciones = self.medicion_repository.obtener_ultimas(
            limite=NotificationConfig.MAX_MEASUREMENTS
        )
        
        for medicion in mediciones:
            timestamp = medicion.timestamp
            
            # Filtrar por timestamp si se proporciona
            if desde and timestamp and timestamp <= desde:
                continue
            
            # Crear alerta para todas las mediciones
            alerta = self.alerta_factory.crear_alerta_desde_medicion(medicion)
            alertas.append(alerta)
            
            if timestamp:
                timestamps_alertas.append(timestamp)
        
        # Obtener y procesar últimas predicciones
        try:
            predicciones = self.prediccion_repository.obtener_ultimas(
                limite=NotificationConfig.MAX_PREDICTIONS
            )
            
            for prediccion in predicciones:
                timestamp_prediccion = prediccion.timestamp_prediccion
                
                # Filtrar por timestamp si se proporciona
                if desde and timestamp_prediccion and timestamp_prediccion <= desde:
                    continue
                
                alerta = self.alerta_factory.crear_alerta_desde_prediccion(prediccion)
                if alerta:
                    alertas.append(alerta)
                    if timestamp_prediccion:
                        timestamps_alertas.append(timestamp_prediccion)
        except Exception:
            # Si falla obtener predicciones, continuar solo con mediciones
            pass
        
        # Calcular timestamp de la alerta más reciente
        ultima_alerta_timestamp = max(timestamps_alertas) if timestamps_alertas else desde
        
        return {
            "alertas": alertas,
            "total_alertas": len(alertas),
            "timestamp": datetime.now(),
            "ultima_alerta_timestamp": ultima_alerta_timestamp
        }
