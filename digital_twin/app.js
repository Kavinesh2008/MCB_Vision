// Legacy compatibility view only: Python is the source of truth for test state.
const stages = Array.from(document.querySelectorAll('.step'));

function setText(id, value) {
    const node = document.getElementById(id);
    if (node) node.textContent = value;
}

function renderPythonState(state) {
    setText('contactorStatus', state.contactor || 'OFF');
    setText('mcbStatus', state.mcb || 'READY');
    setText('k1Value', state.contactor || 'OFF');
    setText('mcbValue', state.mcb || 'READY');
    setText('currentValue', `${Number(state.current || 0).toFixed(1)} A`);
    setText('tripValue', state.trip_time ? `${(Number(state.trip_time) * 1000).toFixed(1)} ms` : '--');
    if (state.rating != null) setText('mcbRating', `${state.rating} A`);

    const contactor = document.getElementById('contactor');
    const mcb = document.getElementById('mcb');
    const flow = document.getElementById('currentFlow');
    if (contactor) contactor.classList.toggle('active', state.contactor === 'ON');
    if (mcb) mcb.classList.toggle('tripped', state.mcb === 'TRIPPED' || state.mcb === 'NO TRIP');
    if (flow) {
        flow.classList.toggle('active', Number(state.current || 0) > 0);
        flow.innerHTML = `CURRENT FLOW: <span>${Number(state.current || 0).toFixed(1)} A</span>`;
    }
    const dot = document.querySelector('.status-dot');
    const system = document.querySelector('.system-status');
    if (system) system.lastChild.textContent = ` ${state.system || 'SYSTEM READY'}`;
    if (dot) dot.style.background = state.system === 'FAULT' || state.mcb === 'TRIPPED' ? '#ef4444' : '#22c55e';
    const activeIndex = /CURRENT|TESTING/.test(state.stage || '') ? 4 : /TRIP/.test(state.stage || '') ? 6 : -1;
    stages.forEach((step, index) => {
        step.classList.toggle('active', index === activeIndex);
        step.classList.toggle('completed', activeIndex >= 0 && index < activeIndex);
    });
}

async function readMachineState() {
    try {
        const response = await fetch(`state.json?time=${Date.now()}`, { cache: 'no-store' });
        if (!response.ok) return;
        renderPythonState(await response.json());
    } catch (_) {
        // The standalone mirror is optional. Use the unified Streamlit app for tests.
    }
}

function startTest() {
    alert('Tests run in the unified Streamlit dashboard. Open Live testing & 3D twin to start a Python simulation.');
}

function resetSystem() {
    alert('Reset the station from the unified Streamlit dashboard.');
}

readMachineState();
setInterval(readMachineState, 750);
