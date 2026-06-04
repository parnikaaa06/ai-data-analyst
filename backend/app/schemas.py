from typing import List, Optional, Any
from pydantic import BaseModel

class AuthToken(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str

class UserLogin(BaseModel):
    username: str
    password: str

class DatasetSchemaField(BaseModel):
    name: str
    dtype: str

class DatasetMetadata(BaseModel):
    id: int
    name: str
    filename: str
    owner: str
    uploaded_at: str
    description: Optional[str]

    class Config:
        from_attributes = True

class DatasetPreview(BaseModel):
    schema: List[DatasetSchemaField]
    preview: List[dict]

class ChatRequest(BaseModel):
    dataset_id: int
    message: str
    conversation_history: Optional[List[dict]] = []

class ChartData(BaseModel):
    type: str
    labels: List[Any]
    datasets: List[dict]

class InsightItem(BaseModel):
    title: str
    detail: str
    confidence: Optional[float]

class ChatResponse(BaseModel):
    answer: str
    query: str
    chart: Optional[ChartData]
    table: Optional[List[dict]]
    insights: Optional[List[InsightItem]]
    recommendation: Optional[str]
    warnings: Optional[List[str]] = []

class AuditEntry(BaseModel):
    user: str
    action: str
    dataset_id: Optional[int]
    details: Optional[str]
    timestamp: str

    class Config:
        from_attributes = True
