from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum

class TransactionType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"
    TRANSFER = "transfer"

class Transaction(BaseModel):
    date: datetime
    description: str
    amount: float
    type: TransactionType
    category: Optional[str] = None
    merchant: Optional[str] = None

class FinancialQuestion(BaseModel):
    query: str
    user_id: Optional[str] = "default"

class AnomalyReport(BaseModel):
    transaction_id: int
    description: str
    amount: float
    anomaly_score: float
    reason: str