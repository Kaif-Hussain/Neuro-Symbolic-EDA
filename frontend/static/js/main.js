// frontend/static/js/main.js
// Main Application Controller

window.currentMuxBits = [0, 0, 0, 1, 0, 1, 1, 1]; // Default: Majority Voter / Full Adder Carry

const PRESETS = {
    boiler: "In an industrial boiler safety controller where sensor A is high pressure, sensor B is high temperature, and switch C is the automated water-cooling purge mode: trigger the emergency shutdown valve if high pressure is detected (A=1) while temperature is normal (B=0), unless the water-cooling purge mode is active (C=1). Additionally, if both high pressure (A=1) and high temperature (B=1) occur simultaneously, trigger the emergency shutdown valve regardless of the purge mode (C). Furthermore, if temperature is high (B=1) while pressure is normal (A=0) and purge mode is inactive (C=0), trigger the shutdown valve to prevent thermal shock.",
    adder_sum: "Perform a Full Adder sum operation for 3 inputs A, B, and C yielding high output when an odd number of inputs are high.",
    adder_carry: "Perform a Full Adder carry operation for 3 inputs A, B, and C yielding high output when two or more inputs are high.",
    subtractor_diff: "Implement a full subtractor difference circuit for inputs A, B, and Bin.",
    subtractor_borrow: "Implement a full subtractor borrow out circuit for inputs A, B, and Bin.",
    server_room: "In a server room safety automation system where sensor A is after-hours motion detected ($1 = motion$, $0 = none$), sensor B is an authorized security override badge scanned ($1 = valid$, $0 = invalid$), and sensor C is a high-temperature smoke detector ($1 = smoke detected$, $0 = normal$): trigger the emergency facility alarm if motion is detected after hours ($A=1$) AND a valid override badge is NOT scanned ($B=0$), regardless of smoke status. Additionally, trigger the emergency facility alarm instantly if smoke is detected ($C=1$), regardless of motion or badge status.",
    greenhouse: "In a smart greenhouse where A is soil moisture, B is temperature, and C is sunlight: trigger irrigation if A and B are high, or A and C are high, or B and C are high."
};

function switchTab(tabId) {
    const tabs = ['lab', 'testing', 'hardware'];
    tabs.forEach(id => {
        const section = document.getElementById(`tab-${id}`);
        const btn = document.getElementById(`tab-btn-${id}`);
        if (section) section.classList.add('hidden');
        if (btn) btn.className = "px-4 py-2 rounded-lg text-xs font-medium transition-all text-slate-400 hover:text-white";
    });

    const activeSection = document.getElementById(`tab-${tabId}`);
    const activeBtn = document.getElementById(`tab-btn-${tabId}`);
    if (activeSection) activeSection.classList.remove('hidden');
    if (activeBtn) activeBtn.className = "px-4 py-2 rounded-lg text-xs font-medium transition-all bg-cyan-500/20 text-cyan-300 border border-cyan-500/40";
}

function setPreset(type) {
    const promptInput = document.getElementById('prompt-input');
    if (promptInput && PRESETS[type]) {
        promptInput.value = PRESETS[type];
        compilePrompt();
    }
}

async function compilePrompt() {
    const promptInput = document.getElementById('prompt-input');
    const promptText = (promptInput && promptInput.value.trim()) || "Perform a Full Adder sum operation for 3 inputs A, B, and C.";
    const btn = document.getElementById('compile-btn');
    
    if (btn) {
        btn.disabled = true;
        btn.innerHTML = `<svg class="w-5 h-5 animate-spin" fill="none" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path></svg> Synthesizing...`;
    }
    
    try {
        const data = await API.compile(promptText);
        
        if (data && data.mux_bits) {
            window.currentMuxBits = data.mux_bits;
            
            // Format minterms display cleanly without throwing errors
            let mintermsDisplay = "";
            if (Array.isArray(data.minterms)) {
                mintermsDisplay = "Σ m(" + data.minterms.join(', ') + ")";
            } else if (typeof data.minterms === 'string') {
                mintermsDisplay = (data.minterms.startsWith('Σ') || data.minterms.startsWith('∑')) 
                    ? data.minterms 
                    : "Σ m(" + data.minterms + ")";
            } else if (data.minterms_str) {
                mintermsDisplay = data.minterms_str;
            } else {
                const active = [];
                window.currentMuxBits.forEach((b, idx) => { if (b === 1) active.push(idx); });
                mintermsDisplay = "Σ m(" + active.join(', ') + ")";
            }
            
            const minEl = document.getElementById('minterms-text');
            if (minEl) minEl.innerText = mintermsDisplay;
            
            const sopEl = document.getElementById('sop-text');
            if (sopEl) sopEl.innerText = data.sop || "0";
            
            const reasoningEl = document.getElementById('reasoning-text');
            if (reasoningEl) {
                const engineTag = data.engine_used ? `[${data.engine_used}]\n` : '';
                reasoningEl.innerText = engineTag + (data.reasoning || '');
            }
            
            renderTruthTableAndKMap(window.currentMuxBits);
            updateTestingPanel();
        }
    } catch (e) {
        console.error("Compilation error:", e);
        alert("Compilation failed: " + e.message);
    } finally {
        if (btn) {
            btn.disabled = false;
            btn.innerHTML = `<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path></svg> Compile to IC 74151`;
        }
    }
}

function downloadInoFile() {
    const codeEl = document.querySelector('pre code');
    if (!codeEl) return;
    const code = codeEl.innerText;
    const blob = new Blob([code], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = "silicon_copilot_esp32.ino";
    a.click();
    URL.revokeObjectURL(url);
}

function copyInoCode() {
    const codeEl = document.querySelector('pre code');
    if (!codeEl) return;
    navigator.clipboard.writeText(codeEl.innerText).then(() => {
        alert("ESP32 .ino firmware code copied to clipboard!");
    }).catch(err => {
        console.error("Clipboard copy failed:", err);
    });
}

// Initial view boot
document.addEventListener('DOMContentLoaded', async () => {
    try {
        // Fetch current active logic from backend
        const initial = await API.getState();
        if (initial && initial.mux_bits) {
            window.currentMuxBits = initial.mux_bits;
            if (document.getElementById('sop-text')) {
                document.getElementById('sop-text').innerText = initial.sop || "(A & B) | (A & C) | (B & C)";
            }
            if (document.getElementById('minterms-text')) {
                document.getElementById('minterms-text').innerText = initial.minterms_str || "Σ m(3, 5, 6, 7)";
            }
            if (document.getElementById('reasoning-text')) {
                document.getElementById('reasoning-text').innerText = `[${initial.engine_used}]\n${initial.reasoning}`;
            }
        }
    } catch (e) {
        console.warn("Using offline default initial hardware state:", e);
    }
    
    renderTruthTableAndKMap(window.currentMuxBits);
    updateTestingPanel();
});

