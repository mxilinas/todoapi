from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate


class Base(DeclarativeBase):
    id: Mapped[int] = mapped_column(primary_key=True)


migrate = Migrate()
db = SQLAlchemy(model_class=Base)
jwt = JWTManager()
