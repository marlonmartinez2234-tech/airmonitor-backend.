from fastapi import APIRouter, HTTPException, status, Depends
from app.models import UsuarioRegistro, UsuarioLogin, Token, UsuarioResponse, BiometricEnableRequest, BiometricLoginRequest, RefreshTokenResponse
from app.application.services.auth_service import AuthService
from app.infrastructure.persistence.firestore_usuario_repository import FirestoreUsuarioRepository

router = APIRouter(prefix="/api/auth", tags=["auth"])

# Dependency injection
def get_auth_service() -> AuthService:
    """Crea instancia del servicio de autenticación con sus dependencias"""
    usuario_repo = FirestoreUsuarioRepository()
    return AuthService(usuario_repo)

@router.post("/registro", response_model=UsuarioResponse)
async def registro(
    usuario: UsuarioRegistro,
    service: AuthService = Depends(get_auth_service)
):
    """Registra un nuevo usuario"""
    try:
        usuario_creado = service.registrar_usuario(
            email=usuario.email,
            password=usuario.password,
            nombre=usuario.nombre
        )
        return UsuarioResponse(**usuario_creado)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error en registro: {str(e)}"
        )

@router.post("/login", response_model=Token)
async def login(
    usuario: UsuarioLogin,
    service: AuthService = Depends(get_auth_service)
):
    """Autentica un usuario y retorna token JWT"""
    try:
        return service.autenticar_usuario(
            email=usuario.email,
            password=usuario.password
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )

@router.post("/token")
async def refresh_token(
    token: str,
    service: AuthService = Depends(get_auth_service)
):
    """Refresca el token JWT"""
    try:
        return service.refrescar_token(token)
    except Exception as e:
        raise HTTPException(
            status_code=401,
            detail=str(e)
        )

# ==================== AUTENTICACIÓN BIOMÉTRICA ====================

@router.post("/biometric/enable", response_model=RefreshTokenResponse)
async def enable_biometric(
    request: BiometricEnableRequest,
    service: AuthService = Depends(get_auth_service)
):
    """
    Habilita autenticación biométrica para un usuario.
    Debe ser llamado después de un login exitoso con email/password.
    """
    try:
        return service.habilitar_biometrico(
            uid=request.uid,
            device_id=request.device_id,
            device_name=request.device_name
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.post("/biometric/login", response_model=RefreshTokenResponse)
async def biometric_login(
    request: BiometricLoginRequest,
    service: AuthService = Depends(get_auth_service)
):
    """
    Login usando autenticación biométrica.
    El frontend valida la huella localmente, luego envía el refresh token.
    """
    try:
        return service.login_biometrico(
            refresh_token=request.refresh_token,
            device_id=request.device_id
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.post("/biometric/disable")
async def disable_biometric(
    uid: str,
    service: AuthService = Depends(get_auth_service)
):
    """
    Deshabilita autenticación biométrica y revoca todos los refresh tokens.
    """
    try:
        return service.deshabilitar_biometrico(uid)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )