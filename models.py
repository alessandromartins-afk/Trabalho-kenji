# models.py
import uuid
from datetime import datetime

class Mesa:
    def __init__(self, mesa_id, nome=None):
        self.id = mesa_id
        self.nome = nome
        self.vendas = []
        self.total = 0.0

    def label_text(self):
        if self.nome:
            short = self.nome if len(self.nome) <= 12 else self.nome[:11] + "…"
            return f"{self.id} {short}"
        return f"Mesa {self.id}"

    def add_sale(self, name, price):
        venda_id = str(uuid.uuid4())
        now = datetime.now()
        
        entry = {
            "id": venda_id,
            "time": now.strftime("%d/%m/%Y %H:%M:%S"),
            "name": name,
            "price": price,
            "table_id": self.id - 1,
            "table_label": f"Mesa {self.id}" + (f" - {self.nome}" if self.nome else "")
        }
        
        self.vendas.append(entry)
        self.total += price
        return entry

    def remove_sale(self, venda_id):
        for i, v in enumerate(self.vendas):
            if v["id"] == venda_id:
                self.total -= v["price"]
                return self.vendas.pop(i)
        return None

    def clear_sales(self):
        self.vendas.clear()
        self.total = 0.0

    def set_name(self, nome):
        self.nome = nome

    def clear_name(self):
        self.nome = None

    # === NOVAS FUNÇÕES PARA O JSON ===
    def to_dict(self):
        """Converte a mesa para dicionário (prepara para salvar)"""
        return {
            "id": self.id,
            "nome": self.nome,
            "vendas": self.vendas,
            "total": self.total
        }

    @classmethod
    def from_dict(cls, data):
        """Reconstrói a mesa a partir do dicionário (ao carregar o app)"""
        mesa = cls(data["id"], data.get("nome"))
        mesa.vendas = data.get("vendas", [])
        mesa.total = data.get("total", 0.0)
        return mesa