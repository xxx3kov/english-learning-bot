from database.repository import UserRepository


class UserService:
    """
    Сервис для управления пользователями.

    Использует UserRepository для доступа к данным.
    """

    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def get_or_create_user(self, telegram_id: int):
        """Найти или создать пользователя по telegram_id"""
        return self.user_repository.get_or_create(telegram_id)
