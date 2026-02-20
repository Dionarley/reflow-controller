import subprocess
import sys
import time
import os
from pathlib import Path

def start_services():
    root_path = Path(__file__).parent
    core_path = root_path / "core-controller"
    ui_path = root_path / "dashboard-ui"

    print("--- Sistema de Reflow: Iniciando Orquestração ---")

    # 1. Inicia o Core Controller (Backend)
    # Usamos stdout/stderr para monitorar logs do controlador
    print(f"[*] Iniciando Core em {core_path}...")
    core_proc = subprocess.Popen(
        ["uv", "run", "python", "src/main.py"],
        cwd=core_path,
        # shell=True # Necessário em alguns ambientes Windows
    )

    # Pequeno delay para o Socket do Core abrir antes da UI tentar conectar
    time.sleep(2)

    # 2. Inicia o Dashboard (Frontend)
    print(f"[*] Iniciando UI em {ui_path}...")
    ui_proc = subprocess.Popen(
        ["uv", "run", "python", "src/gui.py"],
        cwd=ui_path
    )

    print("--- Sistema Operacional. Pressione Ctrl+C para encerrar tudo. ---")

    try:
        # Mantém o script pai rodando enquanto os filhos estiverem vivos
        while True:
            if core_proc.poll() is not None:
                print("[!] Erro: Core Controller parou inesperadamente.")
                break
            if ui_proc.poll() is not None:
                print("[*] UI fechada pelo usuário.")
                break
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[!] Encerrando sistema de segurança...")
    finally:
        # Finalização de Engenharia: Garante que nenhum processo vire "zumbi"
        ui_proc.terminate()
        core_proc.terminate()
        print("[*] Todos os processos encerrados.")

if __name__ == "__main__":
    start_services()
