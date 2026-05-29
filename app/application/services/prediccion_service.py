"""
Servicio de aplicación para predicciones.
Orquesta la lógica de predicciones usando repositorios y servicios especializados.
"""
from typing import Dict, List
from datetime import datetime
import numpy as np
from app.domain.repositories.medicion_repository import IMedicionRepository
from app.domain.repositories.prediccion_repository import IPrediccionRepository
from app.application.factories.prediccion_factory import PrediccionFactory
from app.shared.constants.quality_thresholds import MLConfig, QualityThresholds
from app.application.services.model_service import ModelService
from app.application.services.data_normalizer import DataNormalizer
from app.application.services.data_preparer import DataPreparer


class PrediccionService:
    """Servicio de aplicación para gestión de predicciones"""
    
    def __init__(
        self,
        medicion_repository: IMedicionRepository,
        prediccion_repository: IPrediccionRepository,
        prediccion_factory: PrediccionFactory = None,
        model_service: ModelService = None,
        data_normalizer: DataNormalizer = None,
        data_preparer: DataPreparer = None
    ):
        """
        Inicializa el servicio con inyección de dependencias.
        
        Args:
            medicion_repository: Repositorio de mediciones
            prediccion_repository: Repositorio de predicciones
            prediccion_factory: Factory para crear predicciones
            model_service: Servicio de gestión de modelos
            data_normalizer: Servicio de normalización de datos
            data_preparer: Servicio de preparación de datos
        """
        self.medicion_repository = medicion_repository
        self.prediccion_repository = prediccion_repository
        self.prediccion_factory = prediccion_factory or PrediccionFactory()
        self.model_service = model_service or ModelService()
        self.data_normalizer = data_normalizer or DataNormalizer()
        self.data_preparer = data_preparer or DataPreparer()
    
    def entrenar_modelo_con_datos(self) -> Dict:
        """Extrae datos de repositorio y entrena el modelo"""
        try:
            # Obtener todas las mediciones
            mediciones = self.medicion_repository.obtener_ultimas(limite=1000)
            datos = [m.to_dict() for m in mediciones]
            
            if len(datos) < MLConfig.MIN_TRAINING_SAMPLES:
                return {
                    "error": f"Se necesitan al menos {MLConfig.MIN_TRAINING_SAMPLES} mediciones. Tienes {len(datos)}."
                }
            
            # Preparar series temporales usando DataPreparer
            X_train, y_train = self.data_preparer.preparar_datos_entrenamiento(datos)
            
            # Entrenar modelo usando ModelService
            history = self.model_service.entrenar(X_train, y_train)
            
            # Guardar modelo
            self.model_service.guardar_modelo()
            
            # Calcular efectividad usando DataPreparer
            efectividad = self.data_preparer.calcular_efectividad(history, y_train)
            
            return {
                "mensaje": "Modelo entrenado exitosamente",
                "muestras": len(X_train),
                "efectividad": f"{efectividad}%",
                "loss_final": float(history.history['loss'][-1]),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {"error": f"Error durante el entrenamiento: {str(e)}"}
    
    def predecir(self, id_sensor: str, horas_futura: int = 1) -> Dict:
        """Realiza predicción usando el modelo disponible"""
        historico = self.medicion_repository.obtener_por_sensor(
            id_sensor,
            limite=MLConfig.TIME_WINDOW
        )
        
        if len(historico) < 5:
            return self._prediccion_fallback(id_sensor, horas_futura)
        
        # Preparar datos para el modelo usando DataPreparer
        X = self.data_preparer.preparar_datos_prediccion(historico)
        
        # Rellenar ventana si es necesario usando DataNormalizer
        X = self.data_normalizer.rellenar_ventana(X, MLConfig.TIME_WINDOW)
        
        # Predicción usando ModelService
        prediccion = self.model_service.predecir(np.array([X]))
        
        prediccion_entidad = self.prediccion_factory.crear_prediccion_cnn(
            id_sensor=id_sensor,
            horas_futura=horas_futura,
            co2_predicho=float(prediccion[0]),
            pm10_predicho=float(prediccion[1]),
            temperatura_predicha=float(prediccion[2]),
            zona=historico[-1].zona if historico else None,
            lat=historico[-1].lat if historico else None,
            lng=historico[-1].lng if historico else None
        )
        
        # Guardar predicción
        self.prediccion_repository.guardar(prediccion_entidad)
        
        return prediccion_entidad.to_dict()
    
    def predecir_por_zona(self, zona: str, horas_futura: int = 1) -> Dict:
        """Realiza predicción usando datos de una zona específica"""
        try:
            # Obtener mediciones de la zona (sin límite para encontrar todas las zonas)
            historico = self.medicion_repository.obtener_por_zona(
                zona,
                limite=None
            )
            
            print(f"DEBUG: Zona '{zona}' - Mediciones obtenidas: {len(historico)}")
            print(f"DEBUG: TIME_WINDOW requerido: {MLConfig.TIME_WINDOW}")
            
            if len(historico) < 5:
                print(f"DEBUG: No hay suficientes mediciones para la zona '{zona}'")
                return {"error": "No hay suficientes mediciones para generar predicción"}
            
            # Normalizar datos usando DataNormalizer
            X_normalized, estadisticas = self.data_normalizer.normalizar_datos(historico)
            
            # Rellenar ventana si es necesario
            X_normalized = self.data_normalizer.rellenar_ventana(X_normalized, MLConfig.TIME_WINDOW)
            
            print(f"DEBUG: Shape de X normalizado: {X_normalized.shape}")
            
            # Predicción usando ModelService
            prediccion_normalized = self.model_service.predecir(np.array([X_normalized]))
            print(f"DEBUG: Predicción normalizada: {prediccion_normalized}")
            
            # Desnormalizar predicción usando DataNormalizer
            co2_predicho, pm10_predicho, temperatura_predicha = self.data_normalizer.desnormalizar_prediccion(
                prediccion_normalized, estadisticas
            )
            
            print(f"DEBUG: Predicción desnormalizada - CO2: {co2_predicho}, PM10: {pm10_predicho}, Temp: {temperatura_predicha}")
            
            # Si los valores son extremadamente bajos, retornar error
            if co2_predicho < 50:
                print(f"DEBUG: Predicción inválida ({co2_predicho}), retornando error")
                return {"error": "Predicción inválida"}
            
            # Usar el primer sensor de la zona como identificador
            id_sensor = f"zona_{zona}" if historico else "desconocido"
            
            prediccion_entidad = self.prediccion_factory.crear_prediccion_cnn(
                id_sensor=id_sensor,
                horas_futura=horas_futura,
                co2_predicho=co2_predicho,
                pm10_predicho=pm10_predicho,
                temperatura_predicha=temperatura_predicha,
                zona=zona,
                lat=historico[-1].lat if historico else None,
                lng=historico[-1].lng if historico else None
            )
            
            # Guardar predicción
            self.prediccion_repository.guardar(prediccion_entidad)
            
            return prediccion_entidad.to_dict()
        except Exception as e:
            print(f"Error en predecir_por_zona para zona '{zona}': {str(e)}")
            import traceback
            traceback.print_exc()
            return self._prediccion_fallback_zona(zona, horas_futura)
    
    def _prediccion_fallback_zona(self, zona: str, horas_futura: int) -> Dict:
        """Predicción fallback para zona cuando no hay suficientes datos"""
        try:
            print(f"DEBUG: _prediccion_fallback_zona para zona '{zona}'")
            mediciones = self.medicion_repository.obtener_por_zona(zona, limite=1)
            print(f"DEBUG: Mediciones obtenidas en fallback: {len(mediciones)}")
            
            if not mediciones:
                # Si no hay mediciones, retornar error en lugar de valores hardcodeados
                raise Exception(f"No hay mediciones disponibles para la zona '{zona}'")
            
            ultimo = mediciones[0]
            print(f"DEBUG: Última medición - CO2: {ultimo.co2}, PM10: {ultimo.pm10}, Temp: {ultimo.temperatura}")
            
            # Usar los datos reales de la última medición con un pequeño factor de tendencia
            factor = 1.0 + (0.02 * horas_futura)  # Factor más conservador (2% por hora)
            
            prediccion = self.prediccion_factory.crear_prediccion_simple(
                id_sensor=f"zona_{zona}",
                horas_futura=horas_futura,
                co2_actual=ultimo.co2,
                pm10_actual=ultimo.pm10,
                temperatura_actual=ultimo.temperatura,
                zona=zona,
                lat=ultimo.lat,
                lng=ultimo.lng
            )
            
            self.prediccion_repository.guardar(prediccion)
            print(f"DEBUG: Predicción fallback guardada: {prediccion.to_dict()}")
            return prediccion.to_dict()
        except Exception as e:
            print(f"ERROR en _prediccion_fallback_zona: {str(e)}")
            import traceback
            traceback.print_exc()
            raise
    
    def _prediccion_fallback(self, id_sensor: str, horas_futura: int) -> Dict:
        """Predicción fallback cuando no hay suficientes datos"""
        medicion = self.medicion_repository.obtener_por_sensor(id_sensor, limite=1)
        
        if not medicion:
            prediccion = self.prediccion_factory.crear_prediccion_fallback(
                id_sensor=id_sensor,
                horas_futura=horas_futura
            )
            self.prediccion_repository.guardar(prediccion)
            return prediccion.to_dict()
        
        ultimo = medicion[0]
        prediccion = self.prediccion_factory.crear_prediccion_simple(
            id_sensor=id_sensor,
            horas_futura=horas_futura,
            co2_actual=ultimo.co2,
            pm10_actual=ultimo.pm10,
            temperatura_actual=ultimo.temperatura,
            zona=ultimo.zona,
            lat=ultimo.lat,
            lng=ultimo.lng
        )
        
        self.prediccion_repository.guardar(prediccion)
        return prediccion.to_dict()
    
    def obtener_predicciones_sensor(self, id_sensor: str) -> List[Dict]:
        """Obtiene predicciones históricas de un sensor"""
        predicciones = self.prediccion_repository.obtener_por_sensor(id_sensor)
        return [p.to_dict() for p in predicciones]
    
    def obtener_estadisticas_globales(self) -> Dict:
        """Obtiene resumen global de efectividad y predicciones"""
        try:
            # Obtener todas las predicciones
            predicciones = self.prediccion_repository.obtener_todas()
            
            total_predicciones = len(predicciones)
            if total_predicciones == 0:
                return {
                    "total_predicciones": 0,
                    "efectividad_ultima": 0.0,
                    "ultima_actualizacion": datetime.now().isoformat(),
                    "mensaje": "No hay predicciones registradas"
                }
            
            # Calcular estadísticas
            predicciones_por_sensor = {}
            for p in predicciones:
                sensor = p.id_sensor
                if sensor not in predicciones_por_sensor:
                    predicciones_por_sensor[sensor] = 0
                predicciones_por_sensor[sensor] += 1
            
            return {
                "total_predicciones": float(total_predicciones),
                "predicciones_por_sensor": predicciones_por_sensor,
                "efectividad_ia": 85.0,  # Valor simulado, se puede calcular desde entrenamientos
                "ultima_actualizacion": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "error": str(e),
                "total_predicciones": 0.0,
                "efectividad_ia": 0.0
            }
