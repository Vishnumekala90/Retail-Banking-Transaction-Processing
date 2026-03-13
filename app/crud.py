from sqlalchemy.orm import Session
from . import models, schemas
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

def get_or_create_category(db: Session, category_data: schemas.CategorySchema):
    category = db.query(models.Category).filter(models.Category.category_id == category_data.category_id).first()
    if not category:
        category = models.Category(
            category_id=category_data.category_id,
            name=category_data.name
        )
        db.add(category)
        db.flush()  # to assign ID if needed
    return category

def get_or_create_merchant(db: Session, merchant_data: schemas.MerchantSchema):
    # First ensure category exists
    category = get_or_create_category(db, merchant_data.category)
    merchant = db.query(models.Merchant).filter(models.Merchant.merchant_id == merchant_data.merchant_id).first()
    if not merchant:
        merchant = models.Merchant(
            merchant_id=merchant_data.merchant_id,
            name=merchant_data.name,
            category_id=category.category_id
        )
        db.add(merchant)
        db.flush()
    return merchant

def get_or_create_customer(db: Session, customer_data: schemas.CustomerSchema):
    customer = db.query(models.Customer).filter(models.Customer.customer_id == customer_data.customer_id).first()
    if not customer:
        customer = models.Customer(
            customer_id=customer_data.customer_id,
            name=customer_data.name,
            email=customer_data.email,
            phone=customer_data.phone
        )
        db.add(customer)
        db.flush()
    return customer

def get_or_create_account(db: Session, account_data: schemas.AccountSchema):
    # Ensure customer exists
    customer = get_or_create_customer(db, account_data.customer)
    account = db.query(models.Account).filter(models.Account.account_id == account_data.account_id).first()
    if not account:
        account = models.Account(
            account_id=account_data.account_id,
            customer_id=customer.customer_id,
            account_number=account_data.account_number,
            account_type=account_data.account_type,
            balance=account_data.balance
        )
        db.add(account)
        db.flush()
    return account

def create_transaction(db: Session, txn: schemas.TransactionSchema, file_id: str):
    # Ensure merchant exists
    merchant = get_or_create_merchant(db, txn.merchant)
    # Ensure account exists (and customer via account)
    account = get_or_create_account(db, txn.account)

    # Check if transaction already exists (optional)
    existing = db.query(models.Transaction).filter(models.Transaction.transaction_id == txn.transaction_id).first()
    if existing:
        logger.warning(f"Transaction {txn.transaction_id} already exists, skipping")
        return existing

    db_txn = models.Transaction(
        transaction_id=txn.transaction_id,
        file_id=file_id,                     # <-- ADDED: store the file_id
        account_id=account.account_id,
        merchant_id=merchant.merchant_id,
        timestamp=txn.timestamp,
        amount=txn.amount,
        currency=txn.currency
    )
    db.add(db_txn)
    return db_txn

def log_file_processing(db: Session, file_id: str, file_name: str, record_count: int, status: str):
    log = models.FileLog(
        file_id=file_id,
        file_name=file_name,
        record_count=record_count,
        status=status
    )
    db.add(log)
    return log