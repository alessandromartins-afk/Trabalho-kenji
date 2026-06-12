# storage.py
import json
import os

FILE_NAME = "dados_miolo.json"

def save_data(menu, history, mesas):
    """Transforma os dados do sistema em JSON e salva no arquivo."""
    # Converte as mesas para um formato de dicionário que o JSON entende
    mesas_data = [m.to_dict() for m in mesas]
    
    data = {
        "menu": menu,
        "history": history,
        "mesas": mesas_data
    }
    
    # Salva garantindo que a acentuação em português (ç, ã) fique correta
    with open(FILE_NAME, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def load_data():
    """Lê o arquivo JSON e devolve os dados para o sistema."""
    if not os.path.exists(FILE_NAME):
        return None # Retorna vazio se for a primeira vez abrindo o app
    
    try:
        with open(FILE_NAME, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None