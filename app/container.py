from app.config import get_settings
from app.shared.database import SessionLocal
from app.contexts.users.infrastructure.user_repository import SqlAlchemyUsersRepository

# Simple service locator for this starter project.
class Container:
    def __init__(self):
        self.settings = get_settings()
        self.db_session_factory = SessionLocal
        self.user_repository = SqlAlchemyUsersRepository(self.db_session_factory)

container = Container()
