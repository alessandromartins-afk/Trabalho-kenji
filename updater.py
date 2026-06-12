# updater.py
import requests
import os
import sys
import subprocess
import threading
from tkinter import messagebox

# =========================================================
# CONFIGURAÇÕES (Você vai alterar esses links depois)
# =========================================================
CURRENT_VERSION = "1.0.0"

# Link para um arquivo .txt que só tem o número da versão mais nova (ex: 1.0.1)
URL_VERSION = "https://seusite.com/versao.txt" 

# Link direto para baixar o novo .exe
URL_EXE = "https://seusite.com/miolo.exe" 
# =========================================================

def check_for_updates(root):
    """Verifica na internet se há uma versão nova sem travar a interface."""
    def task():
        try:
            # 1. Checa a versão na internet
            response = requests.get(URL_VERSION, timeout=5)
            latest_version = response.text.strip()
            
            # 2. Se for diferente da versão atual, pergunta se quer atualizar
            if latest_version != CURRENT_VERSION:
                msg = f"A versão {latest_version} está disponível!\n\nDeseja atualizar agora? O programa será reiniciado."
                # Usa 'after' para garantir que a janela de mensagem rode na thread principal da interface
                root.after(0, lambda: prompt_update(root, msg))
        except Exception:
            # Se não tiver internet ou o link cair, ignora em silêncio
            pass 

    # Roda a verificação em segundo plano
    threading.Thread(target=task, daemon=True).start()

def prompt_update(root, msg):
    if messagebox.askyesno("Atualização Disponível", msg, parent=root):
        perform_update(root)

def perform_update(root):
    try:
        # Pega o nome do arquivo executável atual
        current_exe_name = os.path.basename(sys.executable)
        
        # Trava de segurança: só atualiza se for um arquivo .exe
        if not current_exe_name.endswith('.exe'):
            messagebox.showinfo("Aviso", "A atualização só funciona depois que o código for compilado para .exe!")
            return

        messagebox.showinfo("Baixando...", "Baixando a nova versão. O sistema vai reiniciar em breve.", parent=root)

        # 1. Faz o download da versão nova e salva com nome temporário
        new_exe_name = "atualizacao_temporaria.exe"
        r = requests.get(URL_EXE, stream=True)
        with open(new_exe_name, 'wb') as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
        
        # 2. Cria o script mágico (.bat) que faz a troca com o app fechado
        bat_content = f"""@echo off
timeout /t 2 /nobreak > NUL
del "{current_exe_name}"
ren "{new_exe_name}" "{current_exe_name}"
start "" "{current_exe_name}"
del "%~f0"
"""
        with open("atualizador_invisivel.bat", "w") as f:
            f.write(bat_content)

        # 3. Roda o script em segundo plano
        subprocess.Popen("atualizador_invisivel.bat", shell=True)
        
        # 4. Fecha o aplicativo atual para o script fazer o trabalho
        root.destroy()
        sys.exit()

    except Exception as e:
        messagebox.showerror("Erro", f"Falha ao atualizar o sistema:\n{e}")