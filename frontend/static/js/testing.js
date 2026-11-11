// frontend/static/js/testing.js
// Handles interactive hardware testing, switches, 7-segment display and live LED

let switchStates = { A: 0, B: 0, C: 0 };

function toggleSwitch(varName) {
    if (switchStates.hasOwnProperty(varName)) {
        switchStates[varName] = switchStates[varName] === 0 ? 1 : 0;
        const swValEl = document.getElementById(`sw-val-${varName}`);
        if (swValEl) {
            swValEl.innerText = switchStates[varName];
        }
        updateTestingPanel();
        
        // Notify backend of switch update
        API.sendSwitchState([switchStates.A, switchStates.B, switchStates.C]).catch(err => {
            console.warn("Backend switch sync failed:", err);
        });
    }
}

function updateTestingPanel() {
    const a = switchStates.A;
    const b = switchStates.B;
    const c = switchStates.C;
    const index = (a * 4) + (b * 2) + c;
    const output = (window.currentMuxBits && window.currentMuxBits[index]) || 0;

    // 7-Seg Display
    const segDisplay = document.getElementById('display-7seg');
    if (segDisplay) {
        segDisplay.innerText = index;
    }

    // Test LED Output
    const led = document.getElementById('test-led');
    const ledText = document.getElementById('led-text');
    if (led && ledText) {
        if (output === 1) {
            led.className = "w-20 h-20 rounded-full bg-emerald-500 border-4 border-emerald-300 flex items-center justify-center transition-all duration-300 shadow-[0_0_30px_rgba(16,185,129,0.8)] animate-pulse";
            ledText.className = "text-xs font-bold text-slate-950 font-mono";
            ledText.innerText = "HIGH";
        } else {
            led.className = "w-20 h-20 rounded-full bg-slate-800 border-4 border-slate-700 flex items-center justify-center transition-all duration-300";
            ledText.className = "text-xs font-bold text-slate-400 font-mono";
            ledText.innerText = "OFF";
        }
    }

    // Hardware routing display
    const routeDisplay = document.getElementById('route-display');
    if (routeDisplay && PIN_MAPPINGS && PIN_MAPPINGS[index]) {
        routeDisplay.innerText = `Route: S2S1S0=${a}${b}${c} (${PIN_MAPPINGS[index]}) -> Y=${output}`;
    }
}

