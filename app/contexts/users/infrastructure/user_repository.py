# Importamos las clases necesarias para trabajar con la base de datos
from typing import Callable
from sqlalchemy.orm import Session
from sqlalchemy import select
# Importamos las interfaces y modelos de dominio
from app.contexts.users.domain.user import User, UsersRepository
# Importamos el modelo de SQLAlchemy para los usuarios
from app.contexts.users.infrastructure.user_model import UserModel

# Definimos un tipo para la fábrica de sesiones de SQLAlchemy
# Es una función que devuelve una sesión de base de datos
SessionFactory = Callable[[], Session]

class SqlAlchemyUsersRepository(UsersRepository):
    """
    Implementación concreta del repositorio de usuarios usando SQLAlchemy.
    Se encarga de guardar y recuperar usuarios de la base de datos.
    """
    def __init__(self, session_factory: SessionFactory):
        """
        Inicializa el repositorio con una fábrica de sesiones.
        
        Args:
            session_factory: Función que crea una nueva sesión de base de datos
        """
        self._session_factory = session_factory

    def add(self, user: User) -> User:
        """
        Guarda un nuevo usuario en la base de datos.
        
        Args:
            user: El usuario a guardar
            
        Returns:
            User: El usuario guardado con su ID asignado
        """
        # Creamos una nueva sesión de base de datos
        session = self._session_factory()
        
        # Convertimos el usuario de dominio a modelo de SQLAlchemy
        model = UserModel(
            name=user.name, 
            email=user.email, 
            password_hash=user.password_hash
        )
        
        # Añadimos el modelo a la sesión
        session.add(model)
        
        # Forzamos la sincronización con la base de datos para obtener el ID
        session.flush()
        
        # Actualizamos el modelo con los datos de la base de datos
        session.refresh(model)
        
        # Confirmamos los cambios
        session.commit()
        
        # Convertimos el modelo de SQLAlchemy de vuelta a un usuario de dominio
        return User(
            id=model.id, 
            name=model.name, 
            email=model.email, 
            password_hash=model.password_hash
        )

    def get_by_id(self, user_id: int) -> User | None:
        """
        Busca un usuario por su ID.
        
        Args:
            user_id: El ID del usuario a buscar
            
        Returns:
            User: Si encuentra el usuario
            None: Si no existe un usuario con ese ID
        """
        # Creamos una nueva sesión de base de datos
        session = self._session_factory()
        
        # Preparamos la consulta SQL
        stmt = select(UserModel).where(UserModel.id == user_id)
        
        # Ejecutamos la consulta y obtenemos el primer resultado (o None)
        model = session.execute(stmt).scalar_one_or_none()
        
        # Si no encontramos el usuario, devolvemos None
        if not model:
            return None
            
        # Convertimos el modelo de SQLAlchemy a un usuario de dominio
        return User(
            id=model.id, 
            name=model.name, 
            email=model.email, 
            password_hash=model.password_hash
        )

    def get_by_email(self, email: str) -> User | None:
        """
        Busca un usuario por su dirección de email.
        
        Args:
            email: El email del usuario a buscar
            
        Returns:
            User: Si encuentra el usuario
            None: Si no existe un usuario con ese email
        """
        # Creamos una nueva sesión de base de datos
        session = self._session_factory()
        
        # Preparamos la consulta SQL para buscar por email
        stmt = select(UserModel).where(UserModel.email == email)
        
        # Ejecutamos la consulta y obtenemos el primer resultado (o None)
        model = session.execute(stmt).scalar_one_or_none()
        
        # Si no encontramos el usuario, devolvemos None
        if not model:
            return None
            
        # Convertimos el modelo de SQLAlchemy a un usuario de dominio
        return User(
            id=model.id, 
            name=model.name, 
            email=model.email, 
            password_hash=model.password_hash
        )
