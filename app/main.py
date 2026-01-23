# main.py
import logging

from fastapi import FastAPI
from fastapi.responses import FileResponse

from app.config import load_config
from app.logger import logger

app = FastAPI()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
config = load_config()
if config.debug:
    app.debug = True
else:
    app.debug = False


@app.get("/")
async def root():
    logger.info("Handling request to root endpoint")
    return FileResponse("app\index.html")


@app.get("/custom")
def read_custom_message():
    return {"message": "This is a custom message!"}


@app.get("/db")
def get_db_info():
    logger.info(f"Connecting to database: {config.db.database_url}")
    return {"database_url": config.db.database_url}
