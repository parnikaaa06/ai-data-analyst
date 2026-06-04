from fastapi import FastAPI, Depends, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import os
from .db import Base, engine
from .models import User, AuditLog
from .schemas import AuthToken, UserLogin, DatasetMetadata, DatasetPreview, ChatRequest, ChatResponse, AuditEntry
from .services.auth_service import create_default_users, get_db, login_user, get_current_user, authenticate_user, require_role
from .services.data_service import save_dataset_file, load_dataframe, detect_schema, to_preview, mask_pii, create_dataset_record, list_datasets, fetch_dataset
from .services.nlp_service import extract_intent
from .services.analysis_service import build_response
from .services.audit_service import log_event

app = FastAPI(
    title="AI-Powered Conversational Data Analyst System",
    version="1.0.0",
    description="Local AI analytics platform with secure dataset upload, conversational querying, and automatic visualizations.",
)

# CORS configuration - allow frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://127.0.0.1:3000", "http://127.0.0.1:3001"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "ok", "message": "Backend is running"}


@app.on_event("startup")
def startup_event():
    Base.metadata.create_all(bind=engine)
    create_default_users()


@app.post("/login", response_model=AuthToken)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    token = login_user(db, credentials.username, credentials.password)
    user = authenticate_user(db, credentials.username, credentials.password)
    return AuthToken(access_token=token, role=user.role)


@app.post("/datasets/upload")
def upload_dataset(
    name: str = Form(...),
    description: str = Form(default=""),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        file_path = save_dataset_file(file)
        dataset = create_dataset_record(db, name=name, filename=file_path, owner=current_user.username, description=description)
        df = load_dataframe(file_path)
        preview_schema = detect_schema(df)
        preview_rows = to_preview(mask_pii(df, current_user.role))
        log_event(db, current_user.username, "upload_dataset", dataset.id, details=f"Uploaded {name}")
        return {
            "success": True,
            "dataset": {
                "id": dataset.id,
                "name": dataset.name,
                "filename": dataset.filename,
                "owner": dataset.owner,
                "uploaded_at": dataset.uploaded_at.isoformat(),
                "description": dataset.description,
            },
            "schema": preview_schema,
            "preview": preview_rows,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/datasets", response_model=list[DatasetMetadata])
def get_datasets(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    datasets = list_datasets(db, current_user.role, current_user.username)
    return datasets


@app.get("/datasets/{dataset_id}/preview", response_model=DatasetPreview)
def get_dataset_preview(dataset_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    dataset = fetch_dataset(db, dataset_id)
    if current_user.role != "admin" and dataset.owner != current_user.username:
        raise HTTPException(status_code=403, detail="Access denied")
    df = load_dataframe(dataset.filename)
    df = mask_pii(df, current_user.role)
    return {
        "schema": detect_schema(df),
        "preview": to_preview(df),
    }


@app.post("/chat", response_model=ChatResponse)
def chat(body: ChatRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    dataset = fetch_dataset(db, body.dataset_id)
    if current_user.role != "admin" and dataset.owner != current_user.username:
        raise HTTPException(status_code=403, detail="Access denied")
    df = load_dataframe(dataset.filename)
    df = mask_pii(df, current_user.role)
    intent = extract_intent(body.message, list(df.columns))
    response = build_response(df, intent)
    log_event(db, current_user.username, "chat_query", dataset.id, details=body.message)
    return ChatResponse(**response)


@app.get("/audit/logs", response_model=list[AuditEntry])
def get_audit_logs(db: Session = Depends(get_db), _: User = Depends(require_role("admin"))):
    logs = db.query(AuditLog).order_by(AuditLog.timestamp.desc()).limit(100).all()
    return logs


# Catch-all for debugging
@app.get("/")
def root():
    return {"message": "AI Data Analyst Backend API", "docs": "/docs"}


@app.options("/{full_path:path}")
async def options_handler(full_path: str):
    return JSONResponse(content={}, status_code=200)
