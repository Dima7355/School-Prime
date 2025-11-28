from .start import router as start_router
from .schedule import router as schedule_router
from .admin import router as admin_router
from .giga_chat import router as giga_chat_router
from .calendar import router as calendar_router

__all__ = ['start_router', 'schedule_router', 'admin_router', 'giga_chat_router', 'calendar_router']