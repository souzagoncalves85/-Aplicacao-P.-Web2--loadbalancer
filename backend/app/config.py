 
import os

from sqlalchemy.engine import URL


class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL") or URL.create(
        "postgresql+psycopg2",
        username=os.getenv("DB_USER", "user"),
        password=os.getenv("DB_PASSWORD", "password"),
        host=os.getenv("DB_HOST", "db"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "app_db"),
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False