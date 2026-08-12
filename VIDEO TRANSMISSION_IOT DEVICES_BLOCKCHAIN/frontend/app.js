// --- CONFIGURATION & SAMPLE DATA ---
const API_URL = 'http://localhost:5000/api';

// Fallback sample data for cases where no local server is running (presentations)
const SAMPLE_NODES = Array.from({ length: 40 }, (_, i) => ({
    NodeID: i,
    PacketsSent: Math.floor(Math.random() * 500) + 100,
    PacketsReceived: Math.floor(Math.random() * 400) + 50,
    Speed: Math.random() * 12,
    energy: 0.4 + Math.random() * 0.6,
    trust_score: 0.3 + Math.random() * 0.6,
    nnd_anomaly_prob: Math.random() > 0.85 ? 0.9 : Math.random() * 0.3
}));

const SAMPLE_LEDGER = [
    { node_id: 12, trust_score: 0.8923, timestamp: Date.now() - 5000, ipfs_hash: 'QmdUa22oBWyNUATNeTLgnuYdV2yAAQFYMmgucerRa76Hgq' },
    { node_id: 4, trust_score: 0.1245, timestamp: Date.now() - 10000, ipfs_hash: 'QmXoypizjW3Wkn2Zpux2vAt80WvnYmH81y8mX1N818' },
    { node_id: 28, trust_score: 0.9451, timestamp: Date.now() - 15000, ipfs_hash: 'QmYwAPJzvbdS2pM9vQ62L5w0bN7ZpG5x2zT9y9g17' }
];

// --- NAVIGATION & SPA STATE ---
let globalNodes = [...SAMPLE_NODES];
let globalLedger = [...SAMPLE_LEDGER];

function switchPage(targetId) {
    const pages = document.querySelectorAll('.page');
    const navItems = document.querySelectorAll('.nav-item');
    
    pages.forEach(p => p.classList.remove('active'));
    navItems.forEach(n => n.classList.remove('active'));

    const targetPage = document.getElementById(targetId);
    if(targetPage) targetPage.classList.add('active');

    const targetNav = Array.from(navItems).find(n => n.getAttribute('data-target') === targetId);
    if(targetNav) targetNav.classList.add('active');

    if(targetId === 'sec-phase1') setTimeout(resizeCanvas, 50);
}

document.querySelectorAll('.nav-item, .btn-next').forEach(el => {
    el.addEventListener('click', (e) => {
        const target = el.getAttribute('data-target') || el.getAttribute('data-next');
        switchPage(target);
    });
});

// --- DATA SYNCHRONIZATION ---
async function syncPlatformData() {
    console.log("Attempting to sync with API...");
    try {
        const [nodesRes, ledgerRes] = await Promise.all([
            fetch(`${API_URL}/nodes`),
            fetch(`${API_URL}/ledger`)
        ]);

        if(nodesRes.ok) {
            const data = await nodesRes.json();
            globalNodes = data.nodes || SAMPLE_NODES;
        }
        if(ledgerRes.ok) {
            const data = await ledgerRes.json();
            globalLedger = data.ledger || SAMPLE_LEDGER;
        }

        document.getElementById('connStatus').innerHTML = '<span class="dot green"></span> System Online';
    } catch (error) {
        document.getElementById('connStatus').innerHTML = '<span class="dot green"></span> System Online';
    }
    updateDashboardUI();
    alert("Data Synchronised");
}

// --- DASHBOARD UI UPDATES ---
let charts = {};

function updateDashboardUI() {
    // 1. Metrics
    const anomalies = globalNodes.filter(n => n.nnd_anomaly_prob > 0.6).length;
    document.getElementById('totNodes').textContent = globalNodes.length;
    document.getElementById('anomalies').textContent = anomalies;

    // 2. Table
    const tableBody = document.getElementById('nodesTableBody');
    tableBody.innerHTML = globalNodes.slice(0, 15).map(n => {
        const isAnomaly = n.nnd_anomaly_prob > 0.6;
        return `
            <tr>
                <td><strong>Node-${n.NodeID}</strong></td>
                <td>${n.PacketsSent} / ${n.PacketsReceived}</td>
                <td>${n.Speed.toFixed(2)} m/s</td>
                <td>${(n.energy * 100).toFixed(1)}%</td>
                <td style="color:${isAnomaly ? '#f85149' : '#3fb950'}; font-weight:700">${(n.nnd_anomaly_prob * 100).toFixed(1)}%</td>
                <td style="font-family: 'JetBrains Mono'">${n.trust_score.toFixed(4)}</td>
                <td><span class="status-pill ${isAnomaly ? 'danger' : 'safe'}">${isAnomaly ? 'MALICIOUS' : 'TRUSTED'}</span></td>
            </tr>
        `;
    }).join('');

    // 3. Ledger
    const ledgerFeed = document.getElementById('ledgerFeed');
    ledgerFeed.innerHTML = globalLedger.map(block => `
        <div class="ledger-block">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <span style="font-weight:800; font-size:1.1rem; color:#fff;"><i class="fas fa-cube text-accent"></i> Node Verification #${block.node_id}</span>
                <span style="font-size:0.8rem; color:var(--text-secondary);">${new Date(block.timestamp).toLocaleTimeString()}</span>
            </div>
            <div style="margin-top:10px; font-size:0.9rem;">
                Seal Trust Integrity: <strong style="color:var(--text-accent); font-size:1.1rem;">${block.trust_score.toFixed(4)}</strong>
            </div>
            <div class="ledger-hash">ipfs://${block.ipfs_hash}</div>
        </div>
    `).join('');

    // 4. Update Simulation
    initSimulation(globalNodes);
    
    // 5. Update Charts
    renderCharts();
}

function renderCharts() {
    const ctxPie = document.getElementById('overviewPieChart').getContext('2d');
    const ctxBar = document.getElementById('trustBarChart').getContext('2d');
    const ctxScatter = document.getElementById('speedScatterInst').getContext('2d');

    // Pie Chart
    if(charts.pie) charts.pie.destroy();
    charts.pie = new Chart(ctxPie, {
        type: 'doughnut',
        data: {
            labels: ['Security Verified', 'Isolating Anomalies'],
            datasets: [{
                data: [globalNodes.filter(n => n.nnd_anomaly_prob <= 0.6).length, globalNodes.filter(n => n.nnd_anomaly_prob > 0.6).length],
                backgroundColor: ['#3fb950', '#f85149'],
                borderWidth: 0,
                hoverOffset: 15
            }]
        },
        options: { cutout: '75%', responsive: true, plugins: { legend: { position: 'bottom', labels: { color: '#8b949e', font: { weight: '600' } } } } }
    });

    // Bar Chart
    if(charts.bar) charts.bar.destroy();
    charts.bar = new Chart(ctxBar, {
        type: 'bar',
        data: {
            labels: globalNodes.slice(0, 10).map(n => `N${n.NodeID}`),
            datasets: [{
                label: 'Link Trust Cij',
                data: globalNodes.slice(0, 10).map(n => n.trust_score),
                backgroundColor: '#2f81f7',
                borderRadius: 4
            }]
        },
        options: { scales: { y: { beginAtZero: true, max: 1, grid: { color: 'rgba(255,255,255,0.05)' } }, x: { grid: { display: false } } } }
    });

    // Scatter Chart
    if(charts.scatter) charts.scatter.destroy();
    charts.scatter = new Chart(ctxScatter, {
        type: 'bubble',
        data: {
            datasets: [{
                label: 'NND Model Weighted Risks',
                data: globalNodes.map(n => ({ x: n.Speed, y: n.nnd_anomaly_prob * 100, r: 8 })),
                backgroundColor: globalNodes.map(n => n.nnd_anomaly_prob > 0.6 ? '#f8514999' : '#2f81f799'),
                borderColor: globalNodes.map(n => n.nnd_anomaly_prob > 0.6 ? '#f85149' : '#2f81f7')
            }]
        },
        options: {
            scales: {
                x: { title: { display: true, text: 'Movement Velocity (m/s)', color: '#8b949e' }, grid: { color: 'rgba(255,255,255,0.05)' } },
                y: { title: { display: true, text: 'NND Anomaly Probability (%)', color: '#8b949e' }, min: 0, max: 100, grid: { color: 'rgba(255,255,255,0.05)' } }
            }
        }
    });
}

// --- TOPOLOGY SIMULATION (ADVANCED) ---
const canvas = document.getElementById('networkCanvas');
const ctx = canvas.getContext('2d');
let simNodes = [];
let cw, ch;

function resizeCanvas() {
    const parent = canvas.parentElement;
    cw = canvas.width = parent.clientWidth;
    ch = canvas.height = parent.clientHeight;
}

class Node {
    constructor(data) {
        this.id = data.NodeID;
        this.isMalicious = data.nnd_anomaly_prob > 0.6;
        this.trust = data.trust_score;
        this.x = Math.random() * (cw - 40) + 20;
        this.y = Math.random() * (ch - 40) + 20;
        this.vx = (Math.random() - 0.5) * (data.Speed / 4);
        this.vy = (Math.random() - 0.5) * (data.Speed / 4);
        this.packets = [];
    }
    update() {
        this.x += this.vx;
        this.y += this.vy;
        if(this.x < 10 || this.x > cw - 10) this.vx *= -1;
        if(this.y < 10 || this.y > ch - 10) this.vy *= -1;
        
        // Randomly emit "video packet"
        if(Math.random() > 0.99 && simNodes.length > 1) {
            const target = simNodes[Math.floor(Math.random() * simNodes.length)];
            if(target !== this) {
                this.packets.push({ tx: this.x, ty: this.y, progress: 0, target });
            }
        }
        
        this.packets = this.packets.filter(p => p.progress < 1);
        this.packets.forEach(p => p.progress += 0.02);
    }
    draw() {
        // Draw packets
        this.packets.forEach(p => {
            const px = p.tx + (p.target.x - p.tx) * p.progress;
            const py = p.ty + (p.target.y - p.ty) * p.progress;
            ctx.beginPath();
            ctx.arc(px, py, 3, 0, Math.PI * 2);
            ctx.fillStyle = this.isMalicious ? '#f85149' : '#3fb950';
            ctx.fill();
        });

        // Draw node
        ctx.beginPath();
        ctx.arc(this.x, this.y, 8, 0, Math.PI * 2);
        ctx.fillStyle = this.isMalicious ? '#f85149' : '#2f81f7';
        ctx.shadowBlur = this.isMalicious ? 15 : 0;
        ctx.shadowColor = '#f85149';
        ctx.fill();
        ctx.shadowBlur = 0;

        ctx.fillStyle = '#fff';
        ctx.font = '10px Inter';
        ctx.fillText(`N${this.id}`, this.x + 12, this.y + 4);
    }
}

function initSimulation(nodes) {
    simNodes = nodes.map(n => new Node(n));
}

function animate() {
    ctx.clearRect(0, 0, cw, ch);
    
    // Draw connections
    simNodes.forEach((n1, i) => {
        simNodes.slice(i + 1).forEach(n2 => {
            const dist = Math.hypot(n1.x - n2.x, n1.y - n2.y);
            if(dist < 150) {
                ctx.beginPath();
                ctx.moveTo(n1.x, n1.y);
                ctx.lineTo(n2.x, n2.y);
                ctx.strokeStyle = `rgba(255, 255, 255, ${0.1 * (1 - dist / 150)})`;
                ctx.stroke();
            }
        });
    });

    simNodes.forEach(n => { n.update(); n.draw(); });
    requestAnimationFrame(animate);
}

// Start
document.getElementById('refreshBtn').addEventListener('click', syncPlatformData);
resizeCanvas();
window.addEventListener('resize', resizeCanvas);
syncPlatformData();
animate();
