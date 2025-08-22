# Importamos las cosas que necesitamos
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from app.container import container
from app.shared.exceptions import NotFoundError, ConflictError, ValidationError
from app.contexts.users.application.commands.create_user import CreateUserCommand, CreateUserHandler
from app.contexts.users.application.queries.get_user_by_id import GetUserByIdQuery, GetUserByIdHandler
from app.shared.security import verify_password, create_access_token
from app.config import get_settings

# Importar rutas de salud
from app.api.health import router as health_router

# Creamos el router para las rutas de la API
router = APIRouter()

# Incluir rutas de salud
router.include_router(health_router, tags=["health"], prefix="/health")

# ---------- Modelos para la API ----------
# Modelo para crear un usuario
class UserCreateIn(BaseModel):
    name: str          # Nombre del usuario
    email: EmailStr    # Email del usuario (debe ser un email válido)
    password: str      # Contraseña del usuario

# Modelo para mostrar la información de un usuario
class UserOut(BaseModel):
    id: int           # ID único del usuario
    name: str         # Nombre del usuario
    email: EmailStr   # Email del usuario

# Modelo para el login
class TokenIn(BaseModel):
    email: EmailStr    # Email para iniciar sesión
    password: str      # Contraseña para iniciar sesión

# Modelo para la respuesta del token
class TokenOut(BaseModel):
    access_token: str           # Token de acceso
    token_type: str = "bearer"  # Tipo de token (siempre 'bearer')

# ---------- Commands & Queries endpoints ----------
@router.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreateIn):
    handler = CreateUserHandler(container.user_repository)
    try:
        user = handler.handle(CreateUserCommand(name=payload.name, email=payload.email, password=payload.password))
        return UserOut(id=user.id, name=user.name, email=user.email)
    except ConflictError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))

@router.get("/users/{user_id}", response_model=UserOut)
def get_user(user_id: int):
    handler = GetUserByIdHandler(container.user_repository)
    try:
        user = handler.handle(GetUserByIdQuery(user_id=user_id))
        return UserOut(id=user.id, name=user.name, email=user.email)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

# ---------- Auth endpoints ----------
@router.post("/auth/token", response_model=TokenOut)
def login(payload: TokenIn):
    # Get user by email
    repo = container.user_repository
    user = repo.get_by_email(payload.email)
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    settings = get_settings()
    token = create_access_token(sub=str(user.id), secret=settings.jwt_secret, alg=settings.jwt_alg, exp_minutes=settings.jwt_exp_minutes)
    return TokenOut(access_token=token)
