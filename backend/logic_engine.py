# backend/logic_engine.py
import os
import re
import json
import requests
from sympy.logic import SOPform, POSform
from sympy.logic.boolalg import And, Or, Not, Xor
from sympy.parsing.sympy_parser import parse_expr
from backend.config import A_sym, B_sym, C_sym

def compute_kmap_and_boolean(bits):
    minterms = [i for i, b in enumerate(bits) if b == 1]
    maxterms = [i for i, b in enumerate(bits) if b == 0]
    
    if not minterms:
        sop, pos = "0 (Always LOW)", "0"
    elif len(minterms) == 8:
        sop, pos = "1 (Always HIGH)", "1"
    else:
        mt_tuples = [[(i >> 2) & 1, (i >> 1) & 1, i & 1] for i in minterms]
        sop = str(SOPform([A_sym, B_sym, C_sym], mt_tuples)).replace("&", " · ").replace("|", " + ").replace("~", "!")
        pos = str(POSform([A_sym, B_sym, C_sym], mt_tuples)).replace("&", " · ").replace("|", " + ").replace("~", "!")
    
    return {
        "minterms": minterms,                                                     # List[int] e.g. [1, 3, 4, 5, 7]
        "minterms_str": f"∑m({', '.join(map(str, minterms))})" if minterms else "∑m(∅)",
        "maxterms": maxterms,
        "maxterms_str": f"∏M({', '.join(map(str, maxterms))})" if maxterms else "∏M(∅)",
        "sop": sop,
        "pos": pos
    }

def parse_natural_boolean(text):
    s = text.strip()
    has_bool = bool(re.search(r'\b(AND|OR|NOT|XOR|NAND|NOR)\b|[&|~^!+·\']', s, re.IGNORECASE))
    has_vars = bool(re.search(r'\b[A-C]\b', s, re.IGNORECASE))
    if not (has_bool and has_vars):
        return None
        
    cleaned = s
    cleaned = re.sub(r'(?i)\b[Ff]\s*(\([A-C,\s]+\))?\s*=\s*', '', cleaned)
    cleaned = re.sub(r'(?i)^.*?(?:active|high|1|true)\s+(?:if|when|where)\s+', '', cleaned)
    cleaned = re.sub(r'(?i)^(?:activate(?:\s+the)?(?:\s+output)?(?:\s+(?:when|if))?|output\s+(?:is\s+)?(?:active|high|1|true)(?:\s+(?:when|if))?|implement(?:\s+logic)?(?:\s+(?:function|for|where))?|design(?:\s+circuit)?(?:\s+for)?|synthesize(?:\s+ic\s*74151)?(?:\s+lut\s+for:?)?|trigger(?:\s+when)?|turn\s+on(?:\s+when)?|high\s+if|output\s+1\s+when)\s*', '', cleaned)
    cleaned = re.sub(r'(?i)\bis (?:true|active|high|1)\b', '', cleaned)
    cleaned = re.sub(r'(?i)\bif\b', '', cleaned)
    cleaned = cleaned.replace(',', ' ')
    
    # Replace primes: A' -> Not(A)
    cleaned = re.sub(r'([A-Ca-c])[\'’]', r' Not(\1) ', cleaned)
    
    # Standardize operators
    cleaned = re.sub(r'(?i)\bxor\b', ' ^ ', cleaned)
    cleaned = re.sub(r'(?i)\band\b', ' & ', cleaned)
    cleaned = re.sub(r'(?i)\bor\b', ' | ', cleaned)
    cleaned = re.sub(r'(?i)\bnot\b', ' ~ ', cleaned)
    cleaned = cleaned.replace('!', ' ~ ')
    cleaned = cleaned.replace('·', ' & ')
    cleaned = cleaned.replace('+', ' | ')
    
    # Standardize variable case to uppercase
    for ch in ['a', 'b', 'c']:
        cleaned = re.sub(rf'\b{ch}\b', ch.upper(), cleaned)
    
    # Insert & between adjacent tokens
    for _ in range(3):
        cleaned = re.sub(r'([A-C\)])\s*([~A-C\(])', r'\1 & \2', cleaned)
        cleaned = re.sub(r'([A-C])\s*Not\(', r'\1 & Not(', cleaned)
        cleaned = re.sub(r'\)\s*([A-C])', r') & \1', cleaned)
    
    local_dict = {'A': A_sym, 'B': B_sym, 'C': C_sym, 'Not': Not, 'And': And, 'Or': Or, 'Xor': Xor}
    try:
        expr = parse_expr(cleaned, local_dict=local_dict)
        bits = []
        state_breakdown = []
        for i in range(8):
            a, b, c = (i >> 2) & 1, (i >> 1) & 1, i & 1
            val = int(bool(expr.subs({A_sym: bool(a), B_sym: bool(b), C_sym: bool(c)})))
            bits.append(val)
            state_breakdown.append(f"m{i}({a}{b}{c})={val}")
        
        minterms = [i for i, v in enumerate(bits) if v == 1]
        reasoning = (
            f"1. Parsed Boolean Expression: {expr}\n"
            f"2. Truth Table Evaluation (A=MSB, B=Mid, C=LSB): {', '.join(state_breakdown)}\n"
            f"3. Active Minterms: ∑m({', '.join(map(str, minterms)) if minterms else '∅'})."
        )
        return bits, reasoning, "Tier-1: Symbolic Logic Engine"
    except Exception:
        return None

def solve_prompt_with_ai(prompt_text):
    p_clean = prompt_text.strip()
    
    # Tier 1A: Direct Minterm / Bitstream parsing
    m_match = re.search(r'm\s*\(\s*([0-7,\s]+)\s*\)', p_clean, re.IGNORECASE)
    if m_match:
        nums = [int(x.strip()) for x in m_match.group(1).split(",") if x.strip().isdigit()]
        bits = [1 if i in nums else 0 for i in range(8)]
        return bits, f"Direct Minterm extraction: active states {nums}.", "Tier-1: Minterm Parser"

    b_match = re.search(r'\b([01]{8})\b', p_clean)
    if b_match:
        bits = [int(ch) for ch in b_match.group(1)]
        return bits, "Direct 8-bit LUT bitstream loaded.", "Tier-1: Bitstream Parser"

    # Tier 1B: Exact Symbolic Boolean Parser
    parsed_bool = parse_natural_boolean(p_clean)
    if parsed_bool:
        return parsed_bool

    # Tier 1C: Number Theory & Standard Digital Arithmetic
    pl = p_clean.lower()
    if "prime" in pl:
        bits = [0, 0, 1, 1, 0, 1, 0, 1]
        reasoning = "Prime numbers in 3-bit binary range (0 to 7) are 2 (010), 3 (011), 5 (101), and 7 (111). Active minterms: m2, m3, m5, m7."
        return bits, reasoning, "Tier-1: Number Theory Engine"
        
    if "even number" in pl:
        bits = [1, 0, 1, 0, 1, 0, 1, 0]
        reasoning = "Even numbers in 3-bit range (0 to 7) are 0 (000), 2 (010), 4 (100), and 6 (110). Active minterms: m0, m2, m4, m6."
        return bits, reasoning, "Tier-1: Number Theory Engine"

    if "odd number" in pl:
        bits = [0, 1, 0, 1, 0, 1, 0, 1]
        reasoning = "Odd numbers in 3-bit range (0 to 7) are 1 (001), 3 (011), 5 (101), and 7 (111). Active minterms: m1, m3, m5, m7."
        return bits, reasoning, "Tier-1: Number Theory Engine"

    # Full Subtractor / Half Subtractor
    if "subtractor" in pl:
        if "borrow" in pl or "bout" in pl:
            bits = [0, 1, 1, 1, 0, 0, 0, 1]
            reasoning = "Full Subtractor Borrow-Out (Bout): (~A & B) | (~A & C) | (B & C). Active minterms: m1, m2, m3, m7."
            return bits, reasoning, "Tier-1: Arithmetic Logic"
        else:
            # Default to primary Difference output (D = A ⊕ B ⊕ Bin)
            bits = [0, 1, 1, 0, 1, 0, 0, 1]
            reasoning = "Full Subtractor Difference (D): A ⊕ B ⊕ Bin (Odd Parity). Active minterms: m1, m2, m4, m7. (Note: To synthesize Borrow-Out, use 'Full Subtractor Borrow')."
            return bits, reasoning, "Tier-1: Arithmetic Logic"

    # Full Adder / Half Adder
    if "full adder" in pl:
        if "carry" in pl or "cout" in pl or "majority" in pl:
            bits = [0, 0, 0, 1, 0, 1, 1, 1]
            reasoning = "Full Adder Carry-Out (Cout): (A & B) | (B & C) | (A & C) (Majority Voter). Active minterms: m3, m5, m6, m7."
            return bits, reasoning, "Tier-1: Arithmetic Logic"
        else:
            # Default to primary Sum output (S = A ⊕ B ⊕ Cin)
            bits = [0, 1, 1, 0, 1, 0, 0, 1]
            reasoning = "Full Adder Sum (S): A ⊕ B ⊕ Cin (Odd Parity). Active minterms: m1, m2, m4, m7. (Note: To synthesize Carry-Out, use 'Full Adder Carry')."
            return bits, reasoning, "Tier-1: Arithmetic Logic"

    if "half subtractor" in pl:
        if "borrow" in pl:
            bits = [0, 0, 1, 1, 0, 0, 0, 0]
            reasoning = "Half Subtractor Borrow: ~A & B. Active minterms: m2, m3."
            return bits, reasoning, "Tier-1: Arithmetic Logic"
        else:
            bits = [0, 0, 1, 1, 1, 1, 0, 0]
            reasoning = "Half Subtractor Difference: A ⊕ B. Active minterms: m2, m3, m4, m5."
            return bits, reasoning, "Tier-1: Arithmetic Logic"

    if "half adder" in pl:
        if "carry" in pl:
            bits = [0, 0, 0, 0, 0, 0, 1, 1]
            reasoning = "Half Adder Carry: A & B. Active minterms: m6, m7."
            return bits, reasoning, "Tier-1: Arithmetic Logic"
        else:
            bits = [0, 0, 1, 1, 1, 1, 0, 0]
            reasoning = "Half Adder Sum: A ⊕ B. Active minterms: m2, m3, m4, m5."
            return bits, reasoning, "Tier-1: Arithmetic Logic"

    if "odd parity" in pl:
        bits = [0, 1, 1, 0, 1, 0, 0, 1]
        reasoning = "Odd Parity Checker/Generator: A ⊕ B ⊕ C. Outputs 1 when 1 or 3 inputs are HIGH. Active minterms: m1, m2, m4, m7."
        return bits, reasoning, "Tier-1: Arithmetic Logic"

    if "even parity" in pl:
        bits = [1, 0, 0, 1, 0, 1, 1, 0]
        reasoning = "Even Parity Checker/Generator: ~(A ⊕ B ⊕ C). Active minterms: m0, m3, m5, m6."
        return bits, reasoning, "Tier-1: Arithmetic Logic"

    if "carry" in pl or "majority" in pl or "at least two" in pl:
        bits = [0, 0, 0, 1, 0, 1, 1, 1]
        reasoning = "Majority Voter / Carry-Out: Outputs 1 when at least 2 inputs are HIGH (AB + BC + AC). Active minterms: m3, m5, m6, m7."
        return bits, reasoning, "Tier-1: Arithmetic Logic"

    if "a is greater than b" in pl:
        bits = [0, 0, 0, 0, 1, 1, 0, 0]
        reasoning = "Magnitude Comparator: A > B (A=1, B=0). Active minterms: m4, m5."
        return bits, reasoning, "Tier-1: Arithmetic Logic"

    gt_match = re.search(r'\b(?:input|number|value|abc)\s+(?:is\s+)?(?:strictly\s+)?(?:greater than|above|>)\s*([0-7])\b', pl)
    if gt_match:
        thresh = int(gt_match.group(1))
        bits = [1 if i > thresh else 0 for i in range(8)]
        active = [i for i, b in enumerate(bits) if b == 1]
        reasoning = f"Threshold Comparator: ABC > {thresh}. Active minterms: {active}."
        return bits, reasoning, "Tier-1: Arithmetic Logic"

    lt_match = re.search(r'\b(?:input|number|value|abc)\s+(?:is\s+)?(?:strictly\s+)?(?:less than|below|<)\s*([0-7])\b', pl)
    if lt_match:
        thresh = int(lt_match.group(1))
        bits = [1 if i < thresh else 0 for i in range(8)]
        active = [i for i, b in enumerate(bits) if b == 1]
        reasoning = f"Threshold Comparator: ABC < {thresh}. Active minterms: {active}."
        return bits, reasoning, "Tier-1: Arithmetic Logic"

    # Tier 2: Local Fine-Tuned Ollama model with Neuro-Symbolic Compilation
    sys_msg = (
        "You are the Silicon-Copilot Hardware Synthesis Compiler for an IC 74151 8:1 MUX (A=MSB/weight 4, B=Mid/weight 2, C=LSB/weight 1).\n"
        "Translate the specification, digital circuit, or story into a precise Boolean equation using uppercase variables A, B, C and standard operators &, |, ~, ^.\n\n"
        "STANDARD DIGITAL CIRCUITS:\n"
        "- 'Full Subtractor': Difference D = A ^ B ^ C (minterms m1, m2, m4, m7). Borrow-Out Bout = (~A & B) | (~A & C) | (B & C) (minterms m1, m2, m3, m7). Never use (A & B) | (A & C) | (B & C) for borrow.\n"
        "- 'Full Adder': Sum S = A ^ B ^ C. Carry-Out Cout = (A & B) | (A & C) | (B & C).\n\n"
        "LOGIC TRANSLATION RULES:\n"
        "1. 'Trigger if P unless Q': The triggering product term is (P & ~Q).\n"
        "   Example: 'Shutdown if high pressure (A=1) while temperature normal (B=0), unless purge mode is active (C=1)' -> term is strictly (A & ~B & ~C).\n"
        "2. 'Trigger if P provided Q is inactive (C=0)': (P & ~C).\n"
        "3. 'Trigger if P provided Q is active (C=1)': (P & C).\n"
        "4. Explicit value bindings: If the prompt specifies (X=0), translate it strictly to ~X. If it specifies (X=1), translate it strictly to X.\n"
        "   Example: 'Alarm if apnea (A=0) or pressure loss (B=0) provided bypass disabled (C=0)' -> (~A & ~C) | (~B & ~C).\n"
        "5. 'regardless of C': omit C from that term (e.g. A & B).\n"
        "6. Combine all triggering terms with OR (|).\n\n"
        "Return strict JSON with keys:\n"
        "- 'variable_mapping': string explaining A, B, C bindings\n"
        "- 'clauses': list of strings explaining each condition and its term\n"
        "- 'boolean_expression': string with the combined Boolean formula in terms of uppercase A, B, C\n"
        "- 'reasoning': concise explanation\n"
        "- 'mux_bits': (optional) array of 8 integers [D0..D7]"
    )

    local_dict = {'A': A_sym, 'B': B_sym, 'C': C_sym, 'Not': Not, 'And': And, 'Or': Or, 'Xor': Xor}

    ollama_base_url = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")

    for model_name in ["silicon-copilot", "qwen2.5:7b", "qwen2.5:3b", "llama3.2:3b"]:
        try:
            resp = requests.post(
                f"{ollama_base_url}/api/generate",
                json={
                    "model": model_name,
                    "system": sys_msg,
                    "prompt": p_clean,
                    "format": "json",
                    "stream": False,
                    "options": {"temperature": 0.0}
                },
                timeout=45.0
            )
            if resp.status_code == 200:
                data = json.loads(resp.json()["response"])
                bool_expr_raw = data.get("boolean_expression", "")
                
                # If LLM returned a boolean expression, use SymPy to guarantee 100% mathematical precision
                if bool_expr_raw:
                    try:
                        clean_expr = bool_expr_raw.replace('!', ' ~ ').replace('+', ' | ')
                        for ch in ['a', 'b', 'c']:
                            clean_expr = re.sub(rf'\b{ch}\b', ch.upper(), clean_expr)
                        clean_expr = re.sub(r'([A-Ca-c])[\'’]', r' Not(\1) ', clean_expr)
                        clean_expr = clean_expr.replace('NOT(', 'Not(').replace('AND(', 'And(').replace('OR(', 'Or(').replace('XOR(', 'Xor(')
                        parsed = parse_expr(clean_expr, local_dict=local_dict)
                        bits = []
                        state_breakdown = []
                        for i in range(8):
                            a, b, c = (i >> 2) & 1, (i >> 1) & 1, i & 1
                            val = int(bool(parsed.subs({A_sym: bool(a), B_sym: bool(b), C_sym: bool(c)})))
                            bits.append(val)
                            state_breakdown.append(f"m{i}({a}{b}{c})={val}")
                        minterms = [i for i, v in enumerate(bits) if v == 1]
                        clauses_text = "\n".join(f"• {c}" for c in data.get("clauses", []))
                        reasoning = (
                            f"1. Variable Mapping: {data.get('variable_mapping', 'A=MSB, B=Mid, C=LSB')}\n"
                            f"2. Synthesized Clauses:\n{clauses_text}\n"
                            f"3. Unified Boolean Formula: {parsed}\n"
                            f"4. Verified Truth Table: {', '.join(state_breakdown)}\n"
                            f"5. Active Minterms: ∑m({', '.join(map(str, minterms)) if minterms else '∅'})."
                        )
                        return bits, reasoning, f"Tier-2: Neuro-Symbolic Compiler ({model_name})"
                    except Exception:
                        pass
                
                # Direct fallback if mux_bits provided
                if "mux_bits" in data and len(data["mux_bits"]) == 8:
                    return [int(x) for x in data["mux_bits"]], data.get("reasoning", "Solved via Local LLM."), f"Tier-2: Local Ollama ({model_name})"
        except Exception:
            pass

    # Tier 3: Groq API fallback
    api_key = os.getenv("GROQ_API_KEY")
    if api_key:
        try:
            from groq import Groq
            client = Groq(api_key=api_key)
            chat = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "system", "content": sys_msg}, {"role": "user", "content": p_clean}],
                temperature=0.0,
                response_format={"type": "json_object"}
            )
            data = json.loads(chat.choices[0].message.content)
            bool_expr_raw = data.get("boolean_expression", "")
            if bool_expr_raw:
                try:
                    clean_expr = bool_expr_raw.replace('!', ' ~ ').replace('+', ' | ')
                    clean_expr = re.sub(r'([A-C])[\'’]', r' Not(\1) ', clean_expr)
                    parsed = parse_expr(clean_expr, local_dict=local_dict)
                    bits = [int(bool(parsed.subs({A_sym: bool((i>>2)&1), B_sym: bool((i>>1)&1), C_sym: bool(i&1)}))) for i in range(8)]
                    minterms = [i for i, v in enumerate(bits) if v == 1]
                    clauses_text = "\n".join(f"• {c}" for c in data.get("clauses", []))
                    reasoning = (
                        f"1. Variable Mapping: {data.get('variable_mapping', '')}\n"
                        f"2. Synthesized Clauses:\n{clauses_text}\n"
                        f"3. Unified Boolean Formula: {parsed}\n"
                        f"4. Active Minterms: ∑m({', '.join(map(str, minterms)) if minterms else '∅'})."
                    )
                    return bits, reasoning, "Tier-3: Groq Neuro-Symbolic"
                except Exception:
                    pass
            if "mux_bits" in data and len(data["mux_bits"]) == 8:
                return [int(x) for x in data["mux_bits"]], data.get("reasoning", "Solved via Groq."), "Tier-3: Groq API"
        except Exception:
            pass

    # Tier 4: Fallback Mode
    return [0, 1, 0, 1, 0, 1, 0, 1], "Defaulted to LSB C buffer.", "Fallback Mode"

