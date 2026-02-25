from fastapi import FastAPI
from catalog_sync.main import app as catalog_app

app = FastAPI()
app.mount("/catalog", catalog_app)
