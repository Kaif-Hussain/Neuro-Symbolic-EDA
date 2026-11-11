# backend/config.py
from sympy import symbols
from pydantic import BaseModel

# SymPy global logic symbols (A: MSB, B: Mid, C: LSB)
A_sym, B_sym, C_sym = symbols('A B C')

# Virtual Hardware IC 74151 & 7447 State
VIRTUAL_HW = {
    "mux_bits": [0, 0, 0, 1, 0, 1, 1, 1],  # Default: 3-Bit Majority Voter / Full Adder Carry
    "switches": [0, 0, 0],                 # [A, B, C]
    "last_prompt": "Default: 3-Bit Majority Voter / Full Adder Carry-Out",
    "reasoning": "Outputs 1 when two or more inputs are HIGH (m3, m5, m6, m7).",
    "engine_used": "System Boot Default"
}

class PromptReq(BaseModel):
    prompt: str

class SwitchReq(BaseModel):
    switches: list[int]

