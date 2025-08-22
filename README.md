# Prueba Técnica CuyPE

¡Hola! 👋 Este es un proyecto de API REST desarrollado con Python y FastAPI que implementa un sistema de gestión de usuarios con autenticación JWT y mensajería asíncrona con RabbitMQ.

## 🛠️ Tecnologías utilizadas
- **FastAPI** - Framework web moderno para construir APIs con Python
- **SQLAlchemy** - ORM asíncrono para interactuar con bases de datos
- **PostgreSQL** - Sistema de base de datos relacional
- **RabbitMQ** - Sistema de mensajería para comunicación asíncrona
- **Pika** - Cliente RabbitMQ para Python
- **JWT** - Para autenticación segura
- **pytest** - Para hacer pruebas automáticas
- **Alembic** - Para migraciones de base de datos

## 📁 Estructura del proyecto
```
app/
  main.py                 # Punto de entrada de la aplicación
  config.py               # Configuraciones
  api/
    routes.py             # Rutas de la API principal
    health.py             # Endpoints de salud
  contexts/
    users/                # Módulo de usuarios
      domain/             # Modelos de dominio
      application/        # Casos de uso
      infrastructure/     # Adaptadores para bases de datos y mensajería
        user_consumer.py  # Consumidor de RabbitMQ para eventos de usuario
  shared/                 # Código compartido
    messaging/            # Configuración de mensajería
    security/             # Utilidades de seguridad
  database.py             # Configuración de la base de datos
  container.py            # Contenedor de dependencias

init-db/                 # Scripts de inicialización de la base de datos
 01_init.sql             # Script SQL inicial

tests/                   # Pruebas unitarias e integración
  unit/
  integration/

docker-compose.yml       # Configuración de Docker Compose
docker-compose.override.yml # Configuraciones de desarrollo
.env.example            # Plantilla de variables de entorno
```

## 🚀 Cómo empezar

### Requisitos previos
- Docker y Docker Compose instalados
- Python 3.10 o superior

### Configuración con Docker (recomendado)

1. **Configurar las variables de entorno**
   ```bash
   cp .env.example .env
   ```
   Edita el archivo `.env` según sea necesario.

2. **Iniciar los servicios**
   ```bash
   docker compose up --build -d
   ```

   Una vez iniciado, tendrás:
   - API disponible en: `http://localhost:8000`
   - Documentación de la API: `http://localhost:8000/docs`
   - Interfaz de RabbitMQ: `http://localhost:15672` (usuario: guest, contraseña: guest)
   - Métricas de RabbitMQ: `http://localhost:15692/metrics`
   - Base de datos PostgreSQL en: `localhost:5432`

3. **Verificar el estado de los servicios**
   ```bash
   docker compose ps
   ```

## 📚 Documentación de la API

### Endpoints de Salud
- `GET /health` - Verifica el estado de los servicios dependientes

### Endpoints de Usuarios
- `POST /users` - Crear un nuevo usuario
- `GET /users/{user_id}` - Obtener información de un usuario
- `POST /token` - Obtener token JWT (login)

## 🔍 Monitoreo

### RabbitMQ Management
Accede a la interfaz web de RabbitMQ en `http://localhost:15672` con las credenciales:
- Usuario: `guest`
- Contraseña: `guest`

### Métricas
Las métricas de RabbitMQ están disponibles en formato Prometheus en:
```
http://localhost:15692/metrics
```

## 🛠️ Desarrollo

### Variables de entorno
Crea un archivo `.env` basado en `.env.example` con las siguientes variables:
```
# Base de datos
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=cuyPE

# RabbitMQ
RABBITMQ_DEFAULT_USER=guest
RABBITMQ_DEFAULT_PASS=guest
RABBITMQ_DEFAULT_VHOST=/

# JWT
JWT_SECRET=tu_clave_secreta_aqui
JWT_ALG=HS256
JWT_EXP_MINUTES=60

# URLs
DATABASE_URL=postgresql://postgres:postgres@db:5432/cuyPE
RABBITMQ_URL=amqp://guest:guest@mq:5672/%2F
```

### Comandos útiles

**Reconstruir y reiniciar los contenedores:**
```bash
docker compose up --build -d
```

**Ver logs en tiempo real:**
```bash
docker compose logs -f
```

**Detener todos los servicios:**
```bash
docker compose down
```

**Eliminar volúmenes (cuidado: elimina todos los datos):**
```bash
docker compose down -v
```

## 🧪 Pruebas

### Ejecutar pruebas unitarias
```bash
docker compose run --rm api pytest tests/unit -v
```

### Ejecutar pruebas de integración
```bash
docker compose run --rm api pytest tests/integration -v
```

## 🚨 Solución de problemas

### RabbitMQ no inicia
- Verifica que el puerto 5672 no esté en uso
- Revisa los logs: `docker compose logs mq`

### Problemas de conexión a la base de datos
- Asegúrate de que PostgreSQL esté en ejecución
- Verifica las credenciales en el archivo `.env`

### El worker no se conecta a RabbitMQ
- Verifica que RabbitMQ esté completamente inicializado
- Revisa los logs del worker: `docker compose logs worker-users`
- Asegúrate de que la URL de conexión sea correcta

3. **Ver logs del worker**  
   Para ver los registros del servicio de usuarios:
   ```bash
   docker compose logs -f worker-users
   ```

### Configuración local (sin Docker)

1. **Crear y activar entorno virtual**
   ```bash
   python -m venv .venv
   # En Windows:
   .venv\Scripts\activate
   # En Linux/Mac:
   source .venv/bin/activate
   ```

2. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   cp .env.example .env
   ```

3. **Iniciar la aplicación**
   ```bash
   uvicorn app.main:app --reload
   ```

## 📚 Uso de la API

### Crear un usuario
```bash
curl -X POST http://localhost:8000/api/users \
  -H "Content-Type: application/json" \
  -d '{"name": "Juan", "email": "juan@ejemplo.com", "password": "MiClave123"}'
```

### Obtener un usuario por ID
```bash
curl http://localhost:8000/api/users/1
```

### Iniciar sesión
```bash
curl -X POST http://localhost:8000/api/auth/token \
  -H "Content-Type: application/json" \
  -d '{"email":"juan@ejemplo.com","password":"MiClave123"}'
```

Respuesta:
```json
{
  "access_token": "tu_token_jwt_aquí",
  "token_type": "bearer"
}
```

## 🧪 Pruebas

### Ejecutar pruebas unitarias
```bash
pytest -q --cov=app/contexts/users/domain
```

### Ejecutar pruebas de integración
```bash
pytest -q -m integration
```

## 🤔 ¿Cómo funciona por dentro?

El proyecto sigue una arquitectura hexagonal y separa las responsabilidades en diferentes capas:

1. **Dominio**: Contiene la lógica de negocio pura
2. **Aplicación**: Orquesta los flujos de la aplicación
3. **Infraestructura**: Se encarga de la comunicación con bases de datos y servicios externos

## 📝 Notas para desarrolladores

- La autenticación usa JWT (JSON Web Tokens)
- Las contraseñas se almacenan con hash bcrypt
- Los eventos se publican a través de RabbitMQ para procesamiento asíncrono

## 🚀 Próximos pasos

- [ ] Agregar migraciones con Alembic
- [ ] Implementar refresh tokens
- [ ] Mejorar la documentación de la API
- [ ] Agregar más pruebas

## 📄 Licencia

Este proyecto está bajo la Licencia MIT.
