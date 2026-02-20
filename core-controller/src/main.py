import socket
import time
import json
from simple_pid import PID

# Configuração de Comunicação
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(('127.0.0.1', 65432))
server.listen(1)
server.setblocking(False)

pid = PID(2.8, 0.1, 10.0, setpoint=0)
pid.output_limits = (0, 100)

# Estado do Sistema
temp_atual = 25.0
active_control = False
current_profile = [] # Lista de dicionários: {"temp": 150, "time": 60}
start_time = 0
phase_index = 0

def update_simulation(pwr):
    global temp_atual
    temp_atual += (0.7 * (pwr / 100)) - ((temp_atual - 25) * 0.015)

def run_sequencer():
    global active_control, phase_index, start_time
    if not active_control or not current_profile:
        return

    elapsed = time.time() - start_time
    # Verifica se a fase atual expirou
    if elapsed > current_profile[phase_index]["time"]:
        phase_index += 1
        start_time = time.time() # Reseta o relógio para a próxima fase
        
        if phase_index >= len(current_profile):
            print("[LOG] Perfil finalizado.")
            active_control = False
            pid.setpoint = 0
        else:
            pid.setpoint = current_profile[phase_index]["temp"]

print("[*] Core com Sequenciador de Perfil pronto.")

while True:
    pwr = pid(temp_atual) if active_control else 0
    update_simulation(pwr)
    run_sequencer()

    try:
        conn, _ = server.accept()
        data = conn.recv(2048).decode()
        if data == "GET_STATUS":
            # Status: Temp|Pwr|Setpoint|Fase_Index|Ativo
            resp = f"{temp_atual:.2f}|{pwr:.1f}|{pid.setpoint}|{phase_index}|{int(active_control)}"
            conn.sendall(resp.encode())
        
        elif data.startswith("LOAD_PROFILE:"):
            # Recebe o JSON do perfil da UI
            profile_json = data.split(":", 1)[1]
            current_profile = json.loads(profile_json)
            print(f"[LOG] Perfil carregado: {len(current_profile)} fases")

        elif data == "CMD:START":
            if current_profile:
                active_control = True
                phase_index = 0
                start_time = time.time()
                pid.setpoint = current_profile[0]["temp"]

        elif data == "CMD:STOP":
            active_control = False
            pid.setpoint = 0
            
        conn.close()
    except: pass
    time.sleep(0.1)
