from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Model

class Users(Model):
    user_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String)
    birthyear: Mapped[int] = mapped_column(Integer)
    phone: Mapped[int] = mapped_column(Integer, primary_key=True)





