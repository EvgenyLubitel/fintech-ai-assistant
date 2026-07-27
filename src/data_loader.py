import pandas as pd
import os
import random
from datetime import datetime, timedelta
from typing import List
from models import Transaction, TransactionType

class DataLoader:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
    
    def load_sample_data(self) -> List[Transaction]:
        """Генерирует пример данных за 90 дней"""
        transactions = []
        categories = ['food', 'transport', 'shopping', 'entertainment', 'bills', 'salary']
        merchants = ['Mcdonalds', 'Uber', 'Amazon', 'Netflix', 'Utility Co', 'Employer']
        
        start_date = datetime.now() - timedelta(days=90)
        
        for i in range(50):
            date = start_date + timedelta(days=random.randint(0, 90))
            amount = round(random.uniform(5, 500), 2)
            
            if random.random() < 0.2:
                trans_type = TransactionType.INCOME
                amount = round(random.uniform(1000, 5000), 2)
                merchant = 'Employer'
                category = 'salary'
            else:
                trans_type = TransactionType.EXPENSE
                merchant = random.choice(merchants)
                category = random.choice(categories)
            
            transactions.append(Transaction(
                date=date,
                description=f"Payment to {merchant}",
                amount=amount,
                type=trans_type,
                category=category,
                merchant=merchant
            ))
        
        return transactions
    
    def load_csv(self, file_path: str) -> List[Transaction]:
        """Загружает транзакции из CSV"""
        df = pd.read_csv(file_path)
        transactions = []
        
        for _, row in df.iterrows():
            trans_type = TransactionType.INCOME if row['amount'] > 0 else TransactionType.EXPENSE
            transactions.append(Transaction(
                date=pd.to_datetime(row['date']),
                description=row['description'],
                amount=abs(row['amount']),
                type=trans_type,
                category=row.get('category', 'unknown'),
                merchant=row.get('merchant', 'unknown')
            ))
        return transactions