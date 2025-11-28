from sqlalchemy import select
from app.database.models import User

async def get_user_by_telegram_id(session, telegram_id: int):
    """Безопасно находит пользователя по telegram_id"""
    result = await session.execute(
        select(User).where(User.telegram_id == telegram_id)
    )
    return result.scalar_one_or_none()