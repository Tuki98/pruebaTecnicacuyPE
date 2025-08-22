import os
import pytest
from app.shared.database import Base, engine, session_scope
from app.contexts.users.infrastructure.user_repository import SqlAlchemyUsersRepository
from app.contexts.users.application.commands.create_user import CreateUserHandler, CreateUserCommand
from app.contexts.users.application.queries.get_user_by_id import GetUserByIdHandler, GetUserByIdQuery

@pytest.mark.integration
def test_create_and_get_user_in_db():
    # This test assumes DATABASE_URL is set and reachable.
    Base.metadata.create_all(bind=engine)
    repo = SqlAlchemyUsersRepository(lambda: session_scope().__enter__())
    handler = CreateUserHandler(repo)
    created = handler.handle(CreateUserCommand(name="Test", email="test@example.com", password="secret123"))
    assert created.id is not None

    qh = GetUserByIdHandler(repo)
    fetched = qh.handle(GetUserByIdQuery(user_id=created.id))
    assert fetched.email == "test@example.com"
