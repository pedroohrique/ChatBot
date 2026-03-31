from transitions import Machine

# Estados Permitidos da FSM conforme Arquitetura
STATES = [
    'START', 
    'MENU', 
    'SELECT_CATEGORY', 
    'SELECT_PRODUCT', 
    'SELECT_QUANTITY', 
    'ADD_MORE_ITEMS', 
    'ASK_ADDRESS', 
    'VALIDATE_DELIVERY_RADIUS', 
    'SELECT_PAYMENT', 
    'ORDER_SUMMARY', 
    'ORDER_CONFIRMATION', 
    'ORDER_COMPLETED', 
    'OUT_OF_RANGE', 
    'ERROR'
]

class ChatbotFSM(object):
    """
    Representa a sessão do usuário e o seu atual estado no chat.
    Em um cenário de produção em escala, o estado (self.state) é guardado no Redis
    sendo hidratado de volta para um objeto ChatbotFSM para avaliar transições.
    """
    def __init__(self, whatsapp_id: str, current_state='START'):
        self.whatsapp_id = whatsapp_id
        # Define the machine
        self.machine = Machine(model=self, states=STATES, initial=current_state)

        # Transições
        self.machine.add_transition(trigger='receive_hi', source='START', dest='MENU')
        self.machine.add_transition(trigger='choose_menu', source='MENU', dest='SELECT_CATEGORY', conditions='is_valid_choice')
        self.machine.add_transition(trigger='choose_category', source='SELECT_CATEGORY', dest='SELECT_PRODUCT')
        self.machine.add_transition(trigger='choose_product', source='SELECT_PRODUCT', dest='SELECT_QUANTITY')
        self.machine.add_transition(trigger='provide_amount', source='SELECT_QUANTITY', dest='ADD_MORE_ITEMS')
        
        # Rotas pós adição
        self.machine.add_transition(trigger='more_items', source='ADD_MORE_ITEMS', dest='SELECT_CATEGORY')
        self.machine.add_transition(trigger='finish_cart', source='ADD_MORE_ITEMS', dest='ASK_ADDRESS')
        
        # Etapa Crítica - Envio do Endereço -> Validação
        self.machine.add_transition(trigger='receive_address', source='ASK_ADDRESS', dest='VALIDATE_DELIVERY_RADIUS')
        
        # Validação Regras
        self.machine.add_transition(trigger='radius_valid', source='VALIDATE_DELIVERY_RADIUS', dest='SELECT_PAYMENT')
        self.machine.add_transition(trigger='radius_invalid', source='VALIDATE_DELIVERY_RADIUS', dest='OUT_OF_RANGE')
        self.machine.add_transition(trigger='end_chat_out_of_range', source='OUT_OF_RANGE', dest='START')
        
        # Finalização
        self.machine.add_transition(trigger='choose_payment', source='SELECT_PAYMENT', dest='ORDER_SUMMARY')
        self.machine.add_transition(trigger='view_summary', source='ORDER_SUMMARY', dest='ORDER_CONFIRMATION')
        self.machine.add_transition(trigger='confirm_order', source='ORDER_CONFIRMATION', dest='ORDER_COMPLETED')
        self.machine.add_transition(trigger='cancel_order', source='ORDER_CONFIRMATION', dest='START')
        self.machine.add_transition(trigger='finish_chat', source='ORDER_COMPLETED', dest='START')

    def is_valid_choice(self, user_input: str) -> bool:
        """Função validatória na máquina. Ex: garante que o user digitou 1, 2, ou 3."""
        return user_input.strip() in ["1", "2", "3"]

# Fake In-Memory Redis Mock para simulação local caso não hava redis
_SESSION_STORE = {}

def get_user_session(whatsapp_id: str) -> ChatbotFSM:
    if whatsapp_id not in _SESSION_STORE:
        _SESSION_STORE[whatsapp_id] = ChatbotFSM(whatsapp_id=whatsapp_id)
    return _SESSION_STORE[whatsapp_id]
