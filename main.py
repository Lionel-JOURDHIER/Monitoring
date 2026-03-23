import sys

from fastapi import FastAPI
from loguru import logger

logger.remove()
logger.add(
    sys.stdout,
    level="INFO",
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> - {level} - {message}",
)

app = FastAPI()


@app.get("/")
async def read_root():
    logger.info("gets sur route main")
    return {"message": "Main de l'API"}


@app.get("/health")
async def health_check():
    logger.debug("get sur route health sonde uptime kuma")
    return {"status": "OK", "message": "API is running"}
