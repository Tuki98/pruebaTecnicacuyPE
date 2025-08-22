# Importamos las librerías necesarias
from functools import lru_cache
from pydantic_settings import BaseSettings
from pydantic import Field

# Clase para manejar la configuración de la aplicación
class Settings(BaseSettings):
    # URL de conexión a la base de datos (se lee de la variable de entorno DATABASE_URL)
    database_url: str = Field(..., alias="DATABASE_URL")
    
    # URL de conexión a RabbitMQ para mensajería (se lee de RABBITMQ_URL)
    rabbitmq_url: str = Field(..., alias="RABBITMQ_URL")
    
    # Clave secreta para firmar los tokens JWT (se lee de JWT_SECRET)
    jwt_secret: str = Field(..., alias="JWT_SECRET")
    
    # Algoritmo para firmar los tokens JWT (por defecto HS256)
    jwt_alg: str = Field(default="HS256", alias="JWT_ALG")
    
    # Tiempo de expiración del token en minutos (por defecto 60 minutos)
    jwt_exp_minutes: int = Field(default=60, alias="JWT_EXP_MINUTES")

    class Config:
        # Archivo donde se encuentran las variables de entorno
        env_file = ".env"
        # Ignorar variables extras que no estén definidas
        extra = "ignore"

# Decorador para cachear la configuración y no leer el archivo .env cada vez
@lru_cache
def get_settings() -> Settings:
    # Retorna una instancia de Settings con los valores de las variables de entorno
    # type: ignore[arg-type] es para que el linter no se queje
    return Settings()  # type: ignore[arg-type]
