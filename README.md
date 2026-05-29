# Air Quality Monitoring API

Backend para sistema de monitoreo de calidad del aire en Valledupar. Sistema que recolecta datos de sensores IoT, procesa predicciones mediante IA (CNN) y visualiza mapas de calor de contaminación.

## Descripción del Sistema

El sistema monitorea la calidad del aire mediante sensores distribuidos en diferentes zonas de Valledupar. Cada sensor mide:
- **CO2** (dióxido de carbono) en ppm
- **PM2.5** (partículas finas) en µg/m³
- **Temperatura** en °C

El backend proporciona:
- API REST para gestión de sensores y mediciones
- Sistema de autenticación de usuarios con JWT
- Predicciones de calidad del aire usando redes neuronales convolucionales (CNN)
- Generación de mapas de calor interpolados
- Almacenamiento de datos en Firebase Firestore

## Arquitectura

### Estructura del Proyecto

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # Punto de entrada de la aplicación FastAPI
│   ├── config.py            # Configuración de variables de entorno
│   ├── models.py            # Modelos Pydantic para validación
│   ├── routers/             # Endpoints de la API
│   │   ├── __init__.py
│   │   ├── auth.py          # Autenticación y registro de usuarios
│   │   ├── sensores.py      # Listado de sensores (mock)
│   │   ├── predicciones.py  # Predicciones de IA
│   │   ├── mapa_calor.py    # Mapas de calor
│   │   └── historial.py     # Historial de mediciones (en construcción)
│   └── services/            # Lógica de negocio
│       ├── firebase_service.py      # Interacción con Firebase
│       ├── prediccion_service.py    # Modelo CNN de predicción
│       └── mapa_calor_service.py    # Interpolación de mapas
├── seed_data.py             # Script para generar datos de prueba
├── modelo_cnn.h5            # Modelo entrenado (generado dinámicamente)
├── requirements.txt         # Dependencias de Python
├── runtime.txt              # Versión de Python requerida
├── .env                     # Variables de entorno (no versionado)
└── .gitignore               # Archivos ignorados por Git
```

### Capas de la Arquitectura

1. **Presentación** (`app/routers/`): Endpoints HTTP que exponen la API
2. **Lógica de Negocio** (`app/services/`): Servicios que encapsulan la lógica compleja
3. **Persistencia** (`app/services/firebase_service.py`): Abstracción sobre Firebase Firestore
4. **Modelos** (`app/models.py`): Contratos de datos con Pydantic

## Funcionalidades

### 1. Autenticación (`/api/auth`)

**Registro de usuarios**
- `POST /api/auth/registro`: Crea un nuevo usuario en Firebase Auth y Firestore
- La contraseña se hashea con SHA-256 antes de almacenar
- Guarda email, nombre, uid y password_hash en colección `usuarios`

**Login**
- `POST /api/auth/login`: Autentica usuario y retorna token JWT
- Verifica contraseña comparando hashes
- Token expira en 30 minutos (configurable)
- Retorna datos del usuario junto con el token

**Refresh token**
- `POST /api/auth/token`: Refresca un token JWT existente

### 2. Sensores (`/api/sensores`)

**Listado de sensores**
- `GET /api/sensores/`: Retorna lista de sensores mock (hardcoded)
- Sensores configurados: Centro Histórico, Novalito, La Nevada, Sicarare, Villa del Río
- Cada sensor incluye: id, zona, latitud, longitud, CO2, PM2.5, temperatura, estado

**Nota**: Actualmente los sensores son datos estáticos. Para integración real, estos endpoints deben conectarse a Firebase.

### 3. Predicciones (`/api/predicciones`)

**Entrenamiento del modelo**
- `POST /api/predicciones/entrenar`: Entrena el modelo CNN con datos de Firebase
- Requiere mínimo 20 mediciones históricas
- Usa ventanas de 12 mediciones para predecir la 13ª
- Guarda el modelo entrenado en `modelo_cnn.h5`
- Calcula efectividad basada en MAE (Mean Absolute Error)
- Registra estadísticas en colección `entrenamientos`

**Predicción individual**
- `POST /api/predicciones/{id_sensor}`: Predice calidad del aire para un sensor
- Parámetro `horas_futura`: 1 a 48 horas
- Si hay <5 datos históricos, usa predicción simple (tendencia lineal)
- Si hay >=5 datos, usa modelo CNN
- Retorna: CO2 predicho, PM2.5 predicho, temperatura predicha, estado, confianza
- Guarda predicción en colección `predicciones`

**Historial de predicciones**
- `GET /api/predicciones/{id_sensor}`: Obtiene últimas 10 predicciones de un sensor

**Estadísticas globales**
- `GET /api/predicciones/estadisticas/globales`: Resumen de efectividad de IA y total de predicciones

### 4. Mapa de Calor (`/api/mapa-calor`)

**Obtener puntos del mapa**
- `GET /api/mapa-calor/?tipo=co2|pm25|temperatura`: Retorna puntos para visualización
- Obtiene últimas 200 mediciones de Firebase
- Aplica interpolación IDW (Inverse Distance Weighted) para suavizar
- Genera grid de 10x10 puntos interpolados entre mediciones reales
- Puntos interpolados tienen menor peso (0.6) que reales (1.0)

**Zonas críticas**
- `GET /api/mapa-calor/zonas-criticas?umbral_co2=800&umbral_pm25=50`: Identifica zonas con contaminación alta
- Filtra mediciones que superan umbrales configurables
- Ordena por severidad (suma de CO2 + PM2.5)

### 5. Historial (`/api/historial`)

**Endpoint en construcción**
- `GET /api/historial/`: Actualmente retorna mensaje de construcción
- Pendiente implementación de consulta histórica por rangos de fechas

## Modelo de Predicción (CNN)

### Arquitectura del Modelo

```python
Conv1D(64 filters, kernel_size=3, activation='relu')
Conv1D(32 filters, kernel_size=3, activation='relu')
Flatten()
Dense(128, activation='relu')
Dropout(0.2)
Dense(64, activation='relu')
Dropout(0.2)
Dense(3, activation='linear')  # Salida: CO2, PM2.5, Temperatura
```

### Configuración de Entrenamiento

- **Optimizador**: Adam
- **Loss function**: MSE (Mean Squared Error)
- **Métrica**: MAE (Mean Absolute Error)
- **Epochs**: 50
- **Batch size**: 8
- **Input shape**: (12, 3) - 12 mediciones históricas con 3 variables cada una

### Lógica de Predicción

1. **Predicción CNN** (cuando hay >=5 datos históricos):
   - Prepara ventana de 12 mediciones (rellena con última si hay menos)
   - Predice valores futuros usando modelo cargado
   - Aplica límites: CO2 mínimo 300, PM2.5 mínimo 0, temperatura mínima 15°C
   - Determina estado según umbrales

2. **Predicción simple** (cuando hay <5 datos):
   - Usa última medición como base
   - Aplica tendencia lineal: +5% CO2/PM2.5 por hora, +0.5°C temperatura por hora
   - Confianza menor (0.5 vs 0.75)

### Umbrales de Calidad del Aire

- **BUENA**: CO2 ≤ 550 ppm Y PM2.5 ≤ 25 µg/m³
- **MODERADA**: CO2 > 550 ppm O PM2.5 > 25 µg/m³ (pero no alta)
- **ALTA**: CO2 > 800 ppm O PM2.5 > 50 µg/m³

## Firebase Firestore

### Colecciones

**sensores**
- Documentos con información de sensores (id_sensor, zona, lat, lng, etc.)
- Timestamp de creación y actualización

**mediciones**
- Mediciones individuales de sensores
- Campos: id_sensor, co2, pm25, temperatura, lat, lng, zona, timestamp
- Índices: timestamp (DESC), id_sensor

**predicciones**
- Predicciones generadas por el modelo
- Campos: id_sensor, horas_futura, valores predichos, confianza, timestamp_prediccion

**entrenamientos**
- Registro de sesiones de entrenamiento
- Campos: muestras, loss, mae, efectividad, timestamp

**usuarios**
- Perfiles de usuarios registrados
- Campos: uid, email, nombre, password_hash, created_at

## Variables de Entorno

El proyecto requiere un archivo `.env` con las siguientes variables:

```env
# Firebase
FIREBASE_PROJECT_ID="monitoreoaire-a69b7"
FIREBASE_PRIVATE_KEY_ID="..."
FIREBASE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----\n..."
FIREBASE_CLIENT_EMAIL="firebase-adminsdk-fbsvc@..."
FIREBASE_CLIENT_ID="..."
FIREBASE_AUTH_URI="https://accounts.google.com/o/oauth2/auth"
FIREBASE_TOKEN_URI="https://oauth2.googleapis.com/token"
FIREBASE_AUTH_PROVIDER_CERT_URL="https://www.googleapis.com/oauth2/v1/certs"
FIREBASE_CLIENT_CERT_URL="https://www.googleapis.com/robot/v1/metadata/x509/..."

# API
SECRET_KEY="clave_super_secreta..."
```

**Nota**: Las credenciales de Firebase se obtienen desde la consola de Firebase → Project Settings → Service Accounts.

## Instalación y Ejecución

### Requisitos Previos

- Python 3.11.4
- Cuenta de Firebase con proyecto configurado
- Service account de Firebase con permisos de Firestore y Auth

### Pasos de Instalación

1. **Clonar el repositorio**
   ```bash
   git clone <repo-url>
   cd backend
   ```

2. **Crear entorno virtual**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   venv\Scripts\activate     # Windows
   ```

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno**
   - Copiar `.env.example` (si existe) a `.env`
   - Completar con credenciales de Firebase

5. **Generar datos de prueba (opcional)**
   ```bash
   python seed_data.py
   ```
   Este script genera 200 mediciones simuladas con patrones físicos realistas para 8 barrios de Valledupar.

### Ejecución del Servidor

**Modo desarrollo (con auto-reload)**
```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Modo producción**
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

**Ejecutar directamente**
```bash
python app/main.py
```

### Endpoints Disponibles

Una vez iniciado el servidor:

- **API**: http://localhost:8000
- **Documentación Swagger**: http://localhost:8000/docs
- **Documentación ReDoc**: http://localhost:8000/redoc
- **Health check**: http://localhost:8000/health

## Script de Datos de Prueba (`seed_data.py`)

### Funcionalidad

El script `seed_data.py` genera datos sintéticos para probar el sistema:

1. **Limpieza**: Elimina mediciones anteriores del sensor de prueba
2. **Generación**: Crea 200 mediciones distribuidas en 8 barrios de Valledupar
3. **Patrones físicos**:
   - Temperatura: sigue curva sinusoidal diaria (máximo ~34°C al mediodía)
   - CO2: picos en horas pico (8am y 6pm) usando funciones gaussianas
   - PM2.5: correlacionado con CO2 (fórmula: (CO2-400)*0.12 + 12)
4. **Batch writes**: Usa operaciones batch de Firestore para eficiencia

### Barrios Configurados

- La Nevada
- Los Fundadores
- Primero de Mayo
- El Cerrito
- Garupal
- San Joaquin
- Centro
- Villa Miriam

## Seguridad

### Autenticación

- Contraseñas hasheadas con SHA-256 (nota: en producción usar bcrypt/argon2)
- Tokens JWT con expiración de 30 minutos
- Validación de email (lowercase y trim)

### CORS

Configurado para permitir todos los orígenes en desarrollo. En producción, restringir a dominios específicos:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://tu-dominio.com"],  # Especificar en producción
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Problemas Conocidos y Limitaciones

1. **Sensores mock**: El endpoint `/api/sensores` retorna datos estáticos, no conecta a Firebase
2. **Historial en construcción**: Endpoint `/api/historial` no implementado
3. **Hash de contraseña**: SHA-256 no es adecuado para producción (usar bcrypt)
4. **Sin validación de email**: No se verifica que el email sea real
5. **Sin rate limiting**: API vulnerable a abuso
6. **Modelo simple**: CNN básica, podría mejorarse con arquitectura más compleja
7. **Sin tests**: No hay pruebas unitarias ni de integración

## Mejoras Futuras Sugeridas

- [ ] Conectar endpoint de sensores a Firebase
- [ ] Implementar endpoint de historial con filtros de fecha
- [ ] Migrar hash de contraseñas a bcrypt
- [ ] Agregar rate limiting con slowapi
- [ ] Implementar validación de email (envío de confirmación)
- [ ] Agregar tests unitarios y de integración
- [ ] Implementar logging estructurado
- [ ] Agregar métricas con Prometheus
- [ ] Configurar CI/CD
- [ ] Documentación de API con OpenAPI más detallada
- [ ] Mejorar arquitectura del modelo CNN (LSTM + CNN híbrido)
- [ ] Agregar autenticación OAuth2 con Google/Facebook
- [ ] Implementar websockets para actualizaciones en tiempo real

## Licencia

[Agregar licencia según corresponda]

## Contacto

[Agregar información de contacto del equipo de desarrollo]
