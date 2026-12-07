'use strict';
const $ = id => document.getElementById(id);
const ns = 'http://www.w3.org/2000/svg';
let rede, nodes, blocked = new Set(), result = null, request = 0;
const key = (a, b) => [a, b].sort().join('|');
function svg(tag, attrs, text) { const e = document.createElementNS(ns, tag); for (const [k, v] of Object.entries(attrs))
    e.setAttribute(k, v); if (text !== undefined)
    e.textContent = text; return e; }
function name(id) { return nodes[id]?.name || id; }
function toggle(a, b) { const k = key(a, b); blocked.has(k) ? blocked.delete(k) : blocked.add(k); sync(); calculate(); }
function sync() { document.querySelectorAll('#edges input').forEach(e => e.checked = blocked.has(e.value)); $('count').textContent = blocked.size; }
function render() {
    const map = $('map');
    map.replaceChildren();
    const algorithm = $('route-algorithm').value;
    const routeColor = algorithm === 'dfs' ? '#7043a1' : '#15946e';
    $('route-swatch').style.background = routeColor;
    $('route-legend').textContent = 'Rota ' + algorithm.toUpperCase();
    const path = result?.comparison?.[algorithm]?.path || [];
    const selected = new Set(path.slice(1).map((v, i) => key(path[i], v)));
    const reach = new Set(result?.reachable || rede.nodes.map(n => n.id));
    for (let x = 20; x < 620; x += 30)
        map.append(svg('line', { x1: x, y1: 0, x2: x, y2: 475, stroke: '#e5ebe5', 'stroke-width': 1 }));
    for (let y = 20; y < 475; y += 30)
        map.append(svg('line', { x1: 0, y1: y, x2: 620, y2: y, stroke: '#e5ebe5', 'stroke-width': 1 }));
    for (const e of rede.edges) {
        const a = nodes[e.a], b = nodes[e.b], k = key(e.a, e.b), closed = blocked.has(k), on = selected.has(k) && !closed;
        const g = svg('g', { tabindex: 0, role: 'button', 'aria-label': `${closed ? 'Liberar' : 'Interditar'} via ${name(e.a)} – ${name(e.b)}`, 'aria-pressed': closed, style: 'cursor:pointer' });
        const pos = { x1: a.x, y1: a.y, x2: b.x, y2: b.y };
        g.append(svg('line', { ...pos, stroke: '#fff', 'stroke-width': 18, 'stroke-linecap': 'round' }), svg('line', { ...pos, stroke: closed ? '#c64747' : on ? routeColor : '#9eafac', 'stroke-width': on ? 8 : 4, 'stroke-dasharray': closed ? '8 6' : 'none', 'stroke-linecap': 'round' }), svg('line', { ...pos, stroke: 'transparent', 'stroke-width': 24 }));
        const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
        g.append(svg('rect', { x: mx - 23, y: my - 11, width: 46, height: 20, rx: 5, fill: '#fff' }), svg('text', { x: mx, y: my + 3, 'text-anchor': 'middle', 'font-size': 11, fill: closed ? '#b8323a' : '#435b57' }, e.a + '–' + e.b));
        g.onclick = () => toggle(e.a, e.b);
        g.onkeydown = ev => { if (ev.key === 'Enter' || ev.key === ' ') {
            ev.preventDefault();
            toggle(e.a, e.b);
        } };
        map.append(g);
    }
    for (const n of rede.nodes) {
        const isOrigin = n.id === $('origin').value, isTarget = n.id === result?.destination, hospital = n.type === 'hospital';
        const fill = !reach.has(n.id) ? '#a5afad' : isOrigin ? '#2567ba' : hospital ? '#b84550' : '#355c60';
        const g = svg('g', {});
        if (isOrigin || isTarget)
            g.append(svg('circle', { cx: n.x, cy: n.y, r: 23, fill: 'none', stroke: isOrigin ? '#2567ba' : '#b84550', 'stroke-width': 2, 'stroke-dasharray': '4 3' }));
        g.append(svg('circle', { cx: n.x, cy: n.y, r: 15, fill, stroke: 'white', 'stroke-width': 3 }), svg('text', { x: n.x, y: n.y + 4, 'text-anchor': 'middle', 'font-size': 12, 'font-weight': 700, fill: '#fff' }, hospital ? '+' : n.id), svg('text', { x: n.x, y: n.y + 34, 'text-anchor': 'middle', 'font-size': 11, 'font-weight': 650, fill: '#294744' }, n.name));
        map.append(g);
    }
}
function showComparison(data) {
    for (const algorithm of ['bfs', 'dfs']) {
        const entry = data?.comparison?.[algorithm];
        $('compare-' + algorithm + '-path').textContent = entry ? (entry.path.map(name).join(' → ') || 'Sem caminho') : '—';
        $('compare-' + algorithm + '-segments').textContent = entry?.segments ?? '—';
        $('compare-' + algorithm + '-visited').textContent = entry?.visited ?? '—';
        $('compare-' + algorithm + '-time').textContent = entry ? entry.time_us.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : '—';
    }
    let summary = '—';
    if (data) {
        const b = data.comparison.bfs.segments;
        const d = data.comparison.dfs.segments;
        summary = b === null ? 'Nenhum caminho até o destino está disponível.' : b === d ? 'As duas rotas possuem o mesmo número de trechos neste cenário.' : 'BFS encontrou uma rota com ' + (d - b) + ' trecho(s) a menos que DFS.';
    }
    $('compare-summary').textContent = summary;
}
function clearResult() { showComparison(null); result = null; for (const id of ['segments', 'target', 'reachable', 'hospitals', 'path', 'dfs', 'bfs', 'levels', 'components'])
    $(id).textContent = '—'; }
async function calculate() { const seq = ++request; clearResult(); $('status').textContent = 'Calculando…'; render(); try {
    const res = await fetch('/api/rota', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ origin: $('origin').value, destination: $('destination').value, blocked: [...blocked].map(k => k.split('|')) }) });
    const data = await res.json();
    if (seq !== request)
        return;
    if (!res.ok)
        throw Error(data.error);
    result = data;
    showComparison(data);
    $('status').textContent = data.path.length ? 'Rota encontrada' : 'Sem rota disponível';
    $('segments').textContent = data.segments === null ? '—' : data.segments;
    $('target').textContent = data.path.length ? name(data.destination) : data.destination ? name(data.destination) + ' (sem rota)' : 'Nenhum hospital alcançável';
    $('reachable').textContent = `${data.reachable.length}/${rede.nodes.length}`;
    $('hospitals').textContent = data.hospitals.length + ' hospital(is) alcançável(is)';
    $('path').textContent = data.path.map(name).join(' → ') || 'Não existe caminho disponível';
    $('dfs').textContent = data.dfs_order.join(' → ') || '—';
    $('components').textContent = data.components.length + ' grupo(s): ' + data.components.map(c => '[' + c.join(', ') + ']').join(' · ');
    $('bfs').textContent = data.reachable.join(' → ');
    $('levels').textContent = Object.entries(data.levels).map(([v, l]) => `${v}: ${l}`).join(' · ');
    render();
}
catch (e) {
    if (seq === request)
        $('status').textContent = 'Erro: ' + e.message;
} }
async function init() { try {
    const res = await fetch('/api/rede');
    if (!res.ok)
        throw Error('Falha ao carregar rede');
    rede = await res.json();
    nodes = Object.fromEntries(rede.nodes.map(n => [n.id, n]));
    for (const n of rede.nodes) {
        $('origin').add(new Option(n.name, n.id));
        if (n.type === 'hospital')
            $('destination').add(new Option(n.name, n.id));
    }
    for (const e of rede.edges) {
        const label = document.createElement('label'), input = document.createElement('input');
        input.type = 'checkbox';
        input.value = key(e.a, e.b);
        input.onchange = () => toggle(e.a, e.b);
        label.append(input, document.createTextNode(`${e.a}–${e.b}`));
        $('edges').append(label);
    }
    $('route-algorithm').onchange = render;
    $('calculate').onclick = calculate;
    $('reset').onclick = () => { blocked.clear(); sync(); calculate(); };
    $('origin').onchange = calculate;
    $('destination').onchange = calculate;
    await calculate();
}
catch (e) {
    $('status').textContent = e.message;
} }
init();
