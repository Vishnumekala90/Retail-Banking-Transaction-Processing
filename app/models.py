from sqlalchemy import Column, String, Numeric, ForeignKey, Integer, TIMESTAMP
from sqlalchemy.orm import relationship
from .database import Base
import datetime

class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(String(50), primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=True)
    phone = Column(String(20), nullable=True)

    accounts = relationship("Account", back_populates="customer")

class Account(Base):
    __tablename__ = "accounts"

    account_id = Column(String(50), primary_key=True, index=True)
    customer_id = Column(String(50), ForeignKey("customers.customer_id", ondelete="CASCADE"), nullable=False)
    account_number = Column(String(50), unique=True, nullable=False)
    account_type = Column(String(20), nullable=False)
    balance = Column(Numeric(15,2), nullable=False)

    customer = relationship("Customer", back_populates="accounts")
    transactions = relationship("Transaction", back_populates="account")

class Category(Base):
    __tablename__ = "categories"

    category_id = Column(String(50), primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)

    merchants = relationship("Merchant", back_populates="category")

class Merchant(Base):
    __tablename__ = "merchants"

    merchant_id = Column(String(50), primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    category_id = Column(String(50), ForeignKey("categories.category_id", ondelete="SET NULL"), nullable=True)

    category = relationship("Category", back_populates="merchants")
    transactions = relationship("Transaction", back_populates="merchant")

class Transaction(Base):
    __tablename__ = "transactions"

    transaction_id = Column(String(50), primary_key=True, index=True)
    file_id = Column(String(100), nullable=False, index=True)          # <-- added column
    account_id = Column(String(50), ForeignKey("accounts.account_id", ondelete="CASCADE"), nullable=False)
    merchant_id = Column(String(50), ForeignKey("merchants.merchant_id", ondelete="SET NULL"), nullable=False)
    timestamp = Column(TIMESTAMP(timezone=True), nullable=False)
    amount = Column(Numeric(15,2), nullable=False)
    currency = Column(String(3), nullable=False, default="USD")

    account = relationship("Account", back_populates="transactions")
    merchant = relationship("Merchant", back_populates="transactions")

class FileLog(Base):
    __tablename__ = "file_logs"

    file_id = Column(String(100), primary_key=True)
    file_name = Column(String(255), nullable=False)
    processed_at = Column(TIMESTAMP(timezone=True), default=datetime.datetime.utcnow)
    record_count = Column(Integer, nullable=False)
    status = Column(String(20), nullable=False)  # e.g., "success", "failed"