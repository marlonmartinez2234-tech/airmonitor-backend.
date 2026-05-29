# Arquitectura Limpia - Air Quality Monitoring Backend

## Resumen de Refactorización

Este backend ha sido refactorizado aplicando **Clean Architecture**, principios **SOLID** y patrones de diseño para mejorar la mantenibilidad, escalabilidad y testabilidad.

## Estructura del Proyecto

```
app/
├── domain/                          # Capa de Dominio (reglas de negocio puras)
│   ├── entities/                    # Entidades de negocio
│   │   ├── medicion.py             # Entidad Medicion con lógica de clasificación
│   │   ├── sensor.py               # Entidad Sensor
│   │   └── prediccion.py           # Entidad Prediccion
│   └── repositories/                # Interfaces de repositorios (abstracciones)
│       ├── medicion_repository.py   # IMedicionRepository
│       ├── sensor_repository.py     # ISensorRepository
│       ├── prediccion_repository.py # IPrediccionRepository
│       └── usuario_repository.py    # IUsuarioRepository
│
├── infrastructure/                   # Capa de Infraestructura (implementaciones concretas)
│   └── persistence/                 # Repositorios concretos
│       ├── firestore_mediciones_repository.py
│       ├── firestore_sensor_repository.py
│       ├── firestore_prediccion_repository.py
│       └── firestore_usuario_repository.py
│
├── application/                      # Capa de Aplicación (casos de uso y orquestación)
│   ├── services/                    # Servicios de aplicación
│   │   ├── notificacion_service.py  # Orquesta notificaciones
│   │   ├── mapa_calor_service.py    # Orquesta mapas de calor
│   │   ├── prediccion_service.py    # Orquesta predicciones ML
│   │   └── auth_service.py          # Orquesta autenticación
│   ├── strategies/                  # Patrones Strategy
│   │   └── quality_classifier.py    # Estrategias de clasificación de calidad
│   └── factories/                   # Patrones Factory
│       ├── alerta_factory.py        # Factory para crear alertas
│       └── prediccion_factory.py    # Factory para crear predicciones
│
├── presentation/                    # Capa de Presentación (routers/controllers)
│   └── routers/                     # Routers HTTP - solo manejan HTTP
│       ├── notificaciones.py
│       ├── mapa_calor.py
│       ├── predicciones.py
│       ├── auth.py
│       └── sensores.py
│
├── shared/                          # Compartido entre capas
│   ├── constants/                   # Constantes centralizadas
│   │   └── quality_thresholds.py    # Umbrales y configuraciones
│   ├── config.py                    # Configuración de la aplicación
│   └── models.py                    # Modelos Pydantic (DTOs)
│
└── services_old/                    # CÓDIGO VIEJO (mantenido como referencia)
    ├── firebase_service.py          # Servicio monolítico original
    ├── notificaciones_service.py    # Servicio original
    ├── mapa_calor_service.py        # Servicio original
    └── prediccion_service.py        # Servicio original
```

## Principios SOLID Aplicados

### S - Single Responsibility Principle (SRP)
- **Antes**: `FirebaseService` tenía 7+ responsabilidades (acceso a datos, mapeo, autenticación, estadísticas)
- **Ahora**: Cada clase tiene una responsabilidad única:
  - `FirestoreMedicionRepository`: Solo acceso a datos de mediciones
  - `NotificacionService`: Solo orquesta notificaciones
  - `AlertaFactory`: Solo crea alertas
  - `QualityClassifierContext`: Solo clasifica calidad del aire

### O - Open/Closed Principle (OCP)
- **Strategy Pattern**: `QualityClassifier` permite agregar nuevas estrategias de clasificación sin modificar código existente
  - `StandardQualityClassifier`
  - `WHOQualityClassifier`
  - `EPAQualityClassifier`
- **Factory Pattern**: `PrediccionFactory` permite agregar nuevos tipos de predicción sin modificar código

### L - Liskov Substitution Principle (LSP)
- Todos los repositorios concretos implementan las interfaces del dominio
- Pueden sustituirse entre sí sin romper el código

### I - Interface Segregation Principle (ISP)
- Interfaces pequeñas y específicas:
  - `IMedicionRepository`: Solo métodos para mediciones
  - `IUsuarioRepository`: Solo métodos para usuarios
  - No hay interfaces "god object" con métodos no relacionados

### D - Dependency Inversion Principle (DIP)
- **Antes**: Routers dependían de implementaciones concretas (`FirebaseService`)
- **Ahora**: Routers dependen de abstracciones (interfaces) y usan inyección de dependencias
- Servicios de aplicación dependen de interfaces de repositorios, no de implementaciones concretas

## Patrones de Diseño Implementados

### 1. Repository Pattern
**Propósito**: Abstraer el acceso a datos

**Implementación**:
```python
# Interfaz en dominio
class IMedicionRepository(ABC):
    @abstractmethod
    def guardar(self, medicion: Medicion) -> str:
        pass

# Implementación en infraestructura
class FirestoreMedicionRepository(IMedicionRepository):
    def guardar(self, medicion: Medicion) -> str:
        # Implementación concreta con Firestore
```

**Beneficios**:
- Cambiar de Firestore a otra BD sin modificar el dominio
- Facilita testing con mocks
- Separa lógica de negocio de acceso a datos

### 2. Strategy Pattern
**Propósito**: Permitir cambiar algoritmos en tiempo de ejecución

**Implementación**:
```python
# Estrategias de clasificación
class IQualityClassifier(ABC):
    @abstractmethod
    def clasificar(self, co2: float, pm25: float) -> EstadoAire:
        pass

class StandardQualityClassifier(IQualityClassifier):
    def clasificar(self, co2: float, pm25: float) -> EstadoAire:
        # Lógica estándar

class WHOQualityClassifier(IQualityClassifier):
    def clasificar(self, co2: float, pm25: float) -> EstadoAire:
        # Lógica OMS (más estricta)

# Contexto
context = QualityClassifierContext()
context.set_classifier(WHOQualityClassifier())
estado = context.clasificar(co2, pm25)
```

**Beneficios**:
- Cambiar estándares de calidad sin modificar código
- Fácil agregar nuevos estándares
- Configuración flexible

### 3. Factory Pattern
**Propósito**: Centralizar creación de objetos complejos

**Implementación**:
```python
class AlertaFactory:
    def crear_alerta_desde_medicion(self, medicion: Medicion) -> dict:
        estado = self.classifier.clasificar(medicion.co2, medicion.pm25)
        return {
            "tipo": "medicion_actual",
            "estado": estado.value,
            # ...
        }
```

**Beneficios**:
- Lógica de creación centralizada
- Consistencia en la creación de objetos
- Fácil modificar formato de alertas

### 4. Dependency Injection
**Propósito**: Inyectar dependencias en lugar de crearlas internamente

**Implementación**:
```python
# En routers
def get_notificacion_service() -> NotificacionService:
    medicion_repo = FirestoreMedicionRepository()
    prediccion_repo = FirestorePrediccionRepository()
    return NotificacionService(medicion_repo, prediccion_repo)

@router.get("/alertas-calidad")
async def obtener_alertas(
    service: NotificacionService = Depends(get_notificacion_service)
):
    return service.obtener_alertas_calidad()
```

**Beneficios**:
- Fácil testing con mocks
- Bajo acoplamiento
- Flexibilidad para cambiar implementaciones

## Constantes Centralizadas

**Antes**: Umbrales hardcodeados en múltiples lugares
```python
# En notificaciones_service.py
UMBRAL_CO2 = 700
UMBRAL_PM25 = 50

# En mapa_calor_service.py
umbral_co2 = 800
umbral_pm25 = 50

# En prediccion_service.py
if co2 > 800 or pm25 > 50:
    estado = EstadoAire.ALTA
```

**Ahora**: Centralizadas en `shared/constants/quality_thresholds.py`
```python
class QualityThresholds:
    CO2_BUENA_MAX = 550
    CO2_MODERADA_MAX = 800
    PM25_BUENA_MAX = 25
    PM25_MODERADA_MAX = 50
```

**Beneficios**:
- Single Source of Truth
- Fácil modificar umbrales
- Evita duplicación

## Mapeo de Firestore

**Problema**: Firestore usa estructura con `fields` y tipos específicos

**Solución**: Mapeo transparente en repositorios
```python
def _mapear_firestore_a_entidad(self, doc_id: str, data: dict) -> Medicion:
    if 'fields' in data:
        # Estructura nueva con fields
        fields = data['fields']
        co2 = self._extraer_valor_firestore(fields.get('co2'))
        # ...
    else:
        # Estructura antigua (compatibilidad)
        co2 = data.get('co2', 0)
```

**Beneficios**:
- Compatibilidad con estructura antigua y nueva
- Lógica de mapeo encapsulada
- Modelo de dominio limpio

## Routers Refactorizados

**Antes**: Routers con lógica de negocio
```python
@router.post("/login")
async def login(usuario: UsuarioLogin):
    # 50 líneas de lógica de autenticación
    # Validación de passwords
    # Generación de tokens
    # Acceso directo a Firestore
```

**Ahora**: Routers solo manejan HTTP
```python
@router.post("/login")
async def login(
    usuario: UsuarioLogin,
    service: AuthService = Depends(get_auth_service)
):
    try:
        return service.autenticar_usuario(
            email=usuario.email,
            password=usuario.password
        )
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))
```

**Beneficios**:
- Routers delgados (solo HTTP)
- Lógica de negocio en servicios
- Fácil testing de routers
- Separación de responsabilidades clara

## Mejoras en Código Limpio

### Nombres Descriptivos
- **Antes**: `data`, `info`, `tmp`, `handleStuff`
- **Ahora**: `medicion`, `prediccion_entidad`, `clasificar_calidad_aire`

### Funciones Pequeñas
- **Antes**: Funciones de 100+ líneas
- **Ahora**: Funciones de ~20 líneas con responsabilidad única

### Sin Código Duplicado
- Lógica de clasificación centralizada en Strategy
- Lógica de creación centralizada en Factory
- Constantes centralizadas

### Manejo de Errores
- Excepciones específicas con contexto
- No silenciar errores con `catch {}` vacío
- Mensajes de error descriptivos

## Migración y Compatibilidad

### Código Viejo
- Renombrado a `services_old/` para referencia
- Puede eliminarse después de validar nueva arquitectura

### Compatibilidad
- Repositorios mantienen compatibilidad con estructura antigua de Firestore
- Routers mantienen mismos endpoints
- Modelos Pydantic sin cambios (compatibilidad con frontend)

## Próximos Pasos Sugeridos

1. **Testing**: Agregar tests unitarios para cada capa
2. **Seed Data**: Mover datos mock de sensores a seed data
3. **Configuración**: Mover umbrales a variables de entorno
4. **Logging**: Implementar logging estructurado
5. **Validación**: Agregar validación de input en servicios
6. **Caching**: Implementar caching para consultas frecuentes
7. **API Docs**: Actualizar documentación de OpenAPI

## Resumen de Cambios

### Archivos Nuevos Creados
- `app/domain/entities/` (3 archivos)
- `app/domain/repositories/` (4 archivos)
- `app/infrastructure/persistence/` (4 archivos)
- `app/application/services/` (4 archivos)
- `app/application/strategies/` (1 archivo)
- `app/application/factories/` (2 archivos)
- `app/shared/constants/` (1 archivo)
- `ARCHITECTURE.md`

### Archivos Modificados
- `app/routers/notificaciones.py`
- `app/routers/mapa_calor.py`
- `app/routers/predicciones.py`
- `app/routers/auth.py`
- `app/routers/sensores.py`
- `app/models.py` (agregado campo `hum`)

### Archivos Renombrados
- `app/services/` → `app/services_old/`

## Conclusión

La refactorización ha transformado un backend monolítico con violaciones de SOLID en una arquitectura limpia, escalable y mantenible. Los principios de Clean Architecture permiten que el código sea fácil de entender, testear y extender.
