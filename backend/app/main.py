import os
import socket as pysocket

from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from .database import get_db, engine, Base
from .schemas import HealthResponse, ComplaintCreate, ComplaintOut, ComplaintStatusUpdate
from .models import Complaint, User
from .crypto_utils import encrypt_phone, decrypt_phone

from .auth import router as auth_router, get_current_user   # YOUR WORK – auth routes (Step 4)

Base.metadata.create_all(bind=engine)

app = FastAPI()

# Register auth router (Step 4)
app.include_router(auth_router)


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Dependency: 401 if not logged in (handled by get_current_user),
    403 if logged in but not an admin."""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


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


@app.get("/api/v1/whoami")
def whoami(request: Request):
    client_ip = request.client.host
    server_ip = os.getenv("SERVER_IP", "127.0.0.1")
    verdict = "local" if client_ip in ("127.0.0.1", server_ip) else "remote"
    return {"client_ip": client_ip, "server_ip": server_ip, "status": verdict}


def to_out(c: Complaint) -> ComplaintOut:
    return ComplaintOut(
        id=c.id,
        owner_id=c.owner_id,
        title=c.title,
        description=c.description,
        category=c.category,
        status=c.status,
        phone=decrypt_phone(c.phone_encrypted),
    )


@app.post("/api/v1/complaints", response_model=ComplaintOut, status_code=201)
def create_complaint(
    complaint: ComplaintCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_complaint = Complaint(
        owner_id=current_user.id,
        title=complaint.title,
        description=complaint.description,
        category=complaint.category,
        phone_encrypted=encrypt_phone(complaint.phone),
    )
    db.add(db_complaint)
    db.commit()
    db.refresh(db_complaint)
    return to_out(db_complaint)


@app.get("/api/v1/complaints", response_model=list[ComplaintOut])
def list_complaints(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Students see only their own complaints; admins see everything.
    query = db.query(Complaint)
    if current_user.role != "admin":
        query = query.filter(Complaint.owner_id == current_user.id)
    return [to_out(c) for c in query.all()]


@app.get("/api/v1/complaints/{complaint_id}", response_model=ComplaintOut)
def get_complaint(
    complaint_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    c = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not c:
        return JSONResponse(status_code=404, content={"error": "not_found"})
    if current_user.role != "admin" and c.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your complaint")
    return to_out(c)


@app.put("/api/v1/complaints/{complaint_id}", response_model=ComplaintOut)
def update_complaint(
    complaint_id: int,
    complaint: ComplaintCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    c = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not c:
        return JSONResponse(status_code=404, content={"error": "not_found"})
    if current_user.role != "admin" and c.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your complaint")
    c.title = complaint.title
    c.description = complaint.description
    c.category = complaint.category
    c.phone_encrypted = encrypt_phone(complaint.phone)
    db.commit()
    db.refresh(c)
    return to_out(c)


@app.patch("/api/v1/complaints/{complaint_id}/status", response_model=ComplaintOut)
def update_status(
    complaint_id: int,
    update: ComplaintStatusUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),   # admin-only route (PDF 3.6)
):
    c = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not c:
        return JSONResponse(status_code=404, content={"error": "not_found"})
    c.status = update.status
    db.commit()
    db.refresh(c)
    return to_out(c)


@app.delete("/api/v1/complaints/{complaint_id}", status_code=204)
def delete_complaint(
    complaint_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    c = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not c:
        return JSONResponse(status_code=404, content={"error": "not_found"})
    if current_user.role != "admin" and c.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your complaint")
    db.delete(c)
    db.commit()
    return None