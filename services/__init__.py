from .user_service import UserService
from .quiz_service import QuizService

# из word_service можно убрать, если объединили с quiz

__all__ = [
    "UserService",
    "QuizService",
]
