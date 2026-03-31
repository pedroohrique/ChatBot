import math
import httpx

# Coordenadas fixas da Padaria (Exemplo: Centro de São Paulo)
PADARIA_LAT = -23.550520
PADARIA_LON = -46.633308
RAIO_MAXIMO_KM = 5.0

def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calcula a distância em quilômetros entre dois pontos geográficos
    utilizando a fórmula de Haversine.
    """
    R = 6371.0 # Raio da Terra em km

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = math.sin(delta_phi / 2.0) ** 2 + \
        math.cos(phi1) * math.cos(phi2) * \
        math.sin(delta_lambda / 2.0) ** 2
    
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    return R * c

async def get_coordinates_from_address(address: str):
    """
    Simula uma chamada à API de Geocoding (ex: Google Maps ou Nominatim OSM).
    Para produção, substitua pela chamada real.
    """
    # Exemplo simples com Nominatim (OpenStreetMap)
    # Cuidado com rate limits em produção (1 req/s)
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": address,
        "format": "json",
        "limit": 1
    }
    headers = {
        "User-Agent": "PadariaChatbot/1.0"
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, params=params, headers=headers)
            if response.status_code == 200:
                data = response.json()
                if len(data) > 0:
                    return {
                        "lat": float(data[0]["lat"]),
                        "lon": float(data[0]["lon"]),
                        "display_name": data[0]["display_name"]
                    }
        except Exception as e:
            print(f"Erro na geocoding API: {e}")
            
    # Retorna None se não encontrar
    return None

async def validate_delivery_radius(address: str) -> dict:
    """
    Converte o endereço para coordenadas, calcula a distância e valida o raio.
    Atende OBRIGATORIAMENTE à regra de negócio de Delivery de Raio Máximo.
    """
    coords = await get_coordinates_from_address(address)
    
    if not coords:
        return {"success": False, "reason": "Endereço não encontrado. Por favor, seja mais específico.", "distance": 0}
        
    distance = haversine_distance(PADARIA_LAT, PADARIA_LON, coords["lat"], coords["lon"])
    
    if distance <= RAIO_MAXIMO_KM:
        return {
            "success": True, 
            "distance": round(distance, 2), 
            "lat": coords["lat"], 
            "lon": coords["lon"],
            "address_found": coords["display_name"]
        }
    else:
        return {
            "success": False, 
            "reason": f"Sua localização está a {round(distance, 2)}km de distância. O raio máximo de entrega é {RAIO_MAXIMO_KM}km.",
            "distance": round(distance, 2)
        }
