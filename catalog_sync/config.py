import os

class Settings:
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./catalog.db')
    if DATABASE_URL.startswith("postgres://"):
        DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

settings = Settings()
