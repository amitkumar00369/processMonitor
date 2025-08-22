const API_BASE = "http://127.0.0.1:8001/api/v1"; // adjust if needed
const hostSelect = document.getElementById('hostSelect');
const meta = document.getElementById('meta');
const treeEl = document.getElementById('tree');
const refreshBtn = document.getElementById('refreshBtn');
const searchInput = document.getElementById('search');
const autoRefresh = document.getElementById('autoRefresh');
let timer = null;

async function fetchJSON(url) {
    console.log("Fetching:", url);  // debug
    const res = await fetch(url);
    if (!res.ok) throw new Error(await res.text());
    return res.json();
}

function buildHierarchy(processes) {
    const byPid = new Map();
    const roots = [];
    processes.forEach(p => { byPid.set(p.pid, { ...p, children: [] }); });
    processes.forEach(p => {
        if (p.ppid && byPid.has(p.ppid)) {
            byPid.get(p.ppid).children.push(byPid.get(p.pid));
        } else {
            roots.push(byPid.get(p.pid));
        }
    });
    function sortTree(list) {
        list.sort((a, b) => a.pid - b.pid);
        list.forEach(n => sortTree(n.children));
    }
    sortTree(roots);
    return roots;
}

function fmtBytes(n) {
    if (n == null) return "-";
    const units = ['B', 'KB', 'MB', 'GB', 'TB'];
    let i = 0; let v = n;
    while (v >= 1024 && i < units.length - 1) { v /= 1024; i++; }
    return v.toFixed(1) + " " + units[i];
}
function fmtPct(x) { return (x == null || Number.isNaN(x)) ? "-" : x.toFixed(1) + "%"; }

function renderTree(roots, q) {
    treeEl.innerHTML = '';
    const ql = (q || '').trim().toLowerCase();

    function createNode(n) {
        const li = document.createElement('li');
        li.className = 'node';

        const row = document.createElement('div');
        row.className = 'row';

        const toggle = document.createElement('span');
        toggle.className = 'toggle';
        toggle.textContent = n.children.length ? '▸' : '·';

        const title = document.createElement('span');
        title.innerHTML = `[${n.pid}] ${n.name} <span class="dim">(ppid: ${n.ppid ?? '-'})</span>`;

        const cpu = document.createElement('span');
        cpu.className = 'cpu';
        cpu.textContent = `CPU ${fmtPct(n.cpu_percent)}`;
        const mem = document.createElement('span');
        mem.className = 'mem';
        mem.textContent = `RSS ${fmtBytes(n.mem_rss)} (${fmtPct(n.mem_percent)})`;

        row.append(toggle, title, cpu, mem);

        const children = document.createElement('ul');
        children.className = 'children hidden';

        n.children.forEach(c => children.appendChild(createNode(c)));

        if (n.children.length) {
            toggle.addEventListener('click', () => {
                const opened = !children.classList.contains('hidden');
                if (opened) {
                    children.classList.add('hidden');
                    toggle.textContent = '▸';
                } else {
                    children.classList.remove('hidden');
                    toggle.textContent = '▾';
                }
            });
        }

        if (ql) {
            const matches = String(n.pid).includes(ql) || (n.name || '').toLowerCase().includes(ql);
            if (matches) li.classList.add('highlight');
        }

        li.append(row, children);
        return li;
    }

    roots.forEach(r => treeEl.appendChild(createNode(r)));
}

async function loadHosts() {
    console.log("Calling /hosts...");
    const hosts = await fetchJSON(`${API_BASE}/hosts`);
    console.log("Hosts response:", hosts);

    hostSelect.innerHTML = '';
    hosts.forEach(h => {
        const opt = document.createElement('option');
        opt.value = h.hostname;
        opt.textContent = h.hostname;
        hostSelect.appendChild(opt);
    });
}

async function loadLatest() {
    const host = hostSelect.value;
    if (!host) {
        treeEl.innerHTML = '<li class="node">No host found.</li>';
        return;
    }
    const data = await fetchJSON(`${API_BASE}/latest?hostname=${encodeURIComponent(host)}`);
    console.log("Latest response:", data);

    const roots = buildHierarchy(data.processes);
    renderTree(roots, searchInput.value);
    const ts = new Date(data.created_at);
    const agentTs = data.agent_timestamp ? new Date(data.agent_timestamp) : null;
    meta.textContent = `Host: ${data.hostname} • Snapshot: ${data.snapshot_id} • Server time: ${ts.toLocaleString()}${agentTs ? ' • Agent time: ' + agentTs.toLocaleString() : ''} • Processes: ${data.processes.length}`;
}

// event bindings
refreshBtn.addEventListener('click', loadLatest);
hostSelect.addEventListener('change', loadLatest);
searchInput.addEventListener('input', () => loadLatest());
autoRefresh.addEventListener('change', () => {
    if (autoRefresh.checked) { timer = setInterval(loadLatest, 10000); }
    else { clearInterval(timer); timer = null; }
});

// single init
(async function init() {
    console.log("init started");
    try {
        await loadHosts();
        await loadLatest();
    } catch (e) {
        console.error("Init error", e);
        treeEl.innerHTML = `<li class="node">Error: ${e}</li>`;
    }
})();
