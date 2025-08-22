# Importamos las librerías necesarias
import time
import jwt
from typing import Any, Dict
from passlib.context import CryptContext  # Para manejar el hashing de contraseñas

# Configuramos el contexto para hashear contraseñas con bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(plain: str) -> str:
    """
    Hashea una contraseña en texto plano usando bcrypt.
    
    Args:
        plain: La contraseña en texto plano a hashear
        
    Returns:
        str: La contraseña hasheada
    """
    return pwd_context.hash(plain)

def verify_password(plain: str, hashed: str) -> bool:
    """
    Verifica si una contraseña en texto plano coincide con su versión hasheada.
    
    Args:
        plain: Contraseña en texto plano
        hashed: Contraseña hasheada para comparar
        
    Returns:
        bool: True si coinciden, False si no
    """
    return pwd_context.verify(plain, hashed)

def create_access_token(sub: str, secret: str, alg: str, exp_minutes: int) -> str:
    """
    Crea un token JWT para autenticación.
    
    Args:
        sub: Identificador del usuario (subject)
        secret: Clave secreta para firmar el token
        alg: Algoritmo de encriptación (ej: 'HS256')
        exp_minutes: Tiempo de expiración en minutos
        
    Returns:
        str: Token JWT codificado
    """
    now = int(time.time())  # Timestamp actual
    payload: Dict[str, Any] = {
        "sub": sub,  # Identificador del usuario
        "iat": now,  # Fecha de emisión (issued at)
        "exp": now + (exp_minutes * 60),  # Fecha de expiración
    }
    # Codificamos el payload en un token JWT
    return jwt.encode(payload, secret, algorithm=alg)

def decode_token(token: str, secret: str, alg: str) -> Dict[str, Any]:
    """
    Decodifica un token JWT para obtener su contenido.
    
    Args:
        token: Token JWT a decodificar
        secret: Clave secreta para verificar la firma
        alg: Algoritmo de encriptación usado
        
    Returns:
        Dict: Contenido del token decodificado
        
    Raises:
        jwt.PyJWTError: Si el token es inválido o ha expirado
    """
    return jwt.decode(token, secret, algorithms=[alg])
