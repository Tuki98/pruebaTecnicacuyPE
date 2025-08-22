# Importamos lo necesario para crear comandos y manejar usuarios
from dataclasses import dataclass
# Importamos el modelo de usuario y su repositorio
from app.contexts.users.domain.user import User, UsersRepository
# Importamos las excepciones personalizadas
from app.shared.exceptions import ConflictError
# Importamos funciones de seguridad
from app.shared.security import hash_password
# Importamos el sistema de mensajería para publicar eventos
from app.shared.messaging import publish_event, ROUTING_KEY_USER_CREATED

# Comando para crear un nuevo usuario
# Usamos @dataclass(frozen=True) para que sea inmutable
@dataclass(frozen=True)
class CreateUserCommand:
    """
    Comando que contiene los datos necesarios para crear un usuario.
    Es inmutable (no se puede modificar una vez creado).
    """
    name: str      # Nombre del usuario
    email: str     # Email del usuario (debe ser único)
    password: str  # Contraseña en texto plano (se hasheará antes de guardar)

class CreateUserHandler:
    """
    Manejador que se encarga de procesar el comando CreateUserCommand.
    Sigue el patrón Command Handler del CQRS.
    """
    def __init__(self, repo: UsersRepository):
        """
        Inicializa el manejador con un repositorio de usuarios.
        
        Args:
            repo: Repositorio para acceder a los datos de los usuarios
        """
        self.repo = repo

    def handle(self, cmd: CreateUserCommand) -> User:
        """
        Procesa el comando para crear un nuevo usuario.
        
        Args:
            cmd: Comando con los datos del usuario a crear
            
        Returns:
            User: El usuario creado
            
        Raises:
            ConflictError: Si ya existe un usuario con el mismo email
        """
        # Verificamos si ya existe un usuario con el mismo email
        existing = self.repo.get_by_email(cmd.email)
        if existing:
            raise ConflictError("Ya existe un usuario con este email")
            
        # Hasheamos la contraseña antes de guardarla
        hashed = hash_password(cmd.password)
        
        # Creamos un nuevo usuario (el ID será asignado por la base de datos)
        user = User(
            id=None, 
            name=cmd.name, 
            email=cmd.email, 
            password_hash=hashed
        )
        
        # Guardamos el usuario en la base de datos
        created = self.repo.add(user)
        
        # Publicamos un evento de dominio indicando que se creó un usuario
        # Esto permite que otros componentes reaccionen a este evento
        publish_event(
            ROUTING_KEY_USER_CREATED, 
            {
                "id": created.id, 
                "email": created.email, 
                "name": created.name
            }
        )
        
        # Devolvemos el usuario creado
        return created
