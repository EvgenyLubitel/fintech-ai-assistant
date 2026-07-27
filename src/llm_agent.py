import json
from typing import List, Dict
from openai import OpenAI
from config import Config
from models import Transaction, FinancialQuestion, TransactionType

class FinancialAgent:
    def __init__(self):
        self.api_key = Config.AITUNNEL_API_KEY
        self.base_url = Config.AITUNNEL_BASE_URL
        self.model = Config.AI_MODEL
        
        if not self.api_key:
            print("⚠️ AITUNNEL_API_KEY не найден, работаем в демо-режиме")
            self.client = None
        else:
            self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)
    
    def analyze_spending(self, transactions: List[Transaction]) -> Dict:
        """Анализирует финансовые данные"""
        total_income = sum(t.amount for t in transactions if t.type == TransactionType.INCOME)
        total_expenses = sum(t.amount for t in transactions if t.type == TransactionType.EXPENSE)
        
        category_spending = {}
        for t in transactions:
            if t.type == TransactionType.EXPENSE:
                category = t.category or "other"
                category_spending[category] = category_spending.get(category, 0) + t.amount
        
        return {
            "total_income": round(total_income, 2),
            "total_expenses": round(total_expenses, 2),
            "balance": round(total_income - total_expenses, 2),
            "category_spending": dict(sorted(category_spending.items(), key=lambda x: x[1], reverse=True)),
            "transaction_count": len(transactions),
            "savings_rate": round((total_income - total_expenses) / total_income * 100 if total_income > 0 else 0, 2)
        }
    
    def answer_question(self, question: FinancialQuestion, transactions: List[Transaction]) -> str:
        """Отвечает на вопрос, используя AI или демо-режим"""
        analysis = self.analyze_spending(transactions)
        context = self._format_context(analysis)
        
        if self.client:
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "Ты — финансовый ассистент. Отвечай кратко, чётко, с цифрами."},
                        {"role": "user", "content": f"Контекст:\n{context}\n\nВопрос: {question.query}"}
                    ],
                    temperature=0.7,
                    max_tokens=300
                )
                return response.choices[0].message.content
            except Exception as e:
                print(f"AI ошибка: {e}")
                return self._demo_answer(question.query, analysis)
        
        return self._demo_answer(question.query, analysis)
    
    def _format_context(self, analysis: Dict) -> str:
        context = f"""
        Доход: {analysis['total_income']:.2f} ₽
        Расходы: {analysis['total_expenses']:.2f} ₽
        Баланс: {analysis['balance']:.2f} ₽
        Категории трат:
        """
        for cat, amount in analysis['category_spending'].items():
            context += f"\n  - {cat}: {amount:.2f} ₽"
        return context
    
    def _demo_answer(self, query: str, analysis: Dict) -> str:
        query_lower = query.lower()
        
        if "траты" in query_lower or "расход" in query_lower:
            return f"📊 Общие расходы: {analysis['total_expenses']:.2f} ₽. Основные категории: {', '.join(list(analysis['category_spending'].keys())[:3])}."
        if "доход" in query_lower:
            return f"💰 Ваш доход: {analysis['total_income']:.2f} ₽."
        if "баланс" in query_lower:
            return f"💳 Баланс: {analysis['balance']:.2f} ₽."
        if "совет" in query_lower or "экономи" in query_lower:
            top_cat = list(analysis['category_spending'].keys())[0] if analysis['category_spending'] else "другое"
            return f"💡 Совет: Попробуйте сократить траты в категории '{top_cat}'. Ваша норма сбережений: {analysis['savings_rate']:.2f}%."
        if "еда" in query_lower or "food" in query_lower:
            food_spent = analysis['category_spending'].get('food', 0)
            return f"🍕 Траты на еду: {food_spent:.2f} ₽."
        return f"📈 Доход: {analysis['total_income']:.2f} ₽, Расходы: {analysis['total_expenses']:.2f} ₽, Баланс: {analysis['balance']:.2f} ₽."