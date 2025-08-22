from dataclasses import dataclass
from app.contexts.users.domain.user import UsersRepository, User
from app.shared.exceptions import NotFoundError

@dataclass(frozen=True)
class GetUserByIdQuery:
    user_id: int

class GetUserByIdHandler:
    def __init__(self, repo: UsersRepository):
        self.repo = repo

    def handle(self, query: GetUserByIdQuery) -> User:
        user = self.repo.get_by_id(query.user_id)
        if not user:
            raise NotFoundError("User not found")
        return user
