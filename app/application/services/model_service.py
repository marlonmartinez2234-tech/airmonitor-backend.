"""
Servicio para gestión de modelos de ML.
Responsable de cargar, crear y guardar modelos CNN.
"""
from typing import Optional
import tensorflow as tf
from tensorflow import keras
from app.shared.constants.quality_thresholds import MLConfig


class ModelService:
    """Servicio para gestión de modelos de Machine Learning"""
    
    def __init__(self, model_path: str = 'modelo_cnn.h5'):
        """
        Inicializa el servicio con la ruta del modelo.
        
        Args:
            model_path: Ruta del archivo del modelo
        """
        self.model_path = model_path
        self._modelo: Optional[keras.Model] = None
    
    def cargar_o_crear_modelo(self) -> keras.Model:
        """
        Carga el modelo desde disco o crea uno nuevo si no existe.
        
        Returns:
            Modelo CNN cargado o creado
        """
        if self._modelo is not None:
            return self._modelo
        
        try:
            self._modelo = keras.models.load_model(self.model_path)
            return self._modelo
        except Exception:
            self._modelo = self._crear_modelo_cnn()
            return self._modelo
    
    def _crear_modelo_cnn(self) -> keras.Model:
        """
        Crea un modelo CNN para predicciones de calidad del aire.
        
        Returns:
            Modelo CNN configurado
        """
        model = keras.Sequential([
            keras.layers.Conv1D(
                filters=MLConfig.CONV1_FILTERS,
                kernel_size=MLConfig.CONV1_KERNEL_SIZE,
                activation='relu',
                input_shape=(MLConfig.TIME_WINDOW, MLConfig.INPUT_FEATURES)
            ),
            keras.layers.Conv1D(
                filters=MLConfig.CONV2_FILTERS,
                kernel_size=MLConfig.CONV2_KERNEL_SIZE,
                activation='relu'
            ),
            keras.layers.Flatten(),
            keras.layers.Dense(MLConfig.DENSE_128_UNITS, activation='relu'),
            keras.layers.Dropout(MLConfig.DROPOUT_RATE),
            keras.layers.Dense(MLConfig.DENSE_64_UNITS, activation='relu'),
            keras.layers.Dropout(MLConfig.DROPOUT_RATE),
            keras.layers.Dense(MLConfig.OUTPUT_FEATURES, activation='linear')
        ])
        
        model.compile(
            optimizer='adam',
            loss='mse',
            metrics=['mae']
        )
        
        return model
    
    def guardar_modelo(self) -> None:
        """Guarda el modelo actual en disco"""
        if self._modelo is not None:
            self._modelo.save(self.model_path)
    
    def predecir(self, X) -> list:
        """
        Realiza una predicción usando el modelo.
        
        Args:
            X: Datos de entrada para el modelo
            
        Returns:
            Lista con los valores predichos
        """
        if self._modelo is None:
            self._modelo = self.cargar_o_crear_modelo()
        
        return self._modelo.predict(X, verbose=0)[0]
    
    def entrenar(self, X_train, y_train) -> keras.callbacks.History:
        """
        Entrena el modelo con los datos proporcionados.
        
        Args:
            X_train: Datos de entrenamiento
            y_train: Etiquetas de entrenamiento
            
        Returns:
            Historial del entrenamiento
        """
        if self._modelo is None:
            self._modelo = self._crear_modelo_cnn()
        
        history = self._modelo.fit(
            X_train, y_train,
            epochs=MLConfig.EPOCHS,
            batch_size=MLConfig.BATCH_SIZE,
            verbose=0
        )
        
        return history
