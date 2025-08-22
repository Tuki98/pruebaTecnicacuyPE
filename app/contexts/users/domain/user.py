# Importamos lo necesario para crear clases de datos y validar emails
from dataclasses import dataclass
import re
# Importamos las excepciones personalizadas
from app.contexts.users.domain.exceptions import InvalidEmailError, InvalidNameError

# Expresión regular para validar el formato de email
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

# Usamos @dataclass para que Python cree automáticamente métodos como __init__
@dataclass
class User:
    # ID del usuario (puede ser None si es un usuario nuevo)
    id: int | None
    # Nombre del usuario
    name: str
    # Email del usuario (debe tener formato válido)
    email: str
    # Contraseña hasheada (nunca guardar contraseñas en texto plano)
    password_hash: str

    def __post_init__(self):
        """
        Se ejecuta después de inicializar el objeto.
        Valida que el nombre y el email sean válidos.
        """
        # Validamos que el nombre no esté vacío
        if not self.name or not self.name.strip():
            raise InvalidNameError("El nombre no puede estar vacío")
            
        # Validamos que el email tenga un formato correcto
        if not EMAIL_RE.match(self.email):
            raise InvalidEmailError("Formato de email inválido")

# Interfaz para el repositorio de usuarios
# Esta es una interfaz que define qué operaciones debe implementar
# cualquier repositorio de usuarios, sin importar cómo guarde los datos
class UsersRepository:
    """
    Interfaz para el repositorio de usuarios.
    Define las operaciones que cualquier repositorio debe implementar.
    """
    
    def add(self, user: "User") -> "User":
        """
        Guarda un nuevo usuario en la base de datos.
        
        Args:
            user: El usuario a guardar
            
        Returns:
            User: El usuario guardado, con su ID asignado
            
        Raises:
            Exception: Si hay un error al guardar el usuario
        """
        raise NotImplementedError("Este método debe ser implementado por la clase hija")
        
    def get_by_id(self, user_id: int) -> "User | None":
        """
        Busca un usuario por su ID.
        
        Args:
            user_id: El ID del usuario a buscar
            
        Returns:
            User: Si encuentra el usuario
            None: Si no encuentra ningún usuario con ese ID
        """
        raise NotImplementedError("Este método debe ser implementado por la clase hija")
        
    def get_by_email(self, email: str) -> "User | None":
        """
        Busca un usuario por su email.
        
        Args:
            email: El email del usuario a buscar
            
        Returns:
            User: Si encuentra el usuario
            None: Si no encuentra ningún usuario con ese email
        """
        raise NotImplementedError("Este método debe ser implementado por la clase hija")
