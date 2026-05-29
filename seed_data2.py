import os
import math
import random
from datetime import datetime, timedelta
from dotenv import load_dotenv
import firebase_admin
from firebase_admin import credentials, firestore

# Cargar configuración desde .env
load_dotenv()

def initialize_firebase():
    if not firebase_admin._apps:
        cred_dict = {
            "type": "service_account",
            "project_id": os.getenv("FIREBASE_PROJECT_ID"),
            "private_key_id": os.getenv("FIREBASE_PRIVATE_KEY_ID"),
            "private_key": os.getenv("FIREBASE_PRIVATE_KEY").replace('\\n', '\n'),
            "client_email": os.getenv("FIREBASE_CLIENT_EMAIL"),
            "client_id": os.getenv("FIREBASE_CLIENT_ID"),
            "auth_uri": os.getenv("FIREBASE_AUTH_URI"),
            "token_uri": os.getenv("FIREBASE_TOKEN_URI"),
            "auth_provider_x509_cert_url": os.getenv("FIREBASE_AUTH_PROVIDER_CERT_URL"),
            "client_x509_cert_url": os.getenv("FIREBASE_CLIENT_CERT_URL"),
        }
        cred = credentials.Certificate(cred_dict)
        firebase_admin.initialize_app(cred)
    return firestore.client()

# Lista de sensores con sus estados y rangos coherentes
SENSORES_VALLEDUPAR = [
    # ROJO (Alta contaminación)
    {
        "id_sensor": "boliche",
        "zona": "Boliche",
        "lat": 10.4700,
        "lng": -73.2550,
        "co2_base": 900,
        "co2_var": 100,
        "pm10_base": 60,
        "pm10_var": 15,
        "temp_base": 32,
        "temp_var": 3
    },
    {
        "id_sensor": "terminal",
        "zona": "Terminal de Transporte",
        "lat": 10.4650,
        "lng": -73.2580,
        "co2_base": 850,
        "co2_var": 80,
        "pm10_base": 55,
        "pm10_var": 12,
        "temp_base": 31,
        "temp_var": 3
    },
    {
        "id_sensor": "centro",
        "zona": "Centro Histórico",
        "lat": 10.4637,
        "lng": -73.2528,
        "co2_base": 820,
        "co2_var": 70,
        "pm10_base": 50,
        "pm10_var": 10,
        "temp_base": 30,
        "temp_var": 2
    },
    # AMARILLO (Moderada)
    {
        "id_sensor": "novalito",
        "zona": "Novalito",
        "lat": 10.4686,
        "lng": -73.2622,
        "co2_base": 650,
        "co2_var": 50,
        "pm10_base": 35,
        "pm10_var": 8,
        "temp_base": 29,
        "temp_var": 2
    },
    {
        "id_sensor": "sicarare",
        "zona": "Sicarare",
        "lat": 10.4720,
        "lng": -73.2480,
        "co2_base": 500,
        "co2_var": 40,
        "pm10_base": 28,
        "pm10_var": 6,
        "temp_base": 28,
        "temp_var": 2
    },
    {
        "id_sensor": "fundadores",
        "zona": "Los Fundadores",
        "lat": 10.4532,
        "lng": -73.2612,
        "co2_base": 580,
        "co2_var": 45,
        "pm10_base": 32,
        "pm10_var": 7,
        "temp_base": 29,
        "temp_var": 2
    },
    {
        "id_sensor": "primero_mayo",
        "zona": "Primero de Mayo",
        "lat": 10.4415,
        "lng": -73.2508,
        "co2_base": 560,
        "co2_var": 40,
        "pm10_base": 30,
        "pm10_var": 6,
        "temp_base": 28,
        "temp_var": 2
    },
    {
        "id_sensor": "cerrito",
        "zona": "El Cerrito",
        "lat": 10.4680,
        "lng": -73.2450,
        "co2_base": 600,
        "co2_var": 50,
        "pm10_base": 34,
        "pm10_var": 8,
        "temp_base": 29,
        "temp_var": 2
    },
    {
        "id_sensor": "garupal",
        "zona": "Garupal",
        "lat": 10.4725,
        "lng": -73.2655,
        "co2_base": 530,
        "co2_var": 40,
        "pm10_base": 27,
        "pm10_var": 6,
        "temp_base": 28,
        "temp_var": 2
    },
    # VERDE (Buena)
    {
        "id_sensor": "nevada",
        "zona": "La Nevada",
        "lat": 10.4852,
        "lng": -73.2765,
        "co2_base": 400,
        "co2_var": 30,
        "pm10_base": 18,
        "pm10_var": 5,
        "temp_base": 27,
        "temp_var": 2
    },
    {
        "id_sensor": "villa_del_rio",
        "zona": "Villa del Río",
        "lat": 10.4580,
        "lng": -73.2600,
        "co2_base": 370,
        "co2_var": 25,
        "pm10_base": 14,
        "pm10_var": 4,
        "temp_base": 26,
        "temp_var": 2
    },
    {
        "id_sensor": "san_joaquin",
        "zona": "San Joaquín",
        "lat": 10.4790,
        "lng": -73.2580,
        "co2_base": 390,
        "co2_var": 28,
        "pm10_base": 16,
        "pm10_var": 4,
        "temp_base": 27,
        "temp_var": 2
    },
    {
        "id_sensor": "villa_miriam",
        "zona": "Villa Miriam",
        "lat": 10.4510,
        "lng": -73.2780,
        "co2_base": 380,
        "co2_var": 26,
        "pm10_base": 15,
        "pm10_var": 4,
        "temp_base": 26,
        "temp_var": 2
    },
    {
        "id_sensor": "comuneros",
        "zona": "Los Comuneros",
        "lat": 10.4480,
        "lng": -73.2650,
        "co2_base": 400,
        "co2_var": 30,
        "pm10_base": 17,
        "pm10_var": 5,
        "temp_base": 27,
        "temp_var": 2
    },
    {
        "id_sensor": "guatapuri",
        "zona": "Guatapuri",
        "lat": 10.4750,
        "lng": -73.2700,
        "co2_base": 385,
        "co2_var": 27,
        "pm10_base": 15,
        "pm10_var": 4,
        "temp_base": 26,
        "temp_var": 2
    },
    {
        "id_sensor": "valledupar_norte",
        "zona": "Valledupar Norte",
        "lat": 10.4900,
        "lng": -73.2600,
        "co2_base": 375,
        "co2_var": 25,
        "pm10_base": 14,
        "pm10_var": 4,
        "temp_base": 26,
        "temp_var": 2
    }
]

def clean_old_data(db):
    """Elimina las mediciones de prueba anteriores de los nuevos sensores"""
    print("Limpiando mediciones de prueba anteriores...")
    batch = db.batch()
    count = 0
    
    for sensor in SENSORES_VALLEDUPAR:
        docs = db.collection('mediciones').where('id_sensor', '==', sensor['id_sensor']).stream()
        for doc in docs:
            batch.delete(doc.reference)
            count += 1
            if count % 400 == 0:
                batch.commit()
                batch = db.batch()
    
    batch.commit()
    print(f"Se eliminaron {count} registros antiguos.")

def generate_mediciones(n=300):
    db = initialize_firebase()
    
    # 1. Limpiar datos viejos
    clean_old_data(db)
    
    # 2. Insertar nuevos datos
    batch = db.batch()
    start_time = datetime.now() - timedelta(hours=n)
    collection_ref = db.collection('mediciones')
    
    print(f"Generando {n} mediciones para {len(SENSORES_VALLEDUPAR)} sensores...")
    
    for i in range(n):
        # Seleccionar un sensor al azar
        sensor = random.choice(SENSORES_VALLEDUPAR)
        
        current_time = start_time + timedelta(hours=i)
        hour = current_time.hour
        
        # Lógica física de los datos para que la CNN aprenda patrones
        # Temperatura: varía con hora del día (sinusoide)
        temp_base = sensor['temp_base'] + 2 * math.sin((hour - 11) * math.pi / 12)
        temp = float(temp_base + random.uniform(-1, 1))
        
        # CO2: picos en horas pico (8am y 6pm)
        co2_base = sensor['co2_base'] + 100 * (math.exp(-( (hour-8)**2 / 4 )) + math.exp(-( (hour-18)**2 / 4 )))
        co2 = float(co2_base + random.uniform(-20, 20))
        
        # PM10: correlacionado con CO2
        pm10 = float((co2 - 350) * 0.08 + sensor['pm10_base'] + random.uniform(-5, 5))
        
        # Determinar estado
        if co2 > 1000 or pm10 > 0.1:
            estado = "crítica"
        elif co2 > 800 or pm10 > 0.075:
            estado = "alta"
        elif co2 > 700 or pm10 > 0.05:
            estado = "media"
        elif co2 > 600 or pm10 > 0.035:
            estado = "aceptable"
        elif co2 > 500 or pm10 > 0.025:
            estado = "buena"
        else:
            estado = "excelente"
        
        data = {
            "co2": co2,
            "id_sensor": sensor['id_sensor'],
            "lat": float(sensor['lat'] + random.uniform(-0.001, 0.001)),
            "lng": float(sensor['lng'] + random.uniform(-0.001, 0.001)),
            "pm10": pm10,
            "temperatura": temp,
            "timestamp": current_time,
            "zona": sensor['zona'],
            "estado": estado
        }
        
        new_doc_ref = collection_ref.document()
        batch.set(new_doc_ref, data)
        
        if (i + 1) % 400 == 0:
            batch.commit()
            batch = db.batch()
            
    batch.commit()
    print("¡Nuevas mediciones insertadas exitosamente!")

if __name__ == "__main__":
    generate_mediciones(300)
