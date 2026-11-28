from pydantic import BaseModel

class HealthResponse(BaseModel):
    hostname: str
    ip: str
    database: bool
    
class ComplaintCreate(BaseModel):
    title: str
    description: str
    category: str
    phone: str


class ComplaintStatusUpdate(BaseModel):
    status: str


class ComplaintOut(BaseModel):
    id: int
    owner_id: int
    title: str
    description: str
    category: str
    status: str
    phone: str

    class Config:
        from_attributes = True