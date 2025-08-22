# Importaciones necesarias
from fastapi import FastAPI
from app.api.routes import router
from app.shared.database import Base, engine

# Función principal que crea la aplicación FastAPI
def create_app() -> FastAPI:
    # Creamos una instancia de FastAPI con un título descriptivo
    app = FastAPI(title="Prueba Técnica CuyPE API")
    # Incluimos las rutas de la API con el prefijo /api
    app.include_router(router, prefix="/api")
    
    # Este evento se ejecuta cuando la aplicación inicia
    @app.on_event("startup")
    def on_startup():
        # Creamos todas las tablas en la base de datos
        # Esto es solo para desarrollo, en producción usaríamos migraciones
        Base.metadata.create_all(bind=engine)
    return app

app = create_app()
