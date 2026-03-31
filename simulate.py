import asyncio
from app.bot.state_machine import get_user_session
from app.services.geocode_service import validate_delivery_radius

async def simulate_conversation():
    whatsapp_id = "5511999999999"
    # Recupera ou inicia FSM do usuario
    fsm = get_user_session(whatsapp_id)
    
    print(f"[Sistema] Novo cliente conectado: {whatsapp_id}")
    print(f"Estado Inicial: {fsm.state}\n")
    
    # Simula cliente dizendo "Oi"
    print("Cliente: Oi, queria pedir pão!")
    fsm.receive_hi()
    print(f"Estado Atual: {fsm.state} (O bot enviou o menu principal)\n")
    
    # Cliente escolhe Fazer Pedido
    print("Cliente: 1 (Fazer Pedido)")
    fsm.choose_menu(user_input="1")
    print(f"Estado Atual: {fsm.state} (O bot enviou categorias)\n")
    
    # Indo direto para pedir quantidade e fechar carrinho
    fsm.choose_category()
    fsm.choose_product()
    fsm.provide_amount()
    print("Cliente: Fecha o pedido pra mim.")
    fsm.finish_cart()
    print(f"Estado Atual: {fsm.state} (Aguardando endereço completo da casa do cliente)\n")
    
    # Cliente envia endereço (Válido para o teste)
    endereco_envio = "Avenida Paulista, 1000, Sao Paulo"
    print(f"Cliente: {endereco_envio}")
    
    # Transição para calcular raio
    fsm.receive_address()
    print(f"Estado Atual: {fsm.state} (Calculando regras de negócio...)")
    
    # Chama o serviço
    resultado = await validate_delivery_radius(endereco_envio)
    print(f"   Resultado do Google Maps/OSM: {resultado}")
    
    if resultado.get("success"):
        # Se for válido
        fsm.radius_valid()
        print(f"[SUCESSO] Endereço atende às regras! Estado foi para: {fsm.state}\n")
    else:
        fsm.radius_invalid()
        print(f"[ERRO] Endereço fora da área (ou erro). Estado foi para: {fsm.state}\n")
        fsm.end_chat_out_of_range()

if __name__ == "__main__":
    asyncio.run(simulate_conversation())
