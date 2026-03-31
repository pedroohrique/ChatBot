from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.api import webhooks
from app.db.database import engine
from app.db import models

# Criar todas as tabelas no banco de dados
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Chatbot Padaria Pão Dourado",
    description="API para o Chatbot de Vendas no WhatsApp focado em entregas.",
    version="1.0.0"
)

# Registra a rota de webhook do WhatsApp
app.include_router(webhooks.router, prefix="/api/v1/webhooks")

@app.get("/")
def read_root():
    return {"message": "Chatbot Padaria Pão Dourado - API está rodando!"}
