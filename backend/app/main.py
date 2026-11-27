import socket as pysocket
import os

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session
from fastapi import Depends

from .database import get_db, engine, Base
from .schemas import HealthResponse

Base.metadata.create_all(bind=engine)

app = FastAPI()


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=400,
        content={"error": "validation_error", "details": exc.errors()},
    )


@app.get("/api/v1/health", response_model=HealthResponse)
def health(db: Session = Depends(get_db)):
    hostname = pysocket.gethostname()
    ip = os.getenv("SERVER_IP", "127.0.0.1")
    try:
        db.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False
    return HealthResponse(hostname=hostname, ip=ip, database=db_ok)

from fastapi import Request

@app.get("/api/v1/whoami")
def whoami(request: Request):
    client_ip = request.client.host
    server_ip = os.getenv("SERVER_IP", "127.0.0.1")
    verdict = "local" if client_ip in ("127.0.0.1", server_ip) else "remote"
    return {"client_ip": client_ip, "server_ip": server_ip, "status": verdict}