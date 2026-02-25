from fastapi import FastAPI
from app.main import app as risk_app

app = FastAPI()
app.mount("/risk", risk_app)
