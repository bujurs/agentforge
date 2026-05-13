// AgentForge Dashboard JavaScript

// State
let agents = [];
let events = [];
let ws = null;

// Agent presets with colors
const agentPresets = {
    researcher: { color: 'from-blue-500 to-cyan-500', icon: '🔍', status: 'idle' },
    coder: { color: 'from-purple-500 to-pink-500', icon: '💻', status: 'idle' },
    reviewer: { color: 'from-green-500 to-emerald-500', icon: '📝', status: 'idle' },
    executor: { color: 'from-orange-500 to-red-500', icon: '⚡', status: 'idle' },
};

// Demo agents
const demoAgents = [
    { id: 'agent-001', name: 'Atlas', role: 'Research Analyst', preset: 'researcher', state: 'idle', iterations: 0, memory_size: 12 },
    { id: 'agent-002', name: 'Nexus', role: 'Software Engineer', preset: 'coder', state: 'executing', iterations: 3, memory_size: 28 },
    { id: 'agent-003', name: 'Sentinel', role: 'Code Reviewer', preset: 'reviewer', state: 'thinking', iterations: 1, memory_size: 8 },
    { id: 'agent-004', name: 'Forge', role: 'Task Executor', preset: 'executor', state: 'completed', iterations: 5, memory_size: 45 },
];

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    agents = demoAgents;
    renderAgents();
    renderWorkflowTasks();
    initCharts();
    renderDemoEvents();
    connectWebSocket();
});

// Render agent cards
function renderAgents() {
    const grid = document.getElementById('agents-grid');
    grid.innerHTML = agents.map(agent => {
        const preset = agentPresets[agent.preset] || agentPresets.researcher;
        return `
            <div class="agent-card bg-forge-bg border border-forge-border rounded-lg p-4 fade-in">
                <div class="flex items-center justify-between mb-3">
                    <div class="flex items-center space-x-2">
                        <div class="w-8 h-8 bg-gradient-to-br ${preset.color} rounded-lg flex items-center justify-center text-lg">
                            ${preset.icon}
                        </div>
                        <div>
                            <div class="font-medium text-sm">${agent.name}</div>
                            <div class="text-xs text-forge-muted">${agent.role}</div>
                        </div>
                    </div>
                    <span class="status-dot status-${agent.state}"></span>
                </div>
                <div class="grid grid-cols-3 gap-2 text-xs">
                    <div class="text-center">
                        <div class="text-forge-muted">State</div>
                        <div class="font-mono text-forge-accent">${agent.state}</div>
                    </div>
                    <div class="text-center">
                        <div class="text-forge-muted">Iters</div>
                        <div class="font-mono">${agent.iterations}</div>
                    </div>
                    <div class="text-center">
                        <div class="text-forge-muted">Memory</div>
                        <div class="font-mono">${agent.memory_size}</div>
                    </div>
                </div>
                <div class="mt-3 flex space-x-2">
                    <button onclick="runAgent('${agent.id}')" class="flex-1 py-1.5 bg-forge-accent/20 text-forge-accent rounded text-xs hover:bg-forge-accent/30 transition">
                        Run
                    </button>
                    <button onclick="pauseAgent('${agent.id}')" class="flex-1 py-1.5 bg-forge-warning/20 text-forge-warning rounded text-xs hover:bg-forge-warning/30 transition">
                        Pause
                    </button>
                </div>
            </div>
        `;
    }).join('');
}

// Render workflow tasks
function renderWorkflowTasks() {
    const container = document.getElementById('workflow-tasks');
    const tasks = [
        { title: 'Research Phase', status: 'completed', agent: 'Atlas', duration: '2.3s' },
        { title: 'Code Generation', status: 'running', agent: 'Nexus', duration: '1.8s' },
        { title: 'Code Review', status: 'pending', agent: 'Sentinel', duration: '-' },
        { title: 'Test Execution', status: 'pending', agent: 'Forge', duration: '-' },
    ];

    container.innerHTML = tasks.map((task, i) => `
        <div class="flex items-center justify-between p-3 bg-forge-bg rounded-lg border border-forge-border">
            <div class="flex items-center space-x-3">
                <div class="w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold ${
                    task.status === 'completed' ? 'bg-forge-success/20 text-forge-success' :
                    task.status === 'running' ? 'bg-forge-accent/20 text-forge-accent' :
                    'bg-forge-border text-forge-muted'
                }">${i + 1}</div>
                <div>
                    <div class="text-sm font-medium">${task.title}</div>
                    <div class="text-xs text-forge-muted">${task.agent} · ${task.duration}</div>
                </div>
            </div>
            <span class="text-xs px-2 py-1 rounded ${
                task.status === 'completed' ? 'bg-forge-success/20 text-forge-success' :
                task.status === 'running' ? 'bg-forge-accent/20 text-forge-accent pulse' :
                'bg-forge-border text-forge-muted'
            }">${task.status}</span>
        </div>
    `).join('');
}

// Initialize charts
function initCharts() {
    // Duration chart
    const durationCtx = document.getElementById('durationChart').getContext('2d');
    new Chart(durationCtx, {
        type: 'line',
        data: {
            labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            datasets: [{
                label: 'Avg Duration (s)',
                data: [2.1, 1.8, 2.5, 1.9, 2.2, 1.7, 2.0],
                borderColor: '#6366f1',
                backgroundColor: 'rgba(99, 102, 241, 0.1)',
                tension: 0.4,
                fill: true,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { color: '#1e1e2e' }, ticks: { color: '#64748b' } },
                y: { grid: { color: '#1e1e2e' }, ticks: { color: '#64748b' } },
            }
        }
    });

    // Tokens chart
    const tokensCtx = document.getElementById('tokensChart').getContext('2d');
    new Chart(tokensCtx, {
        type: 'bar',
        data: {
            labels: ['Atlas', 'Nexus', 'Sentinel', 'Forge'],
            datasets: [{
                label: 'Tokens Used',
                data: [12400, 18200, 8600, 9000],
                backgroundColor: [
                    'rgba(59, 130, 246, 0.5)',
                    'rgba(168, 85, 247, 0.5)',
                    'rgba(34, 197, 94, 0.5)',
                    'rgba(249, 115, 22, 0.5)',
                ],
                borderColor: [
                    '#3b82f6',
                    '#a855f7',
                    '#22c55e',
                    '#f97316',
                ],
                borderWidth: 1,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { color: '#1e1e2e' }, ticks: { color: '#64748b' } },
                y: { grid: { color: '#1e1e2e' }, ticks: { color: '#64748b' } },
            }
        }
    });
}

// Render demo events
function renderDemoEvents() {
    const feed = document.getElementById('event-feed');
    const demoEvents = [
        { type: 'agent.completed', agent: 'Atlas', message: 'Research phase complete — 5 sources analyzed', time: '2s ago' },
        { type: 'agent.tool_used', agent: 'Nexus', message: 'Used web_search tool', time: '5s ago' },
        { type: 'agent.started', agent: 'Sentinel', message: 'Starting code review pipeline', time: '8s ago' },
        { type: 'workflow.group_started', agent: 'System', message: 'Executing parallel group #2', time: '12s ago' },
        { type: 'agent.completed', agent: 'Forge', message: 'Task execution complete — 0 errors', time: '15s ago' },
        { type: 'task.submitted', agent: 'User', message: 'New task: "Analyze security vulnerabilities"', time: '20s ago' },
        { type: 'agent.tool_used', agent: 'Atlas', message: 'Used code_execution tool', time: '25s ago' },
        { type: 'workflow.started', agent: 'System', message: 'Workflow "Code Review Pipeline" started', time: '30s ago' },
    ];

    feed.innerHTML = demoEvents.map(event => `
        <div class="flex items-start space-x-2 p-2 rounded hover:bg-forge-bg transition fade-in">
            <span class="text-xs mt-0.5">${
                event.type.includes('completed') ? '✅' :
                event.type.includes('started') ? '🚀' :
                event.type.includes('tool') ? '🔧' :
                event.type.includes('task') ? '📋' : '📡'
            }</span>
            <div class="flex-1 min-w-0">
                <div class="text-xs font-medium">${event.agent}</div>
                <div class="text-xs text-forge-muted truncate">${event.message}</div>
            </div>
            <span class="text-xs text-forge-muted whitespace-nowrap">${event.time}</span>
        </div>
    `).join('');

    // Add messages
    const msgFeed = document.getElementById('message-feed');
    const messages = [
        { from: 'Atlas', to: 'Nexus', msg: 'Research complete. Key findings: Use async patterns for 3x throughput.' },
        { from: 'Nexus', to: 'Sentinel', msg: 'Code ready for review. 142 lines across 3 modules.' },
        { from: 'Sentinel', to: 'Forge', msg: 'Review passed (8.5/10). Ready for test execution.' },
    ];

    msgFeed.innerHTML = messages.map(m => `
        <div class="p-2 bg-forge-bg rounded border border-forge-border text-xs fade-in">
            <span class="text-forge-accent font-medium">${m.from}</span>
            <span class="text-forge-muted"> → </span>
            <span class="text-forge-accent2 font-medium">${m.to}</span>
            <div class="mt-1 text-forge-muted">${m.msg}</div>
        </div>
    `).join('');
}

// WebSocket connection
function connectWebSocket() {
    try {
        ws = new WebSocket(`ws://${window.location.host}/ws/agents`);
        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            addEvent(data);
        };
        ws.onclose = () => setTimeout(connectWebSocket, 3000);
    } catch (e) {
        console.log('WebSocket not available, using polling');
    }
}

// Add event to feed
function addEvent(event) {
    const feed = document.getElementById('event-feed');
    const eventHtml = `
        <div class="flex items-start space-x-2 p-2 rounded hover:bg-forge-bg transition fade-in">
            <span class="text-xs mt-0.5">📡</span>
            <div class="flex-1 min-w-0">
                <div class="text-xs font-medium">${event.agent || 'System'}</div>
                <div class="text-xs text-forge-muted truncate">${event.message || event.type}</div>
            </div>
            <span class="text-xs text-forge-muted">now</span>
        </div>
    `;
    feed.insertAdjacentHTML('afterbegin', eventHtml);
}

// Interactive functions
async function runAgent(agentId) {
    const agent = agents.find(a => a.id === agentId);
    if (agent) {
        agent.state = 'executing';
        renderAgents();
        addEvent({ agent: agent.name, message: 'Agent started execution', type: 'agent.started' });
        
        // Simulate completion
        setTimeout(() => {
            agent.state = 'completed';
            agent.iterations += 1;
            renderAgents();
            addEvent({ agent: agent.name, message: 'Agent completed task successfully', type: 'agent.completed' });
        }, 2000);
    }
}

function pauseAgent(agentId) {
    const agent = agents.find(a => a.id === agentId);
    if (agent) {
        agent.state = agent.state === 'paused' ? 'idle' : 'paused';
        renderAgents();
    }
}

async function createAgent() {
    const name = prompt('Agent name:');
    if (!name) return;
    
    const preset = prompt('Preset (researcher/coder/reviewer/executor):', 'researcher');
    if (!preset) return;
    
    const newAgent = {
        id: `agent-${Date.now().toString(36)}`,
        name: name,
        role: agentPresets[preset] ? preset.charAt(0).toUpperCase() + preset.slice(1) + ' Agent' : 'Custom Agent',
        preset: preset,
        state: 'idle',
        iterations: 0,
        memory_size: 0,
    };
    
    agents.push(newAgent);
    renderAgents();
    addEvent({ agent: name, message: `New ${preset} agent created`, type: 'agent.created' });
}

async function submitTask() {
    const title = document.getElementById('task-title').value;
    const description = document.getElementById('task-description').value;
    const agent = document.getElementById('task-agent').value;
    
    if (!title) {
        alert('Please enter a task title');
        return;
    }
    
    addEvent({ agent: 'User', message: `Task submitted: "${title}"`, type: 'task.submitted' });
    
    // Clear inputs
    document.getElementById('task-title').value = '';
    document.getElementById('task-description').value = '';
    
    // Simulate task execution
    setTimeout(() => {
        const assignedAgent = agent || 'Atlas';
        addEvent({ agent: assignedAgent, message: `Working on: "${title}"`, type: 'agent.started' });
        
        setTimeout(() => {
            addEvent({ agent: assignedAgent, message: `Completed: "${title}"`, type: 'agent.completed' });
        }, 1500);
    }, 500);
}

async function executeWorkflow() {
    const select = document.getElementById('workflow-select');
    const template = select.value;
    
    addEvent({ agent: 'System', message: `Workflow "${template}" started`, type: 'workflow.started' });
    
    // Simulate workflow steps
    const steps = ['Research', 'Analysis', 'Generation', 'Review'];
    steps.forEach((step, i) => {
        setTimeout(() => {
            addEvent({ agent: 'System', message: `${step} phase executing...`, type: 'workflow.group_started' });
        }, i * 1500);
    });
    
    setTimeout(() => {
        addEvent({ agent: 'System', message: 'Workflow completed successfully!', type: 'workflow.completed' });
    }, steps.length * 1500);
}

async function runDemo() {
    addEvent({ agent: 'System', message: '🎬 Running full demo sequence...', type: 'workflow.started' });
    
    // Step 1: Create agents
    setTimeout(() => {
        agents.forEach(a => a.state = 'idle');
        renderAgents();
        addEvent({ agent: 'System', message: '4 agents initialized', type: 'agent.created' });
    }, 500);
    
    // Step 2: Start research
    setTimeout(() => {
        agents[0].state = 'executing';
        renderAgents();
        addEvent({ agent: 'Atlas', message: 'Starting web research...', type: 'agent.started' });
    }, 1500);
    
    // Step 3: Research complete, start coding
    setTimeout(() => {
        agents[0].state = 'completed';
        agents[1].state = 'executing';
        renderAgents();
        addEvent({ agent: 'Atlas', message: 'Research complete. Passing to Nexus.', type: 'agent.completed' });
        addEvent({ agent: 'Nexus', message: 'Generating code based on research...', type: 'agent.started' });
    }, 3000);
    
    // Step 4: Code complete, review
    setTimeout(() => {
        agents[1].state = 'completed';
        agents[2].state = 'executing';
        renderAgents();
        addEvent({ agent: 'Nexus', message: 'Code generated. 142 lines, 3 modules.', type: 'agent.completed' });
        addEvent({ agent: 'Sentinel', message: 'Starting code review...', type: 'agent.started' });
    }, 4500);
    
    // Step 5: Review complete, execute tests
    setTimeout(() => {
        agents[2].state = 'completed';
        agents[3].state = 'executing';
        renderAgents();
        addEvent({ agent: 'Sentinel', message: 'Review passed (8.5/10). Forwarding to Forge.', type: 'agent.completed' });
        addEvent({ agent: 'Forge', message: 'Running test suite...', type: 'agent.started' });
    }, 6000);
    
    // Step 6: All done
    setTimeout(() => {
        agents[3].state = 'completed';
        renderAgents();
        addEvent({ agent: 'Forge', message: 'All 12 tests passing. Pipeline complete!', type: 'agent.completed' });
        addEvent({ agent: 'System', message: '✅ Demo workflow completed successfully!', type: 'workflow.completed' });
    }, 7500);
}
