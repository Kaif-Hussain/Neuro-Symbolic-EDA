# backend/routes.py
from fastapi import APIRouter
from fastapi.responses import PlainTextResponse
from backend.config import VIRTUAL_HW, PromptReq, SwitchReq
from backend.logic_engine import compute_kmap_and_boolean, solve_prompt_with_ai

router = APIRouter()

@router.get("/api/state")
@router.get("/api/get-logic")
async def get_state():
    kmap = compute_kmap_and_boolean(VIRTUAL_HW["mux_bits"])
    return {
        **VIRTUAL_HW,
        "kmap": kmap,
        "minterms": kmap["minterms"],
        "minterms_str": kmap["minterms_str"],
        "sop": kmap["sop"],
        "pos": kmap["pos"],
        "mux_bits": VIRTUAL_HW["mux_bits"],
        "reasoning": VIRTUAL_HW["reasoning"],
        "engine_used": VIRTUAL_HW["engine_used"]
    }

@router.post("/compile")
@router.post("/api/compile")
async def compile_route(req: PromptReq):
    bits, reasoning, engine = solve_prompt_with_ai(req.prompt)
    VIRTUAL_HW["mux_bits"] = bits
    VIRTUAL_HW["last_prompt"] = req.prompt
    VIRTUAL_HW["reasoning"] = reasoning
    VIRTUAL_HW["engine_used"] = engine
    kmap = compute_kmap_and_boolean(bits)
    return {
        **VIRTUAL_HW,
        "kmap": kmap,
        "minterms": kmap["minterms"],          # List[int] e.g. [1, 3, 4, 5, 7]
        "minterms_str": kmap["minterms_str"],  # String e.g. "∑m(1, 3, 4, 5, 7)"
        "sop": kmap["sop"],
        "pos": kmap["pos"],
        "mux_bits": bits,
        "reasoning": reasoning,
        "engine_used": engine
    }

@router.post("/api/switch")
async def switch_route(req: SwitchReq):
    VIRTUAL_HW["switches"] = req.switches
    kmap = compute_kmap_and_boolean(VIRTUAL_HW["mux_bits"])
    return {
        **VIRTUAL_HW,
        "kmap": kmap,
        "minterms": kmap["minterms"],
        "minterms_str": kmap["minterms_str"],
        "sop": kmap["sop"],
        "pos": kmap["pos"]
    }

@router.get("/api/esp32-config", response_class=PlainTextResponse)
async def get_esp32_config():
    return "".join(str(int(b)) for b in VIRTUAL_HW["mux_bits"])