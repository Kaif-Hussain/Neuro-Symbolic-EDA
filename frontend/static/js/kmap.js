// frontend/static/js/kmap.js
// Handles rendering the Karnaugh Map (K-Map) and the Truth Table

const PIN_MAPPINGS = [
    "Pin 4 (D0)",
    "Pin 3 (D1)",
    "Pin 2 (D2)",
    "Pin 1 (D3)",
    "Pin 15 (D4)",
    "Pin 14 (D5)",
    "Pin 13 (D6)",
    "Pin 12 (D7)"
];

function renderTruthTableAndKMap(bits) {
    const tbody = document.getElementById('truth-table-body');
    if (!tbody) return;
    tbody.innerHTML = '';
    
    for (let i = 0; i < 8; i++) {
        const bin = i.toString(2).padStart(3, '0');
        const isHigh = bits[i] === 1;
        
        // Update K-map cell
        const kmapCell = document.getElementById(`kmap-m${i}`);
        if (kmapCell) {
            kmapCell.className = isHigh 
                ? "p-3 text-emerald-400 font-bold bg-emerald-500/10 border border-emerald-500/20" 
                : "p-3 text-slate-400 font-bold";
            kmapCell.innerHTML = `${bits[i]} <span class="block text-[10px] ${isHigh ? 'text-emerald-500 font-normal' : 'text-slate-600 font-normal'}">m${i}</span>`;
        }

        // Append Truth Table Row
        tbody.innerHTML += `
            <tr class="hover:bg-slate-900/60 transition-all ${isHigh ? 'bg-cyan-500/5' : ''}">
                <td class="p-2.5 font-bold text-cyan-300">m${i}</td>
                <td class="p-2.5 text-slate-300">${bin}</td>
                <td class="p-2.5 text-slate-400">${PIN_MAPPINGS[i]}</td>
                <td class="p-2.5 text-center font-bold ${isHigh ? 'text-emerald-400' : 'text-slate-500'}">${bits[i]}</td>
            </tr>
        `;
    }
}

