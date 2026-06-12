# utils.py
import locale

# Tenta ajustar locale para formatação de moeda local do sistema
try:
    locale.setlocale(locale.LC_ALL, '')
except Exception:
    pass

def format_currency(value):
    """
    Formata um valor float para o padrão de moeda brasileiro (R$).
    """
    try:
        return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except Exception:
        return f"R$ {value:.2f}"