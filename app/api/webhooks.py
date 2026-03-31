import os
from fastapi import APIRouter, Request, BackgroundTasks, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.bot.state_machine import get_user_session

router = APIRouter()
VERIFY_TOKEN = os.getenv("WHATSAPP_VERIFY_TOKEN", "my_secure_token_123")

@router.get("/")
async def verify_webhook(request: Request):
    """
    Endpoint obrigatório para a Meta confirmar a assinatura do webhook
    """
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")

    if mode and token:
        if mode == "subscribe" and token == VERIFY_TOKEN:
            return int(challenge)
    
    return {"message": "Invalid Token", "status": 403}

@router.post("/")
async def receive_webhook(request: Request, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """
    Ponto de entrada onde chegam todas as mensagens dos clientes.
    Retornamos imediatamente 200 OK para a Meta e agendamos a task de resposta.
    """
    data = await request.json()
    
    # Valida estrutura do payload da cloud api da Meta
    if 'entry' in data:
        for entry in data['entry']:
            for change in entry.get('changes', []):
                value = change.get('value', {})
                messages = value.get('messages', [])
                
                for msg in messages:
                    whatsapp_id = msg['from']
                    user_text = msg.get('text', {}).get('body', '')

                    # Lançar como Job secundário para liberar o Request
                    background_tasks.add_task(process_message, whatsapp_id, user_text, db)
                    
    return {"status": "success"}

def process_message(whatsapp_id: str, text: str, db: Session):
    """
    Rotina enviada para background_tasks para injetar estado e enviar API.
    A máquina de estados seria chamada aqui.
    """
    session_fsm = get_user_session(whatsapp_id)
    current_state = session_fsm.state
    print(f"[{whatsapp_id}] Estado Atual: {current_state} | Mensagem recebida: {text}")

    # Exemplo simples de chamada da FSM
    if current_state == "START":
        try:
            session_fsm.receive_hi()
            # enviar_mensagem_whatsapp(whatsapp_id, "Olá! Bem-vindo à Padaria")
            print(f"[{whatsapp_id}] Novo Estado após HI: {session_fsm.state}")
        except Exception as e:
            pass
