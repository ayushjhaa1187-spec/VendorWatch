import os

class Settings:
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./catalog.db')
    API_KEY = os.getenv('API_KEY', 'default-secret-key')

settings = Settings()
