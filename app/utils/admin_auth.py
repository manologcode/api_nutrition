from passlib.context import CryptContext
from fastapi import Request, HTTPException, status
from functools import wraps
import hashlib
import secrets

# Contexto de criptografía para contraseñas
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash una contraseña usando bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica una contraseña contra su hash bcrypt."""
    return pwd_context.verify(plain_password, hashed_password)


def generate_session_token() -> str:
    """Genera un token de sesión seguro."""
    return secrets.token_urlsafe(32)


class SessionManager:
    """Gestor de sesiones para administrador."""
    
    def __init__(self):
        self.sessions = {}
    
    def create_session(self, username: str) -> str:
        """Crea una nueva sesión para un usuario."""
        token = generate_session_token()
        self.sessions[token] = {
            "username": username,
            "created_at": __import__("datetime").datetime.utcnow()
        }
        return token
    
    def get_session(self, token: str) -> dict | None:
        """Obtiene una sesión por token."""
        return self.sessions.get(token)
    
    def delete_session(self, token: str) -> bool:
        """Elimina una sesión."""
        if token in self.sessions:
            del self.sessions[token]
            return True
        return False
    
    def is_valid_session(self, token: str) -> bool:
        """Verifica si una sesión es válida."""
        return token in self.sessions


# Instancia global de gestor de sesiones
session_manager = SessionManager()


def get_admin_session(request: Request) -> dict:
    """Obtiene la sesión del administrador desde las cookies."""
    token = request.cookies.get("admin_session")
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No session found"
        )
    
    session = session_manager.get_session(token)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid session"
        )
    
    return session
