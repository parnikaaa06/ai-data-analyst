import os
import uuid
import pandas as pd
from fastapi import UploadFile, HTTPException
from sqlalchemy.orm import Session
from ..models import Dataset
from ..services.auth_service import get_current_user
from typing import List, Dict, Any

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UPLOAD_ROOT = os.path.join(BASE_DIR, "data")
PII_COLUMNS = ["email", "ssn", "phone", "customer_name", "name"]

os.makedirs(UPLOAD_ROOT, exist_ok=True)

def save_dataset_file(upload_file: UploadFile) -> str:
    extension = os.path.splitext(upload_file.filename)[1].lower()
    if extension != ".csv":
        raise HTTPException(status_code=400, detail="Only CSV uploads are supported")
    token = f"{uuid.uuid4().hex}{extension}"
    destination = os.path.join(UPLOAD_ROOT, token)
    with open(destination, "wb") as buffer:
        buffer.write(upload_file.file.read())
    return destination


def load_dataframe(path: str) -> pd.DataFrame:
    # Try multiple encodings to handle different file formats
    encodings = ['utf-8', 'iso-8859-1', 'latin-1', 'cp1252', 'windows-1252', 'utf-16']
    
    for encoding in encodings:
        try:
            df = pd.read_csv(path, encoding=encoding)
            
            # Auto-detect and parse date columns with multiple formats
            date_formats = ['%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y', '%Y/%m/%d', '%m-%d-%Y', '%d-%m-%Y', '%Y%m%d', '%m%d%Y']
            
            for col in df.columns:
                # Skip if column already datetime type
                if pd.api.types.is_datetime64_any_dtype(df[col]):
                    continue
                
                # Check if column name suggests it's a date field
                if any(date_keyword in col.lower() for date_keyword in ['date', 'time', 'datetime', 'timestamp', 'created', 'updated', 'posted', 'modified']):
                    # Try each date format
                    for date_format in date_formats:
                        try:
                            df[col] = pd.to_datetime(df[col], format=date_format, errors='raise')
                            break
                        except (ValueError, TypeError):
                            continue
                    else:
                        # If specific formats fail, try pandas' infer_datetime_format
                        try:
                            df[col] = pd.to_datetime(df[col], infer_datetime_format=True, errors='coerce')
                        except Exception:
                            pass
            
            return df
        except (UnicodeDecodeError, UnicodeError):
            continue
        except Exception as exc:
            # If it's not an encoding error, raise immediately
            raise HTTPException(status_code=400, detail=f"Dataset could not be loaded: {exc}")
    
    # If all encodings fail, raise error
    raise HTTPException(
        status_code=400, 
        detail="Dataset could not be loaded: Unable to read file with any supported encoding (utf-8, iso-8859-1, cp1252, windows-1252, utf-16). Please ensure the CSV file is properly formatted."
    )


def detect_schema(df: pd.DataFrame) -> List[Dict[str, str]]:
    schema = []
    for name, dtype in df.dtypes.items():
        column_type = str(dtype)
        if "datetime" in column_type:
            column_type = "datetime"
        elif "int" in column_type:
            column_type = "integer"
        elif "float" in column_type:
            column_type = "float"
        else:
            column_type = "string"
        schema.append({"name": name, "dtype": column_type})
    return schema


def to_preview(df: pd.DataFrame, sample_count: int = 10) -> List[Dict[str, Any]]:
    preview = df.head(sample_count).fillna("").to_dict(orient="records")
    return preview


def mask_pii(df: pd.DataFrame, user_role: str) -> pd.DataFrame:
    if user_role == "admin":
        return df
    masked = df.copy()
    for column in masked.columns:
        lower = column.lower()
        if any(key in lower for key in PII_COLUMNS):
            masked[column] = masked[column].astype(str).apply(lambda value: "***MASKED***")
    return masked


def create_dataset_record(db: Session, name: str, filename: str, owner: str, description: str = None) -> Dataset:
    dataset = Dataset(name=name, filename=filename, owner=owner, description=description)
    db.add(dataset)
    db.commit()
    db.refresh(dataset)
    return dataset


def list_datasets(db: Session, user_role: str, username: str) -> List[Dataset]:
    if user_role == "admin":
        return db.query(Dataset).order_by(Dataset.uploaded_at.desc()).all()
    return db.query(Dataset).filter(Dataset.owner == username).order_by(Dataset.uploaded_at.desc()).all()


def fetch_dataset(db: Session, dataset_id: int) -> Dataset:
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return dataset
