"""
Servicio de aplicación para autenticación.
Orquesta la lógica de autenticación usando repositorios.
"""
import hashlib
from typing import Optional, Dict
from datetime import datetime, timedelta
from jose import jwt, JWTError
from firebase_admin import auth as firebase_auth
from app.domain.repositories.usuario_repository import IUsuarioRepository
from app.config import settings
from app.shared.constants.quality_thresholds import AuthConfig


class AuthService:
    """Servicio de aplicación para gestión de autenticación"""
    
    def __init__(self, usuario_repository: IUsuarioRepository):
        """
        Inicializa el servicio con inyección de dependencias.
        """
        self.usuario_repository = usuario_repository
    
    def registrar_usuario(self, email: str, password: str, nombre: str) -> Dict:
        """
        Registra un nuevo usuario en Firebase Auth y Firestore.
        """
        try:
            email_limpio = email.strip().lower()
            password_limpia = password.strip()
            nombre_limpio = nombre.strip()
            
            # Crear usuario en Firebase Auth
            user = firebase_auth.create_user(
                email=email_limpio,
                password=password_limpia,
                display_name=nombre_limpio
            )
            
            # Hashear password
            password_hash = self._hashear_password(password_limpia)
            
            # Guardar en Firestore
            usuario_data = self.usuario_repository.crear(
                email=email_limpio,
                password_hash=password_hash,
                nombre=nombre_limpio,
                uid=user.uid
            )
            
            return usuario_data
        except Exception as e:
            raise Exception(f"Error en registro: {str(e)}")
    
    def autenticar_usuario(self, email: str, password: str) -> Dict:
        """
        Autentica un usuario y retorna token JWT.
        """
        try:
            email_limpio = email.strip().lower()
            password_limpia = password.strip()
            
            # Buscar usuario por email
            usuario_db = self.usuario_repository.obtener_por_email(email_limpio)
            
            if not usuario_db:
                raise Exception("El usuario no existe. Por favor, regístrate.")
            
            # Verificar si tiene hash
            if 'password_hash' not in usuario_db:
                raise Exception("Tu cuenta es antigua. Crea una cuenta nueva.")
            
            # Verificar password
            password_hash_input = self._hashear_password(password_limpia)
            
            if usuario_db['password_hash'] != password_hash_input:
                raise Exception("Contraseña incorrecta.")
            
            # Actualizar última conexión
            self.usuario_repository.actualizar_ultima_conexion(usuario_db['uid'])
            
            # Obtener usuario actualizado
            usuario_actualizado = self.usuario_repository.obtener_por_uid(usuario_db['uid'])
            
            # Generar token JWT
            access_token = self._generar_access_token(usuario_actualizado)
            
            return {
                "access_token": access_token,
                "token_type": "bearer",
                "usuario": usuario_actualizado
            }
        except Exception as e:
            raise Exception(f"Error de autenticación: {str(e)}")
    
    def refrescar_token(self, token: str) -> Dict:
        """Refresca el token JWT"""
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            email = payload.get("email")
            
            if email is None:
                raise Exception("Token inválido")
            
            access_token = self._generar_access_token({"email": email})
            
            return {"access_token": access_token, "token_type": "bearer"}
        except JWTError:
            raise Exception("Token inválido")
    
    def habilitar_biometrico(self, uid: str, device_id: str, device_name: str = None) -> Dict:
        """
        Habilita autenticación biométrica para un usuario.
        """
        try:
            # Marcar usuario con biométrico habilitado
            self.usuario_repository.habilitar_biometrico(uid, device_id)
            
            # Crear refresh token
            refresh_token = self._crear_refresh_token(uid, device_id, device_name)
            
            # Generar access token inicial
            usuario = self.usuario_repository.obtener_por_uid(uid)
            access_token = self._generar_access_token(usuario)
            
            return {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "bearer",
                "usuario": usuario
            }
        except Exception as e:
            raise Exception(f"Error habilitando biométrico: {str(e)}")
    
    def login_biometrico(self, refresh_token: str, device_id: str) -> Dict:
        """
        Login usando autenticación biométrica.
        """
        try:
            # Validar refresh token
            usuario = self._validar_refresh_token(refresh_token, device_id)
            
            if not usuario:
                raise Exception("Refresh token inválido o expirado")
            
            # Actualizar última conexión
            self.usuario_repository.actualizar_ultima_conexion(usuario['uid'])
            
            # Obtener usuario actualizado
            usuario_actualizado = self.usuario_repository.obtener_por_uid(usuario['uid'])
            
            # Generar nuevo access token
            access_token = self._generar_access_token(usuario_actualizado)
            
            # Generar nuevo refresh token (rotación)
            nuevo_refresh_token = self._crear_refresh_token(
                usuario['uid'],
                device_id,
                None
            )
            
            # Revocar el refresh token anterior
            self._revocar_refresh_token(refresh_token)
            
            return {
                "access_token": access_token,
                "refresh_token": nuevo_refresh_token,
                "token_type": "bearer",
                "usuario": usuario_actualizado
            }
        except Exception as e:
            raise Exception(f"Error en login biométrico: {str(e)}")
    
    def deshabilitar_biometrico(self, uid: str) -> Dict:
        """Deshabilita autenticación biométrica"""
        try:
            self.usuario_repository.deshabilitar_biometrico(uid)
            return {"mensaje": "Autenticación biométrica deshabilitada"}
        except Exception as e:
            raise Exception(f"Error deshabilitando biométrico: {str(e)}")
    
    def _hashear_password(self, password: str) -> str:
        """Hashea una contraseña usando SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def _generar_access_token(self, usuario: Dict) -> str:
        """Genera un token JWT de acceso"""
        to_encode = {
            "email": usuario.get('email'),
            "uid": usuario.get('uid'),
            "exp": datetime.utcnow() + timedelta(minutes=AuthConfig.ACCESS_TOKEN_EXPIRE_MINUTES)
        }
        
        return jwt.encode(
            to_encode,
            settings.SECRET_KEY,
            algorithm=settings.ALGORITHM
        )
    
    def _crear_refresh_token(self, uid: str, device_id: str, device_name: str = None) -> str:
        """Crea un refresh token para autenticación biométrica"""
        from jose import jwt
        
        expires_at = datetime.now() + timedelta(days=AuthConfig.REFRESH_TOKEN_EXPIRE_DAYS)
        
        to_encode = {
            "uid": uid,
            "device_id": device_id,
            "type": "refresh",
            "exp": expires_at
        }
        
        refresh_token = jwt.encode(
            to_encode,
            settings.SECRET_KEY,
            algorithm=settings.ALGORITHM
        )
        
        # Guardar en Firestore (necesita acceso directo a db)
        # Esto se movería a un repositorio de tokens en el futuro
        try:
            import firebase_admin
            from firebase_admin import firestore
            if not firebase_admin._apps:
                from firebase_admin import credentials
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
            
            db = firestore.client()
            token_data = {
                "token": refresh_token,
                "uid": uid,
                "device_id": device_id,
                "device_name": device_name or AuthConfig.DEFAULT_DEVICE_NAME,
                "created_at": datetime.now(),
                "expires_at": expires_at,
                "revoked": False
            }
            db.collection('refresh_tokens').document(refresh_token).set(token_data)
        except Exception as e:
            raise Exception(f"Error creando refresh token: {str(e)}")
        
        return refresh_token
    
    def _validar_refresh_token(self, refresh_token: str, device_id: str) -> Optional[Dict]:
        """Valida un refresh token y retorna el usuario si es válido"""
        try:
            from jose import jwt, JWTError
            from datetime import timezone
            import firebase_admin
            from firebase_admin import firestore
            
            # Decodificar JWT
            payload = jwt.decode(
                refresh_token,
                settings.SECRET_KEY,
                algorithms=[settings.ALGORITHM]
            )
            
            # Verificar tipo
            if payload.get("type") != "refresh":
                return None
            
            # Verificar device_id
            if payload.get("device_id") != device_id:
                return None
            
            # Verificar en Firestore
            db = firestore.client()
            doc = db.collection('refresh_tokens').document(refresh_token).get()
            
            if not doc.exists:
                return None
            
            token_data = doc.to_dict()
            
            if token_data.get("revoked", False):
                return None
            
            # Verificar expiración
            now = datetime.now(timezone.utc)
            expires_at = token_data.get("expires_at")
            if now > expires_at:
                return None
            
            # Obtener usuario
            uid = payload.get("uid")
            return self.usuario_repository.obtener_por_uid(uid)
        except Exception:
            return None
    
    def _revocar_refresh_token(self, refresh_token: str) -> None:
        """Revoca un refresh token"""
        try:
            import firebase_admin
            from firebase_admin import firestore
            db = firestore.client()
            doc_ref = db.collection('refresh_tokens').document(refresh_token)
            doc_ref.update({"revoked": True, "revoked_at": datetime.now()})
        except Exception:
            pass
