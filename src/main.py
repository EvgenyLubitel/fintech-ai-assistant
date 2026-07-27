from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import os
import sys

# Добавляем путь к папке src для корректных импортов
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_loader import DataLoader
from llm_agent import FinancialAgent
from anomaly_detector import AnomalyDetector
from models import FinancialQuestion

app = FastAPI(title="FinTech AI Assistant", description="Финансовый AI-ассистент")

# Подключаем статические файлы
app.mount("/static", StaticFiles(directory="static"), name="static")

# Инициализация
data_loader = DataLoader()
agent = FinancialAgent()
detector = AnomalyDetector()

# Загружаем пример данных
transactions = data_loader.load_sample_data()

@app.get("/")
async def root():
    return FileResponse("static/index.html")

@app.get("/api/analysis")
async def get_analysis():
    return agent.analyze_spending(transactions)

@app.post("/api/ask")
async def ask_question(question: FinancialQuestion):
    answer = agent.answer_question(question, transactions)
    return {"question": question.query, "answer": answer}

@app.get("/api/anomalies")
async def get_anomalies():
    return detector.detect(transactions)

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    file_path = f"data/{file.filename}"
    with open(file_path, "wb") as f:
        f.write(await file.read())
    
    if file.filename.endswith('.csv'):
        new_transactions = data_loader.load_csv(file_path)
        transactions.extend(new_transactions)
        return {"message": f"Загружено {len(new_transactions)} транзакций"}
    
    return {"error": "Поддерживаются только CSV файлы"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)