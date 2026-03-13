from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import func
import json
import logging
from datetime import datetime

from . import crud, schemas, utils, models          # added models import
from .database import SessionLocal, engine
from .models import Base

# Create tables (if not exist)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Retail Banking Transaction API")

# Mount static files (frontend)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

logger = logging.getLogger(__name__)

@app.post("/upload/")
async def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Upload a JSON file containing banking transactions.
    """
    if not file.filename.endswith('.json'):
        raise HTTPException(status_code=400, detail="Only JSON files are accepted")

    try:
        content = await file.read()
        data = json.loads(content)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid JSON: {str(e)}")

    # Parse and validate using Pydantic
    try:
        file_data = schemas.FileUploadSchema(**data)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"JSON structure invalid: {str(e)}")

    # Check if file already processed (based on file_id)
    existing_file = db.query(models.FileLog).filter(models.FileLog.file_id == file_data.file_id).first()
    if existing_file:
        raise HTTPException(status_code=409, detail=f"File with ID {file_data.file_id} already processed")

    record_count = 0
    try:
        # Process each transaction - pass file_id to create_transaction
        for txn in file_data.transactions:
            crud.create_transaction(db, txn, file_data.file_id)
            record_count += 1

        # Log file processing
        crud.log_file_processing(db, file_data.file_id, file.filename, record_count, "success")
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"Error processing file: {e}")
        # Log failure
        crud.log_file_processing(db, file_data.file_id, file.filename, 0, "failed")
        db.commit()
        raise HTTPException(status_code=500, detail=f"Data ingestion failed: {str(e)}")

    return {
        "message": "File processed successfully",
        "file_id": file_data.file_id,
        "transactions_loaded": record_count
    }

@app.get("/summary/file/{file_id}", response_model=schemas.FileSummaryResponse)
def file_summary(file_id: str, db: Session = Depends(get_db)):
    """
    Get summary for a specific processed file.
    """
    file_log = db.query(models.FileLog).filter(models.FileLog.file_id == file_id).first()
    if not file_log:
        raise HTTPException(status_code=404, detail="File not found")

    # Query transactions for this file (requires file_id column in transactions)
    txns = db.query(models.Transaction).filter(models.Transaction.file_id == file_id).all()
    if not txns:
        # No transactions for this file (maybe file was empty or failed)
        return schemas.FileSummaryResponse(
            file_id=file_id,
            file_name=file_log.file_name,
            processed_at=file_log.processed_at,
            record_count=file_log.record_count,
            total_amount=0.0,
            average_amount=0.0,
            unique_customers=0,
            unique_merchants=0
        )

    total_amount = sum(t.amount for t in txns)
    avg_amount = total_amount / len(txns)

    # Unique customers via accounts
    unique_customers = db.query(models.Customer)\
        .join(models.Account)\
        .join(models.Transaction)\
        .filter(models.Transaction.file_id == file_id)\
        .distinct(models.Customer.customer_id)\
        .count()

    # Unique merchants
    unique_merchants = db.query(models.Merchant)\
        .join(models.Transaction)\
        .filter(models.Transaction.file_id == file_id)\
        .distinct(models.Merchant.merchant_id)\
        .count()

    return schemas.FileSummaryResponse(
        file_id=file_id,
        file_name=file_log.file_name,
        processed_at=file_log.processed_at,
        record_count=len(txns),
        total_amount=total_amount,
        average_amount=avg_amount,
        unique_customers=unique_customers,
        unique_merchants=unique_merchants
    )

@app.get("/summary/overall", response_model=schemas.OverallSummaryResponse)
def overall_summary(db: Session = Depends(get_db)):
    """
    Get overall summary across all processed files.
    """
    total_files = db.query(models.FileLog).count()
    total_txns = db.query(models.Transaction).count()

    if total_txns == 0:
        return schemas.OverallSummaryResponse(
            total_files_processed=total_files,
            total_transactions=0,
            total_amount=0.0,
            average_amount_per_transaction=0.0,
            unique_customers=0,
            unique_merchants=0,
            top_categories=[]
        )

    total_amount = db.query(func.sum(models.Transaction.amount)).scalar() or 0.0
    avg_amount = total_amount / total_txns

    unique_customers = db.query(models.Customer).count()
    unique_merchants = db.query(models.Merchant).count()

    # Top 5 categories by transaction count
    top_cats = db.query(
        models.Category.name,
        func.count(models.Transaction.transaction_id).label('count')
    ).join(models.Merchant, models.Merchant.category_id == models.Category.category_id)\
     .join(models.Transaction, models.Transaction.merchant_id == models.Merchant.merchant_id)\
     .group_by(models.Category.name)\
     .order_by(func.count(models.Transaction.transaction_id).desc())\
     .limit(5).all()

    top_categories = [{"category": cat, "count": cnt} for cat, cnt in top_cats]

    return schemas.OverallSummaryResponse(
        total_files_processed=total_files,
        total_transactions=total_txns,
        total_amount=total_amount,
        average_amount_per_transaction=avg_amount,
        unique_customers=unique_customers,
        unique_merchants=unique_merchants,
        top_categories=top_categories
    )