# Neuro-Symbolic EDA (Silicon-Copilot)

> **Neuro-Symbolic LLM-to-Hardware Virtual Lab & Wi-Fi Edge Bridge**
> A compiler that translates unstructured natural language specifications into dynamically reconfigurable digital hardware logic (IC 74151 8:1 MUX & IC 7447 Display).

---

## 🚀 Features

- **Neuro-Symbolic Logic Compiler**:
  - **Tier-1**: Symbolic Boolean algebra engine (SymPy), arithmetic logic, and number theory comparators.
  - **Tier-2**: Fine-tuned 7B LLM (`silicon-copilot:latest`) with SymPy mathematical truth table evaluation.
- **Modern Virtual Lab UI**:
  - **Tab 1: AI Lab & K-Map**: Interactive Karnaugh Map, truth table generator, and step-by-step reasoning decomposition.
  - **Tab 2: Live HW Test LEDs**: Breadboard simulation with switches A/B/C, IC 7447 7-Segment display, and real-time glowing output indicator.
  - **Tab 3: ESP32 .ino Hub**: Production-ready C++ firmware for live over-the-air Wi-Fi hardware sync with physical IC 74151 breadboards.
- **Fine-Tuning Pipeline**:
  - Synthetic dataset generation (`1_generate_dataset.py`) covering arithmetic circuits, number theory, edge cases, and 25 real-world cyber-physical story scenarios.
  - Efficient 4-bit LoRA fine-tuning script (`2_finetune_llm.py`) with Unsloth and GGUF quantization for local edge inference.

---

## 📁 Repository Structure

```
Prompt_To_Silicon/
├── backend/
│   ├── __init__.py
│   ├── config.py              # Logic symbols (A, B, C), VIRTUAL_HW state & schemas
│   ├── logic_engine.py        # Exact Boolean logic, Quine-McCluskey, SymPy & Ollama compiler
│   └── routes.py              # REST API (/compile, /api/state, /api/get-logic, /api/switch)
├── frontend/
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css      # Glassmorphism, neon glows, chip animations & scrollbars
│   │   └── js/
│   │       ├── api.js         # Backend REST API client
│   │       ├── kmap.js        # K-Map matrix & truth table visualizer
│   │       ├── testing.js     # Switch toggles, 7-segment display & LED state controller
│   │       └── main.js        # App controller, presets, compile orchestration & ESP32 export
│   └── templates/
│       └── index.html         # Single-page virtual lab interface
├── 1_generate_dataset.py      # Dataset generator (1,000+ verified logic samples)
├── 2_finetune_llm.py          # Unsloth QLoRA fine-tuning script
├── dataset.jsonl              # Mathematically verified training dataset
├── Modelfile                  # Ollama GGUF packaging configuration
├── requirements.txt           # Python dependencies
├── app.py                     # FastAPI entry point
└── README.md
```

---

## 🛠️ Quick Start

### 1. Installation
```bash
git clone https://github.com/Kaif-Hussain/Neuro-Symbolic-EDA.git
cd Neuro-Symbolic-EDA

python -m venv venv
venv\Scripts\activate   # On Windows
pip install -r requirements.txt
```

### 2. Start Local Ollama Model
```bash
ollama create silicon-copilot -f Modelfile
```

### 3. Launch the Virtual Lab
```bash
python app.py
```
Open **[http://127.0.0.1:5000](http://127.0.0.1:5000)** in your browser.

---

## 🔌 ESP32 Edge Deployment

1. Open `frontend/templates/index.html` (Tab 3: ESP32 Hub) or copy the `.ino` firmware.
2. Update your local Wi-Fi SSID, password, and workstation IP address.
3. Flash to an ESP32 connected to an IC 74151 8:1 Multiplexer.
4. When logic is compiled in the web interface, the ESP32 automatically syncs the truth table via Wi-Fi polling without reflashing.

---

## 📄 License
MIT License

