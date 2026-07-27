import numpy as np
from typing import List
from models import Transaction, AnomalyReport
from config import Config

class AnomalyDetector:
    def __init__(self):
        self.threshold = Config.ANOMALY_THRESHOLD
    
    def detect(self, transactions: List[Transaction]) -> List[AnomalyReport]:
        """Находит аномальные транзакции"""
        anomalies = []
        expenses = [t for t in transactions if t.type == TransactionType.EXPENSE]
        
        if not expenses:
            return anomalies
        
        amounts = [t.amount for t in expenses]
        mean = np.mean(amounts)
        std = np.std(amounts)
        
        if std == 0:
            return anomalies
        
        for i, t in enumerate(expenses):
            z_score = (t.amount - mean) / std
            if abs(z_score) > self.threshold:
                anomalies.append(AnomalyReport(
                    transaction_id=i,
                    description=t.description,
                    amount=t.amount,
                    anomaly_score=round(abs(z_score), 2),
                    reason=f"Транзакция превышает среднее в {abs(z_score):.2f} раз"
                ))
        
        return anomalies