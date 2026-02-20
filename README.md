# SMD Reflow Plate Controller (x86 Prototype)

Este projeto implementa um controlador de temperatura PID para placas quentes de 150x300mm, focado em curvas de soldagem SMD.

## 🛠 Requisitos de Hardware
- **PC x86** (Windows/Linux/Mac).
- **Interface de I/O:** Arduino/ESP32 rodando firmware de ponte Serial-Modbus ou similar.
- **Sensor:** Termopar Tipo K com MAX6675.
- **Atuador:** Relé de Estado Sólido (SSR) de 25A+.

## 🚀 Como Executar
1. Certifique-se de ter o `uv` instalado.
2. Clone o repositório e instale as dependências:
   ```bash
   uv sync
