from pydantic import BaseModel


class HealthResponse(BaseModel):
    hostname: str
    ip: str
    database: bool