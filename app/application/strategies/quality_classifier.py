"""
Patrón Strategy para clasificación de calidad del aire.
Permite cambiar la estrategia de clasificación según diferentes estándares.
"""
from abc import ABC, abstractmethod
from app.domain.entities.medicion import EstadoAire
from app.shared.constants.quality_thresholds import QualityThresholds


class IQualityClassifier(ABC):
    """Interfaz para estrategias de clasificación de calidad del aire"""
    
    @abstractmethod
    def clasificar(self, co2: float, pm10: float) -> EstadoAire:
        """Clasifica la calidad del aire basado en CO2 y PM10"""
        pass


class StandardQualityClassifier(IQualityClassifier):
    """Clasificador estándar basado en umbrales configurados"""
    
    def clasificar(self, co2: float, pm10: float) -> EstadoAire:
        """
        Clasifica usando umbrales estándar.
        Usa los 6 estados: excelente, buena, aceptable, media, alta, crítica.
        """
        from app.config import settings
        
        if (co2 >= settings.CO2_CRITICA or pm10 >= settings.PM10_CRITICA):
            return EstadoAire.CRITICA
        elif (co2 >= settings.CO2_ALTA or pm10 >= settings.PM10_ALTA):
            return EstadoAire.ALTA
        elif (co2 >= settings.CO2_MEDIA or pm10 >= settings.PM10_MEDIA):
            return EstadoAire.MEDIA
        elif (co2 >= settings.CO2_ACEPTABLE or pm10 >= settings.PM10_ACEPTABLE):
            return EstadoAire.ACEPTABLE
        elif (co2 >= settings.CO2_BUENA or pm10 >= settings.PM10_BUENA):
            return EstadoAire.BUENA
        return EstadoAire.EXCELENTE


class WHOQualityClassifier(IQualityClassifier):
    """Clasificador basado en estándares de la OMS (más estricto)"""
    
    # Umbrales OMS (más estrictos)
    WHO_CO2_EXCELENTE = 350
    WHO_CO2_BUENA = 400
    WHO_CO2_ACEPTABLE = 500
    WHO_CO2_MEDIA = 600
    WHO_CO2_ALTA = 700
    WHO_CO2_CRITICA = 800
    
    WHO_PM10_EXCELENTE = 20
    WHO_PM10_BUENA = 40
    WHO_PM10_ACEPTABLE = 60
    WHO_PM10_MEDIA = 80
    WHO_PM10_ALTA = 100
    WHO_PM10_CRITICA = 150
    
    def clasificar(self, co2: float, pm10: float) -> EstadoAire:
        """Clasifica usando umbrales de la OMS"""
        if (co2 >= self.WHO_CO2_CRITICA or pm10 >= self.WHO_PM10_CRITICA):
            return EstadoAire.CRITICA
        elif (co2 >= self.WHO_CO2_ALTA or pm10 >= self.WHO_PM10_ALTA):
            return EstadoAire.ALTA
        elif (co2 >= self.WHO_CO2_MEDIA or pm10 >= self.WHO_PM10_MEDIA):
            return EstadoAire.MEDIA
        elif (co2 >= self.WHO_CO2_ACEPTABLE or pm10 >= self.WHO_PM10_ACEPTABLE):
            return EstadoAire.ACEPTABLE
        elif (co2 >= self.WHO_CO2_BUENA or pm10 >= self.WHO_PM10_BUENA):
            return EstadoAire.BUENA
        return EstadoAire.EXCELENTE


class EPAQualityClassifier(IQualityClassifier):
    """Clasificador basado en estándares de la EPA (EE.UU.)"""
    
    # Umbrales EPA (AQI)
    EPA_CO2_EXCELENTE = 350
    EPA_CO2_BUENA = 450
    EPA_CO2_ACEPTABLE = 550
    EPA_CO2_MEDIA = 650
    EPA_CO2_ALTA = 750
    EPA_CO2_CRITICA = 850
    
    EPA_PM10_EXCELENTE = 20
    EPA_PM10_BUENA = 40
    EPA_PM10_ACEPTABLE = 60
    EPA_PM10_MEDIA = 80
    EPA_PM10_ALTA = 100
    EPA_PM10_CRITICA = 150
    
    def clasificar(self, co2: float, pm10: float) -> EstadoAire:
        """Clasifica usando umbrales de la EPA"""
        if (co2 >= self.EPA_CO2_CRITICA or pm10 >= self.EPA_PM10_CRITICA):
            return EstadoAire.CRITICA
        elif (co2 >= self.EPA_CO2_ALTA or pm10 >= self.EPA_PM10_ALTA):
            return EstadoAire.ALTA
        elif (co2 >= self.EPA_CO2_MEDIA or pm10 >= self.EPA_PM10_MEDIA):
            return EstadoAire.MEDIA
        elif (co2 >= self.EPA_CO2_ACEPTABLE or pm10 >= self.EPA_PM10_ACEPTABLE):
            return EstadoAire.ACEPTABLE
        elif (co2 >= self.EPA_CO2_BUENA or pm10 >= self.EPA_PM10_BUENA):
            return EstadoAire.BUENA
        return EstadoAire.EXCELENTE


class QualityClassifierContext:
    """Contexto que usa una estrategia de clasificación"""
    
    def __init__(self, classifier: IQualityClassifier = None):
        """
        Inicializa el contexto con una estrategia.
        Por defecto usa el clasificador estándar.
        """
        self.classifier = classifier or StandardQualityClassifier()
    
    def set_classifier(self, classifier: IQualityClassifier) -> None:
        """Cambia la estrategia de clasificación en tiempo de ejecución"""
        self.classifier = classifier
    
    def clasificar(self, co2: float, pm10: float) -> EstadoAire:
        """Delega la clasificación a la estrategia actual"""
        return self.classifier.clasificar(co2, pm10)
