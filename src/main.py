from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import ForeignKey
from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy.orm import Mapped, mapped_column

# Init App

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///project.db"

# Init Database

class Base(DeclarativeBase):
    id: Mapped[int] = mapped_column(primary_key=True)

db = SQLAlchemy(model_class=Base)

db.init_app(app)

# Define Database Models

class User(db.Model):
    __tablename__ = "user_table"
    username: Mapped[str] = mapped_column(unique=True)
    tasks: Mapped[list["Task"]] = relationship()
    # TODO: Add hashed_password

class Task(db.Model):
    __tablename__ = "task_table"
    title: Mapped[str] = mapped_column(unique=True)
    completed: Mapped[bool] = mapped_column()
    user_id: Mapped[int] = mapped_column(ForeignKey("user_table.id"))

with app.app_context(): db.create_all() # Create tables

@app.route("/")
def hello_world():
    return "<p>Hello, World!</p>"
