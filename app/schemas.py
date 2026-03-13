from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

# Category schema
class CategorySchema(BaseModel):
    category_id: str
    name: str

# Merchant schema
class MerchantSchema(BaseModel):
    merchant_id: str
    name: str
    category: CategorySchema

# Customer schema
class CustomerSchema(BaseModel):
    customer_id: str
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None

# Account schema
class AccountSchema(BaseModel):
    account_id: str
    account_number: str
    account_type: str
    balance: float
    customer: CustomerSchema

# Transaction schema (nested)
class TransactionSchema(BaseModel):
    transaction_id: str
    timestamp: datetime
    amount: float
    currency: str
    customer: CustomerSchema
    account: AccountSchema
    merchant: MerchantSchema

# File upload schema (root)
class FileUploadSchema(BaseModel):
    file_id: str
    generated_date: datetime
    transactions: List[TransactionSchema]

# Summary response schemas
class FileSummaryResponse(BaseModel):
    file_id: str
    file_name: str
    processed_at: datetime
    record_count: int
    total_amount: float
    average_amount: float
    unique_customers: int
    unique_merchants: int

class OverallSummaryResponse(BaseModel):
    total_files_processed: int
    total_transactions: int
    total_amount: float
    average_amount_per_transaction: float
    unique_customers: int
    unique_merchants: int
    top_categories: List[dict]  # [{"category": "Coffee Shop", "count": 10}]