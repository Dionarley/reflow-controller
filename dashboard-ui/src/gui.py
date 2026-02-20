import tkinter as tk
from tkinter import ttk, filedialog
import socket, json
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

class ReflowMasterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Industrial Reflow Controller x86")
        self.root.geometry("1200x700")
        
        # Estrutura padrão de perfil (Lead-Free)
        self.profile = [
            {"name": "Preheat", "temp": 150, "time": 90},
            {"name": "Soak", "temp": 180, "time": 60},
            {"name": "Reflow", "temp": 235, "time": 40},
            {"name": "Cooling", "temp": 50, "time": 60}
        ]
        
        self.history_temp = []
        self.setup_ui()
        self.update_loop()

    def send_cmd(self, msg):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(0.2); s.connect(('127.0.0.1', 65432))
                s.sendall(msg.encode())
                return s.recv(1024).decode()
        except: return None

    def setup_ui(self):
        # --- PAINEL ESQUERDA: EDITOR DE PERFIL ---
        editor = ttk.LabelFrame(self.root, text=" Editor de Perfil (Ramp-Soak) ", padding=10)
        editor.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        self.tree = ttk.Treeview(editor, columns=("temp", "time"), show="headings", height=8)
        self.tree.heading("temp", text="Temp (°C)")
        self.tree.heading("time", text="Tempo (s)")
        self.tree.column("temp", width=80); self.tree.column("time", width=80)
        self.tree.pack()
        self.refresh_tree()

        # Inputs para editar fases
        edit_f = ttk.Frame(editor)
        edit_f.pack(pady=10)
        self.ent_t = ttk.Entry(edit_f, width=8); self.ent_t.pack(side=tk.LEFT, padx=2)
        self.ent_s = ttk.Entry(edit_f, width=8); self.ent_s.pack(side=tk.LEFT, padx=2)
        
        ttk.Button(editor, text="Adicionar/Atualizar Fase", command=self.add_phase).pack(fill=tk.X)
        ttk.Button(editor, text="Limpar Perfil", command=self.clear_profile).pack(fill=tk.X, pady=2)

        ttk.Separator(editor).pack(fill=tk.X, pady=10)
        
        ttk.Button(editor, text="💾 Salvar Perfil", command=self.save_to_file).pack(fill=tk.X)
        ttk.Button(editor, text="📂 Abrir Perfil", command=self.load_from_file).pack(fill=tk.X)
        ttk.Button(editor, text="📤 Enviar ao Controlador", command=self.upload_profile).pack(fill=tk.X, pady=5)

        ttk.Separator(editor).pack(fill=tk.X, pady=10)
        
        self.btn_start = tk.Button(editor, text="START PROFILE", bg="green", fg="white", font=("Arial", 12, "bold"), command=lambda: self.send_cmd("CMD:START"))
        self.btn_start.pack(fill=tk.X, pady=5)
        tk.Button(editor, text="STOP", bg="red", fg="white", command=lambda: self.send_cmd("CMD:STOP")).pack(fill=tk.X)

        # --- PAINEL DIREITA: MONITORAMENTO ---
        mon = ttk.Frame(self.root)
        mon.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.lbl_big_temp = tk.Label(mon, text="25.0°C", font=("Impact", 60))
        self.lbl_big_temp.pack()
        
        self.fig = Figure(figsize=(6,4), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=mon)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def refresh_tree(self):
        for i in self.tree.get_children(): self.tree.delete(i)
        for p in self.profile: self.tree.insert("", "end", values=(p['temp'], p['time']))

    def add_phase(self):
        self.profile.append({"temp": int(self.ent_t.get()), "time": int(self.ent_s.get())})
        self.refresh_tree()

    def clear_profile(self):
        self.profile = []; self.refresh_tree()

    def save_to_file(self):
        path = filedialog.asksaveasfilename(defaultextension=".json")
        if path:
            with open(path, 'w') as f: json.dump(self.profile, f)

    def load_from_file(self):
        path = filedialog.askopenfilename()
        if path:
            with open(path, 'r') as f: self.profile = json.load(f)
            self.refresh_tree()

    def upload_profile(self):
        self.send_cmd(f"LOAD_PROFILE:{json.dumps(self.profile)}")

    def update_loop(self):
        data = self.send_cmd("GET_STATUS")
        if data:
            temp, pwr, setp, phase, active = data.split('|')
            self.lbl_big_temp.config(text=f"{temp}°C")
            
            # Atualiza Gráfico
            self.history_temp.append(float(temp))
            if len(self.history_temp) > 200: self.history_temp.pop(0)
            self.ax.clear()
            self.ax.plot(self.history_temp, 'g-', label="Temp Real")
            self.ax.axhline(y=float(setp), color='r', linestyle='--', label="Target")
            self.ax.set_ylim(0, 300)
            self.ax.legend()
            self.canvas.draw()
        
        self.root.after(500, self.update_loop)

if __name__ == "__main__":
    root = tk.Tk()
    app = ReflowMasterGUI(root)
    root.mainloop()
