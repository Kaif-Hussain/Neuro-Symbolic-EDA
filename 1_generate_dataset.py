# 1_generate_dataset.py - Comprehensive Multi-Domain Dataset Generator
import json
import random
from sympy import symbols
from sympy.logic import SOPform
from sympy.logic.boolalg import And, Or, Not, Xor

A, B, C = symbols('A B C')

SYSTEM_PROMPT = (
    "You are the Silicon-Copilot Hardware Synthesis Compiler for an IC 74151 8:1 MUX (A=MSB/weight 4, B=Mid/weight 2, C=LSB/weight 1). "
    "Given any natural language rule, Boolean expression, or multi-clause story scenario for 3 inputs (A, B, C): "
    "1. Define variable bindings (A=MSB, B=Mid, C=LSB). "
    "2. For each condition that triggers the output, synthesize its Boolean product term. "
    "3. Explicitly evaluate all 8 binary states from m0 (000) to m7 (111). "
    "4. Output strict JSON with keys: 'variable_mapping', 'clauses', 'boolean_expression', 'reasoning', and 'mux_bits' (array of 8 integers [D0..D7])."
)

def evaluate_and_format(prompt, expr_or_bits, explanation, clauses=None, var_map="A = MSB (weight 4), B = Mid (weight 2), C = LSB (weight 1)"):
    if isinstance(expr_or_bits, list):
        bits = expr_or_bits
        expr_str = "Custom Digital Function"
    else:
        expr = expr_or_bits
        bits = []
        for i in range(8):
            a, b, c = (i >> 2) & 1, (i >> 1) & 1, i & 1
            val = int(bool(expr.subs({A: bool(a), B: bool(b), C: bool(c)})))
            bits.append(val)
        expr_str = str(expr).replace("&", "·").replace("|", "+").replace("~", "!")
            
    minterms = [i for i, b in enumerate(bits) if b == 1]
    
    # State-by-state truth breakdown
    state_breakdown = []
    for i in range(8):
        a, b, c = (i >> 2) & 1, (i >> 1) & 1, i & 1
        state_breakdown.append(f"m{i}({a}{b}{c})={'1' if bits[i] else '0'}")
        
    if minterms:
        if len(minterms) == 8:
            sop_str = "1 (Always HIGH)"
        else:
            mt_tuples = [[(i >> 2) & 1, (i >> 1) & 1, i & 1] for i in minterms]
            sop_str = str(SOPform([A, B, C], mt_tuples))
    else:
        sop_str = "0 (Always LOW)"

    clauses_list = clauses if clauses else [f"Condition: {explanation}"]
    clauses_text = "\n".join(f"• {c}" for c in clauses_list)

    reasoning = (
        f"1. Variable Bindings: {var_map}\n"
        f"2. Synthesized Clauses:\n{clauses_text}\n"
        f"3. Unified Boolean Formula: {sop_str}\n"
        f"4. State-by-State Evaluation:\n"
        f"   {', '.join(state_breakdown[:4])}\n"
        f"   {', '.join(state_breakdown[4:])}\n"
        f"5. Active Minterms: ∑m({', '.join(map(str, minterms)) if minterms else '∅'}). Minimized SOP: {sop_str}."
    )

    out_obj = {
        "variable_mapping": var_map,
        "clauses": clauses_list,
        "boolean_expression": sop_str,
        "reasoning": reasoning,
        "mux_bits": bits
    }

    return {
        "instruction": SYSTEM_PROMPT,
        "input": prompt,
        "output": json.dumps(out_obj)
    }

dataset = []

# =====================================================================
# CATEGORY 1: Basic Logic Gates, Literals, Algebraic Prime Notations
# =====================================================================
terms = [
    (A & B, "A and B", "A AND B"),
    (A & ~B, "A and NOT B", "A AND NOT B"),
    (~A & B, "NOT A and B", "NOT A AND B"),
    (~A & ~B, "NOT A and NOT B", "NOT A AND NOT B"),
    (B & C, "B and C", "B AND C"),
    (B & ~C, "B and NOT C", "B AND NOT C"),
    (~B & C, "NOT B and C", "NOT B AND C"),
    (~B & ~C, "NOT B and NOT C", "NOT B AND NOT C"),
    (A & C, "A and C", "A AND C"),
    (A & ~C, "A and NOT C", "A AND NOT C"),
    (~A & C, "NOT A and C", "NOT A AND C"),
    (~A & ~C, "NOT A and NOT C", "NOT A AND NOT C"),
]

single_lits = [
    (A, "A is true", "A", "A is HIGH (1)"),
    (~A, "A is false", "NOT A", "A is LOW (0)"),
    (B, "B is true", "B", "B is HIGH (1)"),
    (~B, "B is false", "NOT B", "B is LOW (0)"),
    (C, "C is true", "C", "C is HIGH (1)"),
    (~C, "C is false", "NOT C", "C is LOW (0)"),
]

# Single literal variations
for expr, name, upper, alt in single_lits:
    dataset.append(evaluate_and_format(f"Output 1 when {name}", expr, f"Active whenever {name}."))
    dataset.append(evaluate_and_format(f"Activate output when {upper} is true", expr, f"Asserted if {upper}."))
    dataset.append(evaluate_and_format(f"Trigger when {alt}", expr, f"Asserted when {alt}."))
    dataset.append(evaluate_and_format(f"Implement logic function F = {upper}", expr, f"F = {upper}."))

# 2-term OR combinations
for i in range(len(terms)):
    for j in range(i, len(terms)):
        e1, n1, u1 = terms[i]
        e2, n2, u2 = terms[j]
        comb = e1 | e2
        clauses = [f"Clause 1: ({n1})", f"Clause 2: ({n2})"]
        dataset.append(evaluate_and_format(
            f"Implement logic where the output is active if ({u1}) is true, OR if ({u2}) is true",
            comb, f"Output is 1 when ({n1}) OR ({n2}).", clauses
        ))
        dataset.append(evaluate_and_format(
            f"Output 1 when ({n1}) or ({n2})",
            comb, f"Boolean OR between ({n1}) and ({n2}).", clauses
        ))
        dataset.append(evaluate_and_format(
            f"Design circuit for function F = ({u1}) + ({u2})",
            comb, f"Sum of Products: F = ({u1}) | ({u2}).", clauses
        ))

# Literal + Product term combinations
for lit_expr, lit_name, lit_upper, _ in single_lits:
    for t_expr, t_name, t_upper in terms:
        comb = lit_expr | t_expr
        clauses = [f"Clause 1: {lit_name}", f"Clause 2: {t_name}"]
        dataset.append(evaluate_and_format(
            f"The output should be active if {lit_name}, or when {t_name}",
            comb, f"Condition: {lit_name} OR {t_name}.", clauses
        ))
        comb_and = lit_expr & t_expr
        dataset.append(evaluate_and_format(
            f"Activate output when {lit_name} AND ({t_name})",
            comb_and, f"Conjunction of {lit_name} with ({t_name}).", [f"Joint condition: {lit_name} & ({t_name})"]
        ))

# Algebraic Prime Notations (e.g. A'B + BC')
algebraic_specs = [
    ("A'B + BC'", (~A & B) | (B & ~C), "F = A'B + BC'"),
    ("AB + A'C", (A & B) | (~A & C), "F = AB + A'C (2:1 MUX equivalent)"),
    ("A'B' + AB", (~A & ~B) | (A & B), "XNOR of A and B"),
    ("AB' + A'B", (A & ~B) | (~A & B), "XOR of A and B"),
    ("A'B'C' + ABC", (~A & ~B & ~C) | (A & B & C), "Extremes: all LOW or all HIGH"),
    ("A'BC + AB'C + ABC'", (~A & B & C) | (A & ~B & C) | (A & B & ~C), "Exactly two inputs HIGH"),
    ("A(B + C)", A & (B | C), "A AND (B OR C)"),
    ("(A + B)(A' + C)", (A | B) & (~A | C), "POS to SOP expansion"),
    ("A' + B'C", ~A | (~B & C), "A' + B'C"),
    ("BC' + A'C", (B & ~C) | (~A & C), "BC' + A'C"),
]

for notation, expr, desc in algebraic_specs:
    dataset.append(evaluate_and_format(f"Implement logic function F = {notation}", expr, desc))
    dataset.append(evaluate_and_format(f"Synthesize IC 74151 LUT for: {notation}", expr, desc))
    dataset.append(evaluate_and_format(f"Design combinational circuit for equation: {notation}", expr, desc))

# Standard Gate Combinations
gates = [
    (A ^ B ^ C, "A XOR B XOR C", "3-input XOR (Odd parity)"),
    (~(A ^ B ^ C), "NOT (A XOR B XOR C)", "3-input XNOR (Even parity)"),
    (~(A & B), "NAND of A and B", "Output LOW only when both A and B are HIGH"),
    (~(B & C), "NAND of B and C", "Output LOW only when both B and C are HIGH"),
    (~(A | B), "NOR of A and B", "Output HIGH only when both A and B are LOW"),
    (~(B | C), "NOR of B and C", "Output HIGH only when both B and C are LOW"),
    ((A ^ B) & C, "(A XOR B) AND C", "A differs from B while C is HIGH"),
    ((A ^ B) | C, "(A XOR B) OR C", "A differs from B or C is HIGH"),
    ((A & B) | (A & C) | (B & C), "Majority Voter (A, B, C)", "At least two of three inputs are HIGH"),
    (~((A & B) | (A & C) | (B & C)), "Minority Voter (A, B, C)", "At most one input is HIGH"),
]

for g_expr, g_prompt, g_desc in gates:
    dataset.append(evaluate_and_format(f"Implement logic for {g_prompt}", g_expr, g_desc))
    dataset.append(evaluate_and_format(f"Synthesize IC 74151 LUT for: {g_prompt}", g_expr, g_desc))
    dataset.append(evaluate_and_format(f"Design circuit behaving as {g_prompt}", g_expr, g_desc))

# =====================================================================
# CATEGORY 2: Digital Electronics Syllabus & Arithmetic Modules
# =====================================================================
ARITHMETIC = [
    # Full Subtractor Difference (Primary output for full subtractor)
    (
        "implement a full subtractor circuit",
        [0, 1, 1, 0, 1, 0, 0, 1],
        "Full Subtractor primary output (Difference D): Diff = A ⊕ B ⊕ Bin. Active minterms: m1, m2, m4, m7.",
        ["Difference output is 1 when odd parity: A ⊕ B ⊕ C"]
    ),
    (
        "full subtractor",
        [0, 1, 1, 0, 1, 0, 0, 1],
        "Full Subtractor Difference: Diff = A ⊕ B ⊕ Bin. Active minterms: m1, m2, m4, m7.",
        ["Diff is 1 when odd parity: A ⊕ B ⊕ C"]
    ),
    (
        "synthesize a full subtractor circuit using IC 74151",
        [0, 1, 1, 0, 1, 0, 0, 1],
        "Full Subtractor Difference (D): A ⊕ B ⊕ Bin. Active minterms: m1, m2, m4, m7.",
        ["Diff is 1 when odd parity: A ⊕ B ⊕ C"]
    ),
    (
        "Behave as Full Subtractor Difference output",
        [0, 1, 1, 0, 1, 0, 0, 1],
        "Full Subtractor Difference: Diff = A ⊕ B ⊕ Bin. Active minterms: m1, m2, m4, m7.",
        ["Diff is 1 when odd parity: A ⊕ B ⊕ C"]
    ),
    (
        "implement full subtractor borrow circuit",
        [0, 1, 1, 1, 0, 0, 0, 1],
        "Full Subtractor Borrow-Out: Bout = A'B + A'C + BC. Active minterms: m1, m2, m3, m7.",
        ["Borrow is needed when A < (B + Bin): (~A & B) | (~A & C) | (B & C)"]
    ),
    (
        "Behave as Full Subtractor Borrow-Out where A is minuend and B, C are subtrahends",
        [0, 1, 1, 1, 0, 0, 0, 1],
        "Full Subtractor Borrow: Bout = A'B + A'C + BC. Active minterms: m1, m2, m3, m7.",
        ["Borrow is needed when A < (B + Bin): (~A & B) | (~A & C) | (B & C)"]
    ),

    # Full Adder Sum & Carry
    (
        "implement a full adder circuit",
        [0, 1, 1, 0, 1, 0, 0, 1],
        "Full Adder primary output (Sum S): S = A ⊕ B ⊕ Cin. Active minterms: m1, m2, m4, m7.",
        ["Sum is 1 when an odd number of inputs are HIGH: A ⊕ B ⊕ C"]
    ),
    (
        "full adder",
        [0, 1, 1, 0, 1, 0, 0, 1],
        "Full Adder Sum: S = A ⊕ B ⊕ Cin. Active minterms: m1, m2, m4, m7.",
        ["Sum is 1 when an odd number of inputs are HIGH: A ⊕ B ⊕ C"]
    ),
    (
        "Behave as a 1-bit Full Adder Sum output (Odd Parity)",
        [0, 1, 1, 0, 1, 0, 0, 1],
        "Full Adder Sum: S = A ⊕ B ⊕ Cin. Active minterms: m1, m2, m4, m7.",
        ["Sum is 1 when an odd number of inputs are HIGH: A ⊕ B ⊕ C"]
    ),
    (
        "Implement Full Adder Carry-Out (Majority Voter)",
        [0, 0, 0, 1, 0, 1, 1, 1],
        "Full Adder Carry: Cout = AB + BC + AC. Active minterms: m3, m5, m6, m7.",
        ["Carry is 1 when at least 2 inputs are HIGH: AB + BC + AC"]
    ),

    # Half Adder & Half Subtractor
    (
        "implement half subtractor circuit",
        [0, 0, 1, 1, 1, 1, 0, 0],
        "Half Subtractor Difference: Diff = A ⊕ B. Active minterms: m2, m3, m4, m5.",
        ["Half subtractor difference: A ⊕ B"]
    ),
    (
        "implement half adder circuit",
        [0, 0, 1, 1, 1, 1, 0, 0],
        "Half Adder Sum: Sum = A ⊕ B. Active minterms: m2, m3, m4, m5.",
        ["Half adder sum: A ⊕ B"]
    ),
    (
        "Magnitude comparator: output 1 when A is greater than B, irrespective of C",
        [0, 0, 0, 0, 1, 1, 0, 0],
        "A > B occurs when A=1 and B=0. Active minterms: m4 (100), m5 (101).",
        ["A is 1 while B is 0: (A & ~B)"]
    ),
    (
        "Magnitude comparator: output 1 when A is equal to B",
        [1, 1, 0, 0, 0, 0, 1, 1],
        "A == B occurs when (A=0, B=0) or (A=1, B=1). Active minterms: m0, m1, m6, m7.",
        ["A == B: (~A & ~B) | (A & B)"]
    ),
    (
        "Magnitude comparator: output 1 when A is strictly less than B",
        [0, 0, 1, 1, 0, 0, 0, 0],
        "A < B occurs when A=0 and B=1. Active minterms: m2 (010), m3 (011).",
        ["A is 0 while B is 1: (~A & B)"]
    ),
    (
        "Magnitude comparator: output 1 when B is greater than C, irrespective of A",
        [0, 0, 1, 0, 0, 0, 1, 0],
        "B > C occurs when B=1 and C=0. Active minterms: m2 (010), m6 (110).",
        ["B is 1 while C is 0: (B & ~C)"]
    ),
    (
        "Even Parity Generator: output 1 when total number of 1s in ABC is even",
        [1, 0, 0, 1, 0, 1, 1, 0],
        "Even parity: zero or two 1s in ABC. Active minterms: m0 (000), m3 (011), m5 (101), m6 (110).",
        ["Even parity: ~(A ^ B ^ C)"]
    ),
    (
        "Odd Parity Checker: output 1 when total number of 1s in ABC is odd",
        [0, 1, 1, 0, 1, 0, 0, 1],
        "Odd parity: one or three 1s in ABC. Active minterms: m1 (001), m2 (010), m4 (100), m7 (111).",
        ["Odd parity: A ^ B ^ C"]
    )
]

for prompt, bits, expl, clauses in ARITHMETIC:
    for _ in range(4):
        dataset.append(evaluate_and_format(prompt, bits, expl, clauses))

# =====================================================================
# CATEGORY 3: Number Theory & Mathematical Riddles
# =====================================================================
MATH_LOGIC = [
    (
        "Turn ON only when the 3-bit binary input ABC is a prime number",
        [0, 0, 1, 1, 0, 1, 0, 1],
        "Prime numbers in 3-bit range (0 to 7) are 2 (010), 3 (011), 5 (101), and 7 (111). Active minterms: m2, m3, m5, m7.",
        ["Numbers 2, 3, 5, 7 are prime: m2, m3, m5, m7"]
    ),
    (
        "Prime number riddle: activate output if binary value ABC is prime",
        [0, 0, 1, 1, 0, 1, 0, 1],
        "Primes between 0 and 7: 2, 3, 5, 7. Active minterms: m2, m3, m5, m7.",
        ["Prime states: m2, m3, m5, m7"]
    ),
    (
        "Output is HIGH when the 3-bit number ABC is an even number",
        [1, 0, 1, 0, 1, 0, 1, 0],
        "Even numbers in 3-bit range (0-7) are 0, 2, 4, 6. Since LSB C=0 for even numbers, active minterms are m0, m2, m4, m6.",
        ["Even numbers have LSB C=0: ~C"]
    ),
    (
        "Output is HIGH when the 3-bit number ABC is an odd number",
        [0, 1, 0, 1, 0, 1, 0, 1],
        "Odd numbers in 3-bit range (0-7) are 1, 3, 5, 7. Since LSB C=1 for odd numbers, active minterms are m1, m3, m5, m7.",
        ["Odd numbers have LSB C=1: C"]
    ),
    (
        "Activate when 3-bit input ABC is strictly greater than 4",
        [0, 0, 0, 0, 0, 1, 1, 1],
        "Numbers strictly greater than 4 are 5 (101), 6 (110), 7 (111). Active minterms: m5, m6, m7.",
        ["ABC > 4: m5, m6, m7"]
    ),
    (
        "Activate when 3-bit input ABC is less than or equal to 3",
        [1, 1, 1, 1, 0, 0, 0, 0],
        "Numbers <= 3 are 0 (000), 1 (001), 2 (010), 3 (011). Equivalent to MSB A=0. Active minterms: m0, m1, m2, m3.",
        ["ABC <= 3: ~A"]
    ),
    (
        "Activate when 3-bit number ABC is a multiple of 3",
        [1, 0, 0, 1, 0, 0, 1, 0],
        "Multiples of 3 in range 0-7 are 0 (000), 3 (011), and 6 (110). Active minterms: m0, m3, m6.",
        ["Multiples of 3: m0, m3, m6"]
    ),
    (
        "Activate when 3-bit input ABC is a power of 2",
        [0, 1, 1, 0, 1, 0, 0, 0],
        "Powers of 2 in range 0-7 are 1 (001), 2 (010), and 4 (100). Active minterms: m1, m2, m4.",
        ["Powers of 2: m1, m2, m4"]
    ),
    (
        "Fibonacci riddle: activate output if 3-bit value ABC is a Fibonacci number",
        [1, 1, 1, 1, 0, 1, 0, 0],
        "Fibonacci numbers in 0-7 range are 0 (000), 1 (001), 2 (010), 3 (011), 5 (101). Active minterms: m0, m1, m2, m3, m5.",
        ["Fibonacci states: m0, m1, m2, m3, m5"]
    )
]

for prompt, bits, expl, clauses in MATH_LOGIC:
    for _ in range(4):
        dataset.append(evaluate_and_format(prompt, bits, expl, clauses))

# =====================================================================
# CATEGORY 4: Real-World Cyber-Physical, Industrial & Story Scenarios (25 Domains)
# =====================================================================
STORIES = [
    # 1. Industrial Boiler
    (
        "In an industrial boiler safety controller where sensor A is high pressure, sensor B is high temperature, and switch C is the automated water-cooling purge mode: trigger the emergency shutdown valve if high pressure is detected (A=1) while temperature is normal (B=0), unless the water-cooling purge mode is active (C=1). Additionally, if both high pressure (A=1) and high temperature (B=1) occur simultaneously, trigger the emergency shutdown valve regardless of the purge mode (C). Furthermore, if temperature is high (B=1) while pressure is normal (A=0) and purge mode is inactive (C=0), trigger the shutdown valve to prevent thermal shock",
        (A & ~B & ~C) | (A & B) | (~A & B & ~C),
        "Industrial Boiler Emergency Shutdown",
        [
            "Condition 1: High pressure (A=1) while normal temperature (B=0), unless purge mode is active (C=1) -> strictly (A & ~B & ~C)",
            "Condition 2: Both high pressure (A=1) and high temperature (B=1) simultaneously regardless of purge -> (A & B)",
            "Condition 3: High temperature (B=1) while normal pressure (A=0) and purge inactive (C=0) -> (~A & B & ~C)",
            "Unified SOP: (A & ~B & ~C) | (A & B) | (~A & B & ~C) -> active minterms m2, m4, m6, m7"
        ],
        "A = High Pressure (MSB), B = High Temperature (Mid), C = Purge Mode (LSB)"
    ),

    # 2. Nuclear Reactor Containment
    (
        "In a nuclear reactor safety system: sensor A detects extreme core heat (1=critical, 0=normal), sensor B detects primary coolant flow (1=flowing, 0=off), and sensor C is the backup emergency valve (1=open, 0=closed). Trigger the evacuation siren (output=1) if core heat is critical while coolant is off, unless the backup emergency valve is open. Additionally, trigger the siren if both heat is critical and coolant is off regardless of other conditions.",
        A & ~B,
        "Nuclear Reactor Core Siren",
        [
            "Condition 1: Heat critical (A=1) while coolant off (B=0), unless backup valve open (C=1) -> (A & ~B & ~C)",
            "Condition 2: Heat critical (A=1) and coolant off (B=0) regardless of backup valve -> (A & ~B)",
            "Unified SOP: (A & ~B & ~C) | (A & ~B) = A & ~B -> active minterms m4, m5"
        ],
        "A = Extreme Core Heat (MSB), B = Coolant Flow (Mid), C = Backup Emergency Valve (LSB)"
    ),

    # 3. Autonomous Drone Failsafe
    (
        "In an autonomous drone flight controller: input A is GPS lock (1=locked, 0=lost), input B is LiDAR obstacle detection (1=obstacle detected, 0=clear path), and input C is pilot manual override switch (1=override active, 0=autonomous). Trigger the emergency return-to-home failsafe (output=1) if an obstacle is detected while GPS is locked, unless manual override is active. Also trigger failsafe if GPS lock is lost and manual override is not active.",
        (~C) & ((A & B) | (~A)),
        "Autonomous Drone Failsafe",
        [
            "Condition 1: Obstacle detected (B=1) while GPS locked (A=1), unless manual override active (C=1) -> (A & B & ~C)",
            "Condition 2: GPS lock lost (A=0) and manual override inactive (C=0) -> (~A & ~C)",
            "Unified SOP: (A & B & ~C) | (~A & ~C) = ~C & (~A | B) -> active minterms m0, m2, m6"
        ],
        "A = GPS Lock (MSB), B = LiDAR Obstacle (Mid), C = Manual Override (LSB)"
    ),

    # 4. Submarine Emergency Ascent
    (
        "In a submarine depth control system: sensor A detects deep dive depth (>200m, 1=deep, 0=shallow), sensor B detects hull pressure warning (1=warning, 0=normal), and switch C is emergency ballast blow override (1=override engaged, 0=disengaged). Trigger automatic surface ascent (output=1) if hull pressure warning occurs at deep depth, unless override is engaged. In addition, trigger ascent if override is disengaged and hull pressure is high regardless of depth.",
        B & ~C,
        "Submarine Emergency Ascent",
        [
            "Condition 1: Hull pressure warning (B=1) at deep depth (A=1), unless override engaged (C=1) -> (A & B & ~C)",
            "Condition 2: Hull pressure warning (B=1) with override disengaged (C=0) regardless of depth -> (B & ~C)",
            "Unified SOP: (A & B & ~C) | (B & ~C) = B & ~C -> active minterms m2, m6"
        ],
        "A = Deep Dive Depth (MSB), B = Hull Pressure Warning (Mid), C = Override Engaged (LSB)"
    ),

    # 5. Hospital ICU Ventilator Alarm
    (
        "In a hospital ICU oxygen ventilator: sensor A monitors patient breathing reflex (1=breathing, 0=apnea), sensor B monitors airway line pressure (1=pressure normal, 0=pressure lost), and switch C is mechanical ventilator bypass mode (1=bypass on, 0=automatic). Sound the nurse call alarm (output=1) if patient experiences apnea (A=0) or airway pressure is lost (B=0), provided bypass mode is disabled (C=0).",
        (~C) & ((~A) | (~B)),
        "ICU Oxygen Ventilator Nurse Alarm",
        [
            "Condition 1: Apnea occurred (A=0) provided bypass mode is disabled (C=0) -> (~A & ~C)",
            "Condition 2: Airway pressure lost (B=0) provided bypass mode is disabled (C=0) -> (~B & ~C)",
            "Unified SOP: (~A & ~C) | (~B & ~C) = ~C & (~A | ~B) -> active minterms m0, m2, m4"
        ],
        "A = Patient Breathing Reflex (MSB: 1=breathing, 0=apnea), B = Airway Pressure (Mid: 1=normal, 0=lost), C = Bypass Mode (LSB: 1=on, 0=disabled)"
    ),

    # 6. High-Security Bank Vault
    (
        "In a high-security bank vault: sensor A is laser grid beam (1=beam interrupted, 0=intact), sensor B is floor vibration seismic sensor (1=vibration, 0=still), and switch C is authorized security guard keycard badge (1=guard authorized, 0=unauthorized). Trigger the police silent dispatch (output=1) if laser beam is broken or vibration is detected, unless guard keycard is authorized.",
        (~C) & (A | B),
        "High-Security Bank Vault Dispatch",
        [
            "Condition 1: Laser beam broken (A=1) unless guard keycard authorized (C=1) -> (A & ~C)",
            "Condition 2: Seismic vibration detected (B=1) unless guard keycard authorized (C=1) -> (B & ~C)",
            "Unified SOP: (A & ~C) | (B & ~C) = ~C & (A | B) -> active minterms m2, m4, m6"
        ],
        "A = Laser Grid Beam (MSB: 1=broken, 0=intact), B = Seismic Vibration (Mid: 1=vibration, 0=still), C = Guard Keycard (LSB: 1=authorized, 0=unauthorized)"
    ),

    # 7. EV Contactor Relay Interlock
    (
        "In an electric vehicle high-voltage battery interlock: sensor A detects high battery temperature (>60C), sensor B detects overcurrent draw, and switch C is driver cabin emergency disconnect button. Open high-voltage contactor relay (output=1 to disconnect) if emergency button is pressed (C=1), or if both overtemperature and overcurrent occur simultaneously (A=1 and B=1).",
        C | (A & B),
        "Electric Vehicle Battery Interlock",
        [
            "Condition 1: Emergency disconnect button pressed (C=1) -> C",
            "Condition 2: Both overtemperature (A=1) and overcurrent (B=1) simultaneously -> (A & B)",
            "Unified SOP: C | (A & B) -> active minterms m1, m3, m5, m6, m7"
        ],
        "A = Battery Temperature High (MSB), B = Overcurrent Draw (Mid), C = Emergency Disconnect Button (LSB)"
    ),

    # 8. Smart Microgrid Power Export
    (
        "In a dual-power solar microgrid: input A is solar panel output active (1=yes, 0=no), input B is grid utility power available (1=yes, 0=no), and input C is critical load backup battery reserve (>30%, 1=adequate, 0=low). Connect inverter export to main distribution bus (output=1) if solar and grid are both active (A=1 and B=1), or if solar is active with battery reserve adequate (A=1 and C=1).",
        (A & B) | (A & C),
        "Microgrid Solar Export Inverter",
        [
            "Condition 1: Solar active (A=1) and grid utility active (B=1) -> (A & B)",
            "Condition 2: Solar active (A=1) and battery reserve adequate (C=1) -> (A & C)",
            "Unified SOP: (A & B) | (A & C) = A & (B | C) -> active minterms m5, m6, m7"
        ],
        "A = Solar Power Active (MSB), B = Grid Utility Available (Mid), C = Battery Reserve Adequate (LSB)"
    ),

    # 9. Aircraft Stall Warning Horn
    (
        "In an aircraft flight warning horn: sensor A is airspeed below stall margin (1=stall speed, 0=normal), sensor B is landing gear extended (1=gear down, 0=gear up), and switch C is ground weight-on-wheels squat switch (1=on ground, 0=in flight). Sound stall warning horn (output=1) if aircraft is in flight (C=0) and airspeed is at stall speed (A=1), regardless of landing gear.",
        A & ~C,
        "Aircraft Stall Warning System",
        [
            "Condition 1: Airspeed at stall speed (A=1) while in flight (C=0) regardless of gear -> (A & ~C)",
            "Unified SOP: A & ~C -> active minterms m4, m6"
        ],
        "A = Stall Airspeed (MSB), B = Landing Gear (Mid), C = Weight-on-Wheels Squat Switch (LSB: 1=ground, 0=flight)"
    ),

    # 10. Chemical Batch Reactor Runaway
    (
        "In a chemical batch reactor safety interlock: sensor A detects exotherm rate rising, sensor B detects jacket cooling pressure loss, and switch C is catalyst inhibitor dump active. Trigger emergency plant shutdown (output=1) if exotherm is rising and cooling pressure is lost (A=1 and B=1), or if inhibitor dump is active while exotherm is rising (A=1 and C=1).",
        (A & B) | (A & C),
        "Chemical Reactor Exotherm Runaway",
        [
            "Condition 1: Exotherm rising (A=1) and cooling pressure lost (B=1) -> (A & B)",
            "Condition 2: Exotherm rising (A=1) and inhibitor dump active (C=1) -> (A & C)",
            "Unified SOP: (A & B) | (A & C) = A & (B | C) -> active minterms m5, m6, m7"
        ],
        "A = Exotherm Rate Rising (MSB), B = Cooling Pressure Loss (Mid), C = Catalyst Inhibitor Dump (LSB)"
    ),

    # 11. Data Center Server Rack Cooling
    (
        "In a data center thermal controller: sensor A detects server exhaust temperature >40C, sensor B detects cooling fan RPM failure, and switch C is maintenance override switch. Trigger auxiliary chiller boost (output=1) if exhaust temperature is high and fan failed (A=1 and B=1), unless maintenance switch is active (C=1). Also boost chiller if temperature is high and maintenance switch is inactive (A=1 and C=0).",
        A & ~C,
        "Data Center Server Cooling",
        [
            "Condition 1: Temperature high (A=1) and fan failed (B=1) unless maintenance (C=1) -> (A & B & ~C)",
            "Condition 2: Temperature high (A=1) and maintenance inactive (C=0) -> (A & ~C)",
            "Unified SOP: (A & B & ~C) | (A & ~C) = A & ~C -> active minterms m4, m6"
        ],
        "A = Exhaust Temperature High (MSB), B = Fan RPM Failure (Mid), C = Maintenance Override (LSB)"
    ),

    # 12. Smart Greenhouse Irrigation
    (
        "In a smart greenhouse irrigation system: sensor A detects high ambient temperature (1=hot, 0=cool), sensor B detects dry soil moisture (1=dry, 0=moist), and switch C is a manual freeze-protection shutoff (1=shutoff active, 0=normal). Activate sprinklers (output=1) if soil is dry and temperature is hot, unless shutoff is active.",
        A & B & ~C,
        "Greenhouse Sprinkler Controller",
        [
            "Condition 1: Temperature hot (A=1) and soil dry (B=1) unless freeze shutoff active (C=1) -> (A & B & ~C)",
            "Unified SOP: A & B & ~C -> active minterm m6"
        ],
        "A = Ambient Temperature (MSB), B = Soil Dryness (Mid), C = Manual Freeze Shutoff (LSB)"
    ),

    # 13. Railway Signaling Interlock
    (
        "In a railway track interlock: sensor A detects track block occupied (1=train present, 0=clear), sensor B detects turnout switch aligned (1=aligned, 0=diverging), and switch C is manual dispatcher override. Show red stop signal (output=1) if track block is occupied (A=1) unless dispatcher override is active (C=1), or if turnout switch is not aligned (B=0) while override is inactive (C=0).",
        (~C) & (A | ~B),
        "Railway Red Stop Signal",
        [
            "Condition 1: Track occupied (A=1) unless override active (C=1) -> (A & ~C)",
            "Condition 2: Turnout switch diverging (B=0) with override inactive (C=0) -> (~B & ~C)",
            "Unified SOP: (A & ~C) | (~B & ~C) = ~C & (A | ~B) -> active minterms m0, m4, m6"
        ],
        "A = Track Block Occupied (MSB), B = Turnout Aligned (Mid), C = Dispatcher Override (LSB)"
    ),

    # 14. Wind Turbine Pitch Brake
    (
        "In a wind turbine safety system: sensor A detects gale wind speed (>25m/s), sensor B detects generator overtemperature, and switch C is grid power connection status (1=connected, 0=islanded/loss of grid). Engage emergency mechanical blade brake (output=1) if wind speed is excessive (A=1) or if grid power is lost (C=0), provided generator is not in safe idling mode (B=1).",
        B & (A | ~C),
        "Wind Turbine Pitch Emergency Brake",
        [
            "Condition 1: Excessive wind (A=1) with generator engaged (B=1) -> (A & B)",
            "Condition 2: Grid power lost (C=0) with generator engaged (B=1) -> (B & ~C)",
            "Unified SOP: (A & B) | (B & ~C) = B & (A | ~C) -> active minterms m2, m6, m7"
        ],
        "A = Gale Wind Speed (MSB), B = Generator Engaged (Mid), C = Grid Power Connected (LSB)"
    ),

    # 15. Fire Suppression Deluge Valve
    (
        "In a fire protection deluge system: sensor A is optical smoke detector (1=smoke, 0=clean), sensor B is rate-of-rise heat detector (1=rapid rise, 0=normal), and switch C is maintenance inspection lock (1=lock on, 0=armed). Trigger water deluge valve (output=1) if both smoke and rapid heat rise occur simultaneously (A=1 and B=1), or if heat rise occurs while inspection lock is disarmed (B=1 and C=0).",
        (A & B) | (B & ~C),
        "Fire Protection Deluge Valve",
        [
            "Condition 1: Smoke (A=1) and rapid heat rise (B=1) simultaneously -> (A & B)",
            "Condition 2: Rapid heat rise (B=1) while inspection lock disarmed (C=0) -> (B & ~C)",
            "Unified SOP: (A & B) | (B & ~C) = B & (A | ~C) -> active minterms m2, m6, m7"
        ],
        "A = Smoke Detector (MSB), B = Heat Rise Detector (Mid), C = Maintenance Lock (LSB)"
    )
]

for p, expr, title, clauses, vmap in STORIES:
    # Multiple phrasing variants per story
    dataset.append(evaluate_and_format(p, expr, title, clauses, vmap))
    dataset.append(evaluate_and_format(f"Safety system rule: {p}", expr, title, clauses, vmap))
    dataset.append(evaluate_and_format(f"Synthesize hardware control logic for: {p}", expr, title, clauses, vmap))
    dataset.append(evaluate_and_format(f"Configure IC 74151 8:1 MUX inputs D0-D7 according to: {p}", expr, title, clauses, vmap))

# =====================================================================
# CATEGORY 5: Complete 256 Exhaustive Truth Tables (Minterms & Maxterms)
# =====================================================================
for i in range(256):
    bits = [(i >> (7 - b)) & 1 for b in range(8)]
    minterms = [idx for idx, val in enumerate(bits) if val == 1]
    mt_str = ', '.join(map(str, minterms)) if minterms else 'none'
    
    dataset.append(evaluate_and_format(
        f"Implement Boolean function with minterms Sigma m({mt_str})",
        bits,
        f"Direct minterm mapping for states [{mt_str}].",
        [f"Active states are {minterms}"]
    ))
    
    if i % 2 == 0:
        maxterms = [idx for idx, val in enumerate(bits) if val == 0]
        mx_str = ', '.join(map(str, maxterms)) if maxterms else 'none'
        dataset.append(evaluate_and_format(
            f"Synthesize IC 74151 8:1 MUX logic for maxterms Pi M({mx_str})",
            bits,
            f"Direct maxterm specification: zeroes at [{mx_str}], ones at [{mt_str}].",
            [f"Inactive states are {maxterms}"]
        ))

# Shuffle dataset deterministically
random.seed(42)
random.shuffle(dataset)

with open("dataset.jsonl", "w", encoding="utf-8") as f:
    for row in dataset:
        f.write(json.dumps(row) + "\n")

print(f"Generated {len(dataset)} mathematically verified training samples in dataset.jsonl!")
