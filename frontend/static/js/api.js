// frontend/static/js/api.js
// Handles all communication with the FastAPI backend

const API = {
    // Compile natural language prompt to IC 74151 MUX logic
    async compile(promptText) {
        const response = await fetch('/compile', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ prompt: promptText })
        });
        if (!response.ok) {
            throw new Error(`HTTP error ${response.status}`);
        }
        return await response.json();
    },

    // Get current hardware and minterm state
    async getState() {
        const response = await fetch('/api/state');
        if (!response.ok) {
            throw new Error(`HTTP error ${response.status}`);
        }
        return await response.json();
    },

    // Push physical/virtual switch states to backend
    async sendSwitchState(switchesArray) {
        const response = await fetch('/api/switch', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ switches: switchesArray })
        });
        if (!response.ok) {
            throw new Error(`HTTP error ${response.status}`);
        }
        return await response.json();
    }
};

