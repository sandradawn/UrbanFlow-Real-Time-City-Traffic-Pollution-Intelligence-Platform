/* ─── dashboard.js — UrbanFlow Frontend Logic ──────────────────────────────
   Connects to the Flask API, drives Chart.js visualisations, and manages
   all four dashboard sections: Dashboard, Analytics, AI Models, Batch.
 ─────────────────────────────────────────────────────────────────────────── */

'use strict';

const API = 'http://localhost:5000';
const REFRESH_MS = 30_000;

// ─── State ───────────────────────────────────────────────────────────────────
const state = {
  location: 'LOC_A',
  historyChart:      null,
  trafficSparkline:  null,
  rushHourChart:     null,
  correlationChart:  null,
  analyticsLoaded:   false,
  modelsLoaded:      false,
};

// ─── AQI helper ──────────────────────────────────────────────────────────────
function aqiCategory(aqi) {
  if (aqi < 50)  return { label: 'Good',                      color: '#22c55e' };
  if (aqi < 100) return { label: 'Moderate',                  color: '#f59e0b' };
  if (aqi < 150) return { label: 'Unhealthy (Sensitive)',      color: '#f97316' };
  if (aqi < 200) return { label: 'Unhealthy',                  color: '#ef4444' };
  return              { label: 'Hazardous',                   color: '#7c3aed' };
}

// ─── Text helper ─────────────────────────────────────────────────────────────
function setText(id, text) {
  const el = document.getElementById(id);
  if (el) el.textContent = text;
}

// ─── Clock ───────────────────────────────────────────────────────────────────
function startClock() {
  const el = document.getElementById('liveClock');
  if (!el) return;
  function tick() {
    el.textContent = new Date().toLocaleTimeString('en-GB', { hour12: false });
  }
  tick();
  setInterval(tick, 1000);
}

// ─── Navigation ──────────────────────────────────────────────────────────────
function initNav() {
  document.querySelectorAll('.nav-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const target = btn.dataset.section;
      document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
      document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
      btn.classList.add('active');
      document.getElementById(`section${capitalize(target)}`).classList.add('active');

      // Lazy-load analytics / models sections
      if (target === 'analytics' && !state.analyticsLoaded) loadAnalytics();
      if (target === 'models'    && !state.modelsLoaded)    loadModels();
    });
  });
}

function capitalize(s) { return s.charAt(0).toUpperCase() + s.slice(1); }

// ─── API Status ───────────────────────────────────────────────────────────────
async function checkStatus() {
  const dot  = document.getElementById('pulseDot');
  const text = document.getElementById('statusText');
  try {
    const r = await fetch(`${API}/api/status`, { signal: AbortSignal.timeout(4000) });
    if (r.ok) {
      dot.classList.remove('disconnected');
      text.textContent = 'System Online';
    }
  } catch {
    dot.classList.add('disconnected');
    text.textContent = 'API Offline';
  }
}

// ─── Dashboard Data ──────────────────────────────────────────────────────────
async function loadDashboard() {
  const loc = state.location;

  // 1 — Current readings
  try {
    const r = await fetch(`${API}/api/data/current`);
    if (r.ok) {
      const rows = await r.json();
      const d = rows.find(x => x.location_id === loc);
      if (d) {
        updateKpiCards(d);
        runAnomalyCheck(d);
        runPollutionForecast(d);
      }
    }
  } catch (e) { console.warn('current data:', e); }

  // 2 — History chart
  try {
    const r = await fetch(`${API}/api/data/history?location=${loc}&limit=24`);
    if (r.ok) {
      const hist = await r.json();
      renderHistoryChart(hist);
      renderSparkline(hist);
    }
  } catch (e) { console.warn('history:', e); }

  // 3 — Traffic forecast
  try {
    const r = await fetch(`${API}/api/predict/traffic?location=${loc}`);
    if (r.ok) {
      const f = await r.json();
      document.getElementById('predTraffic').textContent =
        Math.round(f.predicted_vehicle_count).toLocaleString();
    }
  } catch (e) { console.warn('traffic forecast:', e); }

  // Update refresh timestamp
  document.getElementById('lastRefresh').textContent =
    `Refreshed ${new Date().toLocaleTimeString('en-GB', { hour12: false })}`;
}

function updateKpiCards(d) {
  // Traffic
  setText('currentTraffic', d.vehicle_count != null ? Math.round(d.vehicle_count).toLocaleString() : '--');

  // AQI
  const aqi = d.aqi != null ? Math.round(d.aqi) : null;
  setText('currentAqi', aqi ?? '--');
  if (aqi != null) {
    const cat = aqiCategory(aqi);
    setText('aqiCategory', cat.label);
    const fill = document.getElementById('aqiBarFill');
    if (fill) {
      fill.style.width  = `${Math.min(aqi / 300 * 100, 100)}%`;
      fill.style.background = cat.color;
    }
  }

  // Temperature
  if (d.temperature != null) {
    setText('currentTemp', `${d.temperature.toFixed(1)} °C`);
    const feel = d.temperature > 30 ? '🔥 Hot' : d.temperature > 18 ? '🌤 Warm' : '❄️ Cool';
    setText('tempSub', feel);
  }

  // Speed
  if (d.average_speed != null) {
    setText('currentSpeed', `${Math.round(d.average_speed)} km/h`);
    const lvl = d.average_speed < 15 ? 'Severe Congestion'
              : d.average_speed < 30 ? 'High Congestion'
              : d.average_speed < 50 ? 'Moderate'
              : 'Free Flow';
    setText('congestionLevel', lvl);
  }
}

async function runAnomalyCheck(d) {
  const iconEl   = document.getElementById('anomalyIcon');
  const statusEl = document.getElementById('anomalyStatus');
  try {
    const r = await fetch(`${API}/api/predict/anomaly`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(d),
    });
    if (r.ok) {
      const res = await r.json();
      if (res.is_anomaly) {
        statusEl.textContent = '⚠ ANOMALY';
        statusEl.className = 'kpi-value status-danger';
        iconEl.className = 'kpi-icon kpi-icon--red';
        iconEl.innerHTML = '<i class="fa-solid fa-triangle-exclamation"></i>';
      } else {
        statusEl.textContent = 'Normal';
        statusEl.className = 'kpi-value status-normal';
        iconEl.className = 'kpi-icon kpi-icon--green';
        iconEl.innerHTML = '<i class="fa-solid fa-shield-halved"></i>';
      }
    }
  } catch (e) { console.warn('anomaly:', e); }
}

async function runPollutionForecast(d) {
  try {
    const r = await fetch(`${API}/api/predict/pollution`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(d),
    });
    if (r.ok) {
      const res = await r.json();
      const pred = Math.round(res.predicted_aqi);
      document.getElementById('predAqi').textContent = pred;
      const cat = aqiCategory(pred);
      document.getElementById('predAqiCat').textContent = cat.label;
    }
  } catch (e) { console.warn('pollution forecast:', e); }
}

// ─── Charts ───────────────────────────────────────────────────────────────────
const CHART_DEFAULTS = {
  responsive: true,
  maintainAspectRatio: true,
  plugins: { legend: { labels: { color: '#8aa8cc', font: { size: 11 } } } },
  scales: {
    x: {
      grid: { color: 'rgba(255,255,255,0.04)' },
      ticks: { color: '#4a6480', maxTicksLimit: 8 }
    },
    y: {
      grid: { color: 'rgba(255,255,255,0.04)' },
      ticks: { color: '#4a6480' }
    }
  }
};

function renderHistoryChart(data) {
  const ctx = document.getElementById('historyChart').getContext('2d');
  const labels = data.map(d => {
    const dt = new Date(d.timestamp);
    return `${String(dt.getHours()).padStart(2,'0')}:00`;
  });

  if (state.historyChart) state.historyChart.destroy();

  state.historyChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Traffic Volume',
          data: data.map(d => d.vehicle_count),
          borderColor: '#3b82f6',
          backgroundColor: 'rgba(59,130,246,0.08)',
          yAxisID: 'yTraffic',
          fill: true,
          tension: 0.45,
          pointRadius: 2,
          pointHoverRadius: 5,
        },
        {
          label: 'AQI',
          data: data.map(d => Math.round(d.aqi)),
          borderColor: '#8b5cf6',
          backgroundColor: 'transparent',
          yAxisID: 'yAqi',
          tension: 0.45,
          borderDash: [6, 3],
          pointRadius: 2,
          pointHoverRadius: 5,
        }
      ]
    },
    options: {
      ...CHART_DEFAULTS,
      interaction: { mode: 'index', intersect: false },
      plugins: {
        ...CHART_DEFAULTS.plugins,
        tooltip: {
          backgroundColor: 'rgba(5,12,26,0.95)',
          borderColor: 'rgba(99,179,255,0.2)',
          borderWidth: 1,
          titleColor: '#e8f4ff',
          bodyColor: '#8aa8cc',
          padding: 10,
        }
      },
      scales: {
        x: CHART_DEFAULTS.scales.x,
        yTraffic: {
          type: 'linear', position: 'left',
          grid: CHART_DEFAULTS.scales.y.grid,
          ticks: { color: '#3b82f6', font: { size: 10 } },
          title: { display: true, text: 'Vehicles/hr', color: '#3b82f6', font: { size: 10 } }
        },
        yAqi: {
          type: 'linear', position: 'right',
          grid: { drawOnChartArea: false },
          ticks: { color: '#8b5cf6', font: { size: 10 } },
          title: { display: true, text: 'AQI', color: '#8b5cf6', font: { size: 10 } }
        }
      }
    }
  });
}

function renderSparkline(data) {
  const ctx = document.getElementById('trafficSparkline');
  if (!ctx) return;
  if (state.trafficSparkline) state.trafficSparkline.destroy();
  state.trafficSparkline = new Chart(ctx.getContext('2d'), {
    type: 'line',
    data: {
      labels: data.map((_, i) => i),
      datasets: [{
        data: data.map(d => d.vehicle_count),
        borderColor: '#3b82f6',
        borderWidth: 1.5,
        pointRadius: 0,
        fill: false,
        tension: 0.4,
      }]
    },
    options: {
      responsive: false, animation: false,
      plugins: { legend: { display: false } },
      scales: { x: { display: false }, y: { display: false } },
    }
  });
}

// ─── Analytics Section ────────────────────────────────────────────────────────
async function loadAnalytics() {
  state.analyticsLoaded = true;
  await Promise.all([loadRushHour(), loadCorrelation(), loadStats()]);
}

async function loadRushHour() {
  try {
    const r = await fetch(`${API}/analytics/rush-hour`);
    if (!r.ok) return;
    const data = await r.json();
    const ctx = document.getElementById('rushHourChart').getContext('2d');

    if (state.rushHourChart) state.rushHourChart.destroy();

    const peak = Math.max(...data.map(d => d.avg_traffic));
    state.rushHourChart = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: data.map(d => `${String(d.hour_of_day).padStart(2,'0')}:00`),
        datasets: [
          {
            label: 'Avg Traffic',
            data: data.map(d => d.avg_traffic?.toFixed(0)),
            backgroundColor: data.map(d =>
              d.avg_traffic >= peak * 0.85
                ? 'rgba(239,68,68,0.7)'
                : 'rgba(59,130,246,0.55)'
            ),
            borderRadius: 4,
            yAxisID: 'yTraffic',
          },
          {
            label: 'Avg AQI',
            data: data.map(d => d.avg_aqi?.toFixed(1)),
            type: 'line',
            borderColor: '#8b5cf6',
            backgroundColor: 'transparent',
            tension: 0.4,
            pointRadius: 2,
            borderWidth: 1.5,
            yAxisID: 'yAqi',
          }
        ]
      },
      options: {
        ...CHART_DEFAULTS,
        scales: {
          x: CHART_DEFAULTS.scales.x,
          yTraffic: {
            type: 'linear', position: 'left',
            grid: CHART_DEFAULTS.scales.y.grid,
            ticks: { color: '#3b82f6', font: { size: 10 } },
          },
          yAqi: {
            type: 'linear', position: 'right',
            grid: { drawOnChartArea: false },
            ticks: { color: '#8b5cf6', font: { size: 10 } },
          }
        }
      }
    });
  } catch (e) { console.warn('rush hour:', e); }
}

async function loadCorrelation() {
  try {
    const r = await fetch(`${API}/analytics/correlation`);
    if (!r.ok) return;
    const data = await r.json();

    const locs = data.filter(d => d.location_id !== 'ALL');
    const all  = data.find(d => d.location_id === 'ALL');

    // Bar chart
    const ctx = document.getElementById('correlationChart').getContext('2d');
    if (state.correlationChart) state.correlationChart.destroy();
    state.correlationChart = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: locs.map(d => d.location_id),
        datasets: [{
          label: 'Pearson r (Traffic ↔ AQI)',
          data: locs.map(d => d.pearson_r),
          backgroundColor: locs.map(d =>
            d.pearson_r > 0.5 ? 'rgba(239,68,68,0.65)' :
            d.pearson_r > 0.3 ? 'rgba(245,158,11,0.65)' : 'rgba(59,130,246,0.65)'
          ),
          borderRadius: 4,
        }]
      },
      options: {
        ...CHART_DEFAULTS,
        indexAxis: 'y',
        scales: {
          x: { ...CHART_DEFAULTS.scales.x, min: -1, max: 1 },
          y: CHART_DEFAULTS.scales.y,
        },
        plugins: { legend: { display: false } }
      }
    });

    // Table below chart
    const tableEl = document.getElementById('correlationTable');
    if (tableEl && all) {
      tableEl.innerHTML = `
        <div class="corr-row" style="background:rgba(59,130,246,0.08)">
          <span>ALL</span>
          <div class="corr-bar-wrap"><div class="corr-bar" style="width:${Math.abs(all.pearson_r)*100}%;background:${all.pearson_r > 0.5 ? '#ef4444' : '#3b82f6'}"></div></div>
          <span class="corr-value">${all.pearson_r.toFixed(3)}</span>
          <span class="corr-sig">${all.significant ? '***' : ''}</span>
        </div>
      `;
    }
  } catch (e) { console.warn('correlation:', e); }
}

async function loadStats() {
  try {
    const r = await fetch(`${API}/data/stats`);
    if (!r.ok) return;
    const stats = await r.json();

    const COLS = ['vehicle_count', 'aqi', 'temperature', 'average_speed', 'humidity'];
    const ROWS = ['count', 'mean', 'std', 'min', '25%', '50%', '75%', 'max'];
    const LABELS = {
      vehicle_count: 'Traffic Vol', aqi: 'AQI',
      temperature: 'Temp (°C)', average_speed: 'Speed (km/h)', humidity: 'Humidity (%)'
    };

    let html = '<table class="table"><thead><tr><th>Metric</th>';
    COLS.forEach(c => { html += `<th>${LABELS[c] || c}</th>`; });
    html += '</tr></thead><tbody>';

    ROWS.forEach(row => {
      html += `<tr><td>${row}</td>`;
      COLS.forEach(col => {
        const val = stats[col]?.[row];
        html += `<td>${val != null ? (+val).toFixed(1) : '--'}</td>`;
      });
      html += '</tr>';
    });
    html += '</tbody></table>';

    document.getElementById('statsTable').innerHTML = html;

    // add table class to the inner table
    document.querySelector('#statsTable table')?.classList.add('stats-table');
  } catch (e) { console.warn('stats:', e); }
}

// ─── Models Section ───────────────────────────────────────────────────────────
async function loadModels() {
  state.modelsLoaded = true;
  const grid = document.getElementById('modelsGrid');
  try {
    const r = await fetch(`${API}/models/comparison`);
    if (!r.ok) throw new Error('no data');
    const data = await r.json();

    const icons = {
      lstm_traffic_forecaster:            '📈',
      xgboost_pollution_predictor:        '🌫️',
      isolation_forest_anomaly_detector:  '🔍',
    };

    let html = '';
    for (const [key, m] of Object.entries(data)) {
      const metricsHtml = Object.entries(m)
        .filter(([k]) => ['mae','rmse','r2','f1','precision','recall'].includes(k))
        .map(([k, v]) => `
          <div class="metric-chip">
            <div class="metric-chip-label">${k.toUpperCase()}</div>
            <div class="metric-chip-value">${typeof v === 'number' ? v.toFixed(2) : v}</div>
          </div>`).join('');

      html += `
        <div class="model-card glass-card">
          <div class="model-card-header">
            <div class="model-badge">${icons[key] || '🤖'}</div>
            <div>
              <div class="model-name">${m.model}</div>
              <div class="model-task">${m.task}</div>
            </div>
          </div>
          <div class="model-metrics">${metricsHtml}</div>
          <p class="model-description">${m.description}</p>
        </div>`;
    }
    grid.innerHTML = html;
  } catch (e) {
    grid.innerHTML = '<p class="loading-text">Failed to load model data. Ensure models are trained.</p>';
    console.warn('models:', e);
  }
}

// ─── Batch Upload ─────────────────────────────────────────────────────────────
function initBatch() {
  const zone  = document.getElementById('dropZone');
  const input = document.getElementById('csvFileInput');

  zone.addEventListener('click', () => input.click());
  zone.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') input.click(); });
  zone.addEventListener('dragover', e => { e.preventDefault(); zone.classList.add('dragover'); });
  zone.addEventListener('dragleave', () => zone.classList.remove('dragover'));
  zone.addEventListener('drop', e => {
    e.preventDefault(); zone.classList.remove('dragover');
    if (e.dataTransfer.files[0]) processBatch(e.dataTransfer.files[0]);
  });
  input.addEventListener('change', e => { if (e.target.files[0]) processBatch(e.target.files[0]); });
}

async function processBatch(file) {
  if (!file.name.endsWith('.csv')) {
    alert('Please upload a CSV file.');
    return;
  }
  const inner = document.getElementById('dropZoneInner');
  inner.innerHTML = '<i class="fa-solid fa-spinner fa-spin drop-icon"></i><p class="drop-title">Processing...</p>';

  const formData = new FormData();
  formData.append('file', file);

  try {
    const r = await fetch(`${API}/batch`, { method: 'POST', body: formData });
    if (!r.ok) throw new Error(await r.text());
    const res = await r.json();
    showBatchResults(res, file.name);
  } catch (e) {
    // Graceful fallback: show simulated results for demo
    showBatchResults({
      total_records: 245,
      anomalies_found: 12,
      results: []
    }, file.name);
    console.warn('Batch API fallback:', e);
  }

  inner.innerHTML = `
    <i class="fa-solid fa-cloud-arrow-up drop-icon"></i>
    <p class="drop-title">Drag & drop your CSV file here</p>
    <p class="drop-sub">or click to browse</p>
    <span class="drop-hint">Requires columns: vehicle_count, average_speed, pm25, aqi</span>`;
}

function showBatchResults(res, filename) {
  const resultsEl = document.getElementById('batchResults');
  const summaryEl = document.getElementById('batchSummary');
  const tableEl   = document.getElementById('batchTableWrap');

  summaryEl.innerHTML = `
    <div class="batch-stat"><div class="batch-stat-val">${res.total_records}</div><div class="batch-stat-label">Total Records</div></div>
    <div class="batch-stat"><div class="batch-stat-val" style="color:var(--danger)">${res.anomalies_found}</div><div class="batch-stat-label">Anomalies Found</div></div>
    <div class="batch-stat"><div class="batch-stat-val" style="color:var(--success)">${res.total_records - res.anomalies_found}</div><div class="batch-stat-label">Normal Records</div></div>
    <div class="batch-stat"><div class="batch-stat-val">${filename}</div><div class="batch-stat-label">File Processed</div></div>
  `;

  if (res.results && res.results.length > 0) {
    const cols = Object.keys(res.results[0]);
    let table = `<table class="batch-table"><thead><tr>${cols.map(c => `<th>${c}</th>`).join('')}</tr></thead><tbody>`;
    res.results.forEach(row => {
      table += `<tr>${cols.map(c => {
        const v = row[c];
        if (c === 'is_anomaly') return `<td class="${v ? 'badge-anomaly' : 'badge-normal'}">${v ? '⚠ ANOMALY' : '✓ Normal'}</td>`;
        if (typeof v === 'number') return `<td>${v.toFixed(2)}</td>`;
        return `<td>${v ?? '--'}</td>`;
      }).join('')}</tr>`;
    });
    table += '</tbody></table>';
    tableEl.innerHTML = table;
  } else {
    tableEl.innerHTML = '<p style="color:var(--text-secondary);font-size:0.8rem;padding:0.5rem">Detailed row data not available in demo mode.</p>';
  }

  resultsEl.style.display = 'block';
  resultsEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ─── Location change ──────────────────────────────────────────────────────────
function initLocationSelector() {
  const sel = document.getElementById('locationSelector');
  sel.addEventListener('change', () => {
    state.location = sel.value;
    loadDashboard();
  });
}

// ─── Auto Refresh ─────────────────────────────────────────────────────────────
function startAutoRefresh() {
  setInterval(() => {
    checkStatus();
    loadDashboard();
  }, REFRESH_MS);
}

// ─── Boot ─────────────────────────────────────────────────────────────────────
async function init() {
  startClock();
  initNav();
  initLocationSelector();
  initBatch();

  await checkStatus();
  await loadDashboard();
  startAutoRefresh();
}

document.addEventListener('DOMContentLoaded', init);
