"""
Cliente Firebase centralizado (Singleton).
Garantiza que Firebase se inicialice solo una vez.
"""
import firebase_admin
from firebase_admin import firestore, credentials
from app.config import settings


class FirebaseClient:
    """Singleton para el cliente de Firebase"""
    
    _instance = None
    _db = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(FirebaseClient, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Inicializa Firebase si no está inicializado"""
        try:
            if not firebase_admin._apps:
                cred_dict = {
                    "type": "service_account",
                    "project_id": settings.FIREBASE_PROJECT_ID,
                    "private_key_id": settings.FIREBASE_PRIVATE_KEY_ID,
                    "private_key": settings.FIREBASE_PRIVATE_KEY.replace('\\n', '\n'),
                    "client_email": settings.FIREBASE_CLIENT_EMAIL,
                    "client_id": settings.FIREBASE_CLIENT_ID,
                    "auth_uri": settings.FIREBASE_AUTH_URI,
                    "token_uri": settings.FIREBASE_TOKEN_URI,
                    "auth_provider_x509_cert_url": settings.FIREBASE_AUTH_PROVIDER_CERT_URL,
                    "client_x509_cert_url": settings.FIREBASE_CLIENT_CERT_URL,
                }
                
                cred = credentials.Certificate(cred_dict)
                firebase_admin.initialize_app(cred)
            
            self._db = firestore.client()
        except Exception as e:
            print(f"Error inicializando Firebase: {e}")
            raise
    
    @property
    def db(self):
        """Retorna la instancia de Firestore"""
        return self._db


# Instancia global
firebase_client = FirebaseClient()
