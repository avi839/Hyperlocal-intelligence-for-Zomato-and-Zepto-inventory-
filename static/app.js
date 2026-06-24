// ═══════════════════════════════════════════════════════════
//  HYPERLOCAL INTELLIGENCE — Premium Frontend Engine
// ═══════════════════════════════════════════════════════════

document.addEventListener('DOMContentLoaded', () => {
  initLoader();
  initCursor();
  initThreeJS();
  initScrollReveal();
  initParallax();
  initNav();

  // Fetch real metrics from the pipeline before initializing counters
  fetch('/api/metrics')
    .then(res => res.json())
    .then(data => {
      if (data.data_stats) {
        document.getElementById('stat-orders').dataset.count = data.data_stats.total_orders;
        document.getElementById('kpi-orders').dataset.count = data.data_stats.total_orders;
        document.getElementById('kpi-time').dataset.count = data.data_stats.avg_delivery_time;
        document.getElementById('kpi-delay').dataset.count = data.data_stats.delay_rate;
      }
      if (data.classification && data.classification.best_model) {
        const bestCls = data.classification.best_model;
        document.getElementById('stat-auc').dataset.count = (data.classification.results[bestCls].auc * 100).toFixed(1);
      }
      if (data.regression && data.regression.best_model) {
        const bestReg = data.regression.best_model;
        document.getElementById('kpi-acc').dataset.count = (data.regression.results[bestReg].r2 * 100).toFixed(1);
        const nameEl = document.getElementById('kpi-model-name');
        if (nameEl) nameEl.textContent = bestReg + ' R²';
      }
      if (data.inventory) {
        document.getElementById('stat-skus').dataset.count = data.inventory.total_skus;
      }
      
      initOpsRoom();
      initCounters();
    })
    .catch(err => {
      console.error("Failed to load real metrics:", err);
      initOpsRoom();
      initCounters();
    });
});

// ── PAGE LOADER ────────────────────────────────────────────
function initLoader() {
  const loader = document.querySelector('.loader-wrap');
  if (!loader) return;
  setTimeout(() => {
    loader.classList.add('hide');
    document.body.style.overflow = '';
  }, 2800);
  document.body.style.overflow = 'hidden';
}

// ── CUSTOM CURSOR ──────────────────────────────────────────
function initCursor() {
  const c = document.querySelector('.cursor');
  const d = document.querySelector('.cursor-dot');
  if (!c || !d) return;

  let mx = 0, my = 0, cx = 0, cy = 0;
  document.addEventListener('mousemove', e => { mx = e.clientX; my = e.clientY; });

  function update() {
    cx += (mx - cx) * 0.15;
    cy += (my - cy) * 0.15;
    c.style.left = cx - 10 + 'px';
    c.style.top = cy - 10 + 'px';
    d.style.left = mx - 3 + 'px';
    d.style.top = my - 3 + 'px';
    requestAnimationFrame(update);
  }
  update();

  document.querySelectorAll('a, button, .nav-link, .kpi-card, .glass, .action-chip, .btn-cta, .conclusion-card, .chart-card, input, select').forEach(el => {
    el.addEventListener('mouseenter', () => c.classList.add('hover'));
    el.addEventListener('mouseleave', () => c.classList.remove('hover'));
  });
}

// ── THREE.JS BACKGROUND ───────────────────────────────────
function initThreeJS() {
  const container = document.getElementById('bg-canvas');
  if (!container || typeof THREE === 'undefined') return;

  const scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2(0x060612, 0.003);

  const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
  camera.position.set(0, 50, 80);
  camera.lookAt(0, 0, -30);

  const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: false, powerPreference: 'low-power' });
  renderer.setPixelRatio(1);
  renderer.setSize(window.innerWidth, window.innerHeight);
  container.appendChild(renderer.domElement);

  // Wireframe terrain (reduced for performance)
  const seg = 30;
  const geo = new THREE.PlaneGeometry(500, 500, seg, seg);
  geo.rotateX(-Math.PI / 2);
  const mat = new THREE.MeshBasicMaterial({ color: 0x00f5d4, wireframe: true, transparent: true, opacity: 0.12 });
  scene.add(new THREE.Mesh(geo, mat));

  // Floating particles (reduced for performance)
  const pGeo = new THREE.BufferGeometry();
  const pVerts = [];
  for (let i = 0; i < 300; i++) {
    pVerts.push((Math.random() - 0.5) * 400, Math.random() * 100 + 10, (Math.random() - 0.5) * 400);
  }
  pGeo.setAttribute('position', new THREE.Float32BufferAttribute(pVerts, 3));
  const pMat = new THREE.PointsMaterial({ color: 0x9b72ff, size: 1.5, transparent: true, opacity: 0.4 });
  const particles = new THREE.Points(pGeo, pMat);
  scene.add(particles);

  const clock = new THREE.Clock();
  const pos = geo.attributes.position;

  // Mouse parallax
  let mouseX = 0, mouseY = 0;
  document.addEventListener('mousemove', e => {
    mouseX = (e.clientX / window.innerWidth - 0.5) * 2;
    mouseY = (e.clientY / window.innerHeight - 0.5) * 2;
  });

  function animate() {
    requestAnimationFrame(animate);
    const t = clock.getElapsedTime();

    // Wave terrain
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), z = pos.getZ(i);
      pos.setY(i, Math.sin(x * 0.02 + t * 0.6) * 6 + Math.cos(z * 0.025 + t * 0.4) * 5 + Math.sin((x + z) * 0.015 + t * 0.3) * 3);
    }
    pos.needsUpdate = true;

    // Particles float
    particles.rotation.y = t * 0.02;
    const pPos = pGeo.attributes.position;
    for (let i = 0; i < pPos.count; i++) {
      const y = pPos.getY(i);
      pPos.setY(i, y + Math.sin(t + i) * 0.02);
    }
    pPos.needsUpdate = true;

    // Camera follows mouse
    camera.position.x += (mouseX * 30 - camera.position.x) * 0.02;
    camera.position.y += (50 - mouseY * 10 - camera.position.y) * 0.02;
    camera.lookAt(0, 0, -30);

    renderer.render(scene, camera);
  }
  animate();

  window.addEventListener('resize', () => {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  });
}

// ── SCROLL REVEAL ──────────────────────────────────────────
function initScrollReveal() {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry, i) => {
      if (entry.isIntersecting) {
        setTimeout(() => entry.target.classList.add('visible'), i * 80);
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1, rootMargin: '0px 0px -50px 0px' });

  document.querySelectorAll('.reveal, .reveal-left, .reveal-right, .reveal-scale').forEach(el => observer.observe(el));
}

// ── PARALLAX ───────────────────────────────────────────────
function initParallax() {
  const parallaxEls = document.querySelectorAll('[data-parallax]');
  window.addEventListener('scroll', () => {
    const scrollY = window.pageYOffset;
    parallaxEls.forEach(el => {
      const speed = parseFloat(el.dataset.parallax) || 0.3;
      el.style.transform = `translateY(${scrollY * speed}px)`;
    });
  });
}

// ── NAV ────────────────────────────────────────────────────
function initNav() {
  const links = document.querySelectorAll('.nav-link');
  links.forEach(link => {
    link.addEventListener('click', e => {
      e.preventDefault();
      links.forEach(l => l.classList.remove('active'));
      link.classList.add('active');
      const target = document.querySelector(link.getAttribute('href'));
      if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  });

  // Nav hide/show on scroll
  let lastScroll = 0;
  const nav = document.querySelector('.nav');
  window.addEventListener('scroll', () => {
    const curr = window.pageYOffset;
    if (curr > lastScroll && curr > 100) nav.style.transform = 'translateY(-100%)';
    else nav.style.transform = 'translateY(0)';
    lastScroll = curr;
  });
}

// ── OPS ROOM ───────────────────────────────────────────────
function initOpsRoom() {
  const distSlider = document.getElementById('inp-dist');
  const trafficSel = document.getElementById('inp-traffic');
  const weatherSel = document.getElementById('inp-weather');
  const riderSlider = document.getElementById('inp-rider');
  const ratingSlider = document.getElementById('inp-rating');
  const btn = document.getElementById('btn-predict');

  if (!distSlider) return;

  // Show slider values
  [distSlider, riderSlider, ratingSlider].forEach(s => {
    const valEl = document.getElementById(s.id + '-val');
    if (valEl) { s.addEventListener('input', () => valEl.textContent = s.value); }
  });

  function predict() {
    const dist = parseFloat(distSlider.value);
    const traffic = trafficSel.value;
    const weather = weatherSel.value;
    const riderLoad = parseInt(riderSlider.value);
    const rating = parseFloat(ratingSlider.value);

    const tw = { Low: 0.05, Medium: 0.15, High: 0.25, Jam: 0.38 };
    const ww = { Sunny: 0.0, Cloudy: 0.05, Windy: 0.08, Rainy: 0.18, Stormy: 0.28, Fog: 0.14 };

    const delayProb = Math.min(1, Math.max(0, 0.08 + dist * 0.025 + (tw[traffic] || 0) + (ww[weather] || 0) + riderLoad * 0.09 - (rating - 1) * 0.02));
    const predTime = Math.max(10, Math.round(14 + dist * 2.3 + (tw[traffic] || 0) * 60 + (ww[weather] || 0) * 30 + riderLoad * 3 - (rating - 1) * 1.5));
    const riskPct = Math.round(delayProb * 100);
    const confPct = Math.max(5, 100 - riskPct);
    const etaScore = Math.max(5, Math.min(100, Math.round(100 - (predTime - 14) * 2.2)));
    const isSafe = delayProb <= 0.5;

    // Update result
    const resultHero = document.getElementById('result-hero');
    const resultEta = document.getElementById('result-eta');
    const resultVerdict = document.getElementById('result-verdict');

    resultHero.className = 'result-hero ' + (isSafe ? 'safe' : 'danger');
    resultEta.className = 'result-eta ' + (isSafe ? 'safe' : 'danger');
    resultEta.innerHTML = predTime + '<span> min</span>';
    resultVerdict.className = 'result-verdict ' + (isSafe ? 'safe' : 'danger');
    resultVerdict.textContent = isSafe ? '✔ OPTIMAL DISPATCH' : '⚠ HIGH DELAY RISK';

    // Animate metric bars
    animateBar('bar-risk', riskPct);
    animateBar('bar-conf', confPct);
    animateBar('bar-eta', etaScore);
    document.getElementById('pct-risk').textContent = riskPct + '%';
    document.getElementById('pct-conf').textContent = confPct + '%';
    document.getElementById('pct-eta').textContent = etaScore + '%';

    // Insights
    const factors = [
      { name: 'Distance', score: dist * 2.4, tag: 'teal', text: dist.toFixed(1) + ' km adds travel overhead and weather exposure.' },
      { name: 'Traffic', score: (tw[traffic]||0) * 100, tag: traffic === 'Jam' ? 'red' : 'amber', text: traffic + ' density — ' + (traffic === 'Jam' ? 'severe congestion halving speed.' : 'moderate slowdown on main routes.') },
      { name: 'Rider Load', score: riderLoad * 10, tag: riderLoad >= 3 ? 'red' : 'teal', text: riderLoad + ' concurrent orders — ' + (riderLoad >= 3 ? 'batch overload kills on-time rate.' : 'manageable workload.') },
      { name: 'Weather', score: (ww[weather]||0) * 100, tag: ['Rainy','Stormy','Fog'].includes(weather) ? 'red' : 'teal', text: weather + ' conditions — ' + (['Rainy','Stormy','Fog'].includes(weather) ? 'reduces visibility and route safety.' : 'minimal operational impact.') },
    ].sort((a, b) => b.score - a.score).slice(0, 3);

    const insightsEl = document.getElementById('insights-list');
    insightsEl.innerHTML = factors.map(f => `
      <div class="insight-card reveal" style="animation:fadeSlideUp .5s var(--ease) both">
        <span class="insight-tag ${f.tag}">${f.name}</span>
        <div class="insight-title">${f.name} impact: ${Math.round(f.score)} / 100</div>
        <div class="insight-text">${f.text}</div>
      </div>
    `).join('');

    // Actions
    const actions = [];
    if (delayProb > 0.6) actions.push(['🔄', 'Reassign to lower-load rider']);
    if (['High', 'Jam'].includes(traffic)) actions.push(['🗺️', 'Activate congestion-aware routing']);
    if (['Rainy', 'Stormy'].includes(weather)) actions.push(['⛈️', 'Apply weather ETA buffer (+8 min)']);
    if (riderLoad >= 3) actions.push(['🚴', 'Cap concurrent orders — split batch']);
    if (actions.length === 0) actions.push(['✅', 'All clear — standard dispatch']);

    document.getElementById('actions-list').innerHTML = actions.map(([ic, txt]) =>
      `<div class="action-chip"><span class="icon">${ic}</span>${txt}</div>`
    ).join('');

    // Show result area
    document.getElementById('result-area').style.display = 'block';
  }

  // Live reactivity — update on every slider change
  [distSlider, trafficSel, weatherSel, riderSlider, ratingSlider].forEach(el => {
    el.addEventListener('input', predict);
    el.addEventListener('change', predict);
  });

  // Button with ripple
  btn.addEventListener('click', function(e) {
    const ripple = document.createElement('span');
    ripple.className = 'ripple';
    ripple.style.left = (e.offsetX || 50) + 'px';
    ripple.style.top = (e.offsetY || 20) + 'px';
    this.appendChild(ripple);
    setTimeout(() => ripple.remove(), 600);
    predict();
  });

  // Initial prediction
  predict();
}

function animateBar(id, pct) {
  const el = document.getElementById(id);
  if (!el) return;
  el.style.width = '0%';
  requestAnimationFrame(() => {
    requestAnimationFrame(() => { el.style.width = pct + '%'; });
  });
}

// ── COUNTER ANIMATION ──────────────────────────────────────
function initCounters() {
  const counters = document.querySelectorAll('[data-count]');
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const el = entry.target;
        const target = parseFloat(el.dataset.count);
        const suffix = el.dataset.suffix || '';
        const prefix = el.dataset.prefix || '';
        const decimals = el.dataset.decimals ? parseInt(el.dataset.decimals) : 0;
        animateCount(el, 0, target, 2000, prefix, suffix, decimals);
        observer.unobserve(el);
      }
    });
  }, { threshold: 0.3 });
  counters.forEach(c => observer.observe(c));
}

function animateCount(el, start, end, duration, prefix, suffix, decimals) {
  const startTime = performance.now();
  function update(currentTime) {
    const elapsed = currentTime - startTime;
    const progress = Math.min(elapsed / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3); // ease-out cubic
    const current = start + (end - start) * eased;
    el.textContent = prefix + (decimals > 0 ? current.toFixed(decimals) : Math.round(current).toLocaleString()) + suffix;
    if (progress < 1) requestAnimationFrame(update);
  }
  requestAnimationFrame(update);
}

// Helper: fadeSlideUp keyframe (injected)
const style = document.createElement('style');
style.textContent = `@keyframes fadeSlideUp{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:translateY(0)}}`;
document.head.appendChild(style);


// ═══════════════════════════════════════════════════════════════
//  GEOSPATIAL MAP ENGINE — Leaflet.js + Zone Overlays
// ═══════════════════════════════════════════════════════════════

let bangaloreMap = null;
let zoneLayerGroup = null;
let currentZoneData = {};

function initMapEngine() {
  const mapContainer = document.getElementById('bangalore-map');
  if (!mapContainer || typeof L === 'undefined') return;

  // Initialize Leaflet map centered on Bangalore
  bangaloreMap = L.map('bangalore-map', {
    center: [12.9716, 77.5946],
    zoom: 12,
    zoomControl: false,
    attributionControl: false,
    minZoom: 10,
    maxZoom: 18
  });

  // CartoDB Voyager tiles (inverted to dark) — shows district boundaries, roads, labels clearly
  L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png', {
    maxZoom: 18,
    subdomains: 'abcd'
  }).addTo(bangaloreMap);

  // Layer group for zones
  zoneLayerGroup = L.layerGroup().addTo(bangaloreMap);

  // ── Custom Zoom Controls (top-right) ──
  const zoomCtrl = L.control({ position: 'topright' });
  zoomCtrl.onAdd = function() {
    const div = L.DomUtil.create('div', 'custom-zoom-ctrl');
    div.innerHTML = `
      <button class="map-zoom-btn" id="map-zoom-in" title="Zoom In">＋</button>
      <button class="map-zoom-btn" id="map-zoom-out" title="Zoom Out">－</button>
    `;
    L.DomEvent.disableClickPropagation(div);
    return div;
  };
  zoomCtrl.addTo(bangaloreMap);

  document.getElementById('map-zoom-in').addEventListener('click', () => bangaloreMap.zoomIn());
  document.getElementById('map-zoom-out').addEventListener('click', () => bangaloreMap.zoomOut());

  // ── Pan & Zoom Sliders ──
  initMapSliders();

  // Sync sliders when map moves
  bangaloreMap.on('moveend zoomend', syncMapSliders);

  // Bind controls
  const hourSlider = document.getElementById('map-hour');
  const weatherSel = document.getElementById('map-weather');
  const trafficSel = document.getElementById('map-traffic');
  const surgeSlider = document.getElementById('map-surge');
  const refreshBtn = document.getElementById('btn-map-refresh');

  if (hourSlider) {
    hourSlider.addEventListener('input', () => {
      const h = parseInt(hourSlider.value);
      document.getElementById('map-hour-val').textContent = `${h.toString().padStart(2,'0')}:00`;
    });
  }
  if (surgeSlider) {
    surgeSlider.addEventListener('input', () => {
      document.getElementById('map-surge-val').textContent = parseFloat(surgeSlider.value).toFixed(1) + 'x';
    });
  }
  if (refreshBtn) {
    refreshBtn.addEventListener('click', refreshMapData);
  }

  // Auto-refresh on control change
  [hourSlider, weatherSel, trafficSel, surgeSlider].forEach(el => {
    if (el) el.addEventListener('change', refreshMapData);
  });

  // Initial load
  refreshMapData();
}

// ── Map Pan/Zoom Slider System ──
function initMapSliders() {
  const hSlider = document.getElementById('map-pan-h');
  const vSlider = document.getElementById('map-pan-v');
  const zSlider = document.getElementById('map-zoom-slider');
  if (!hSlider || !vSlider || !zSlider || !bangaloreMap) return;

  // Horizontal pan slider → longitude
  hSlider.addEventListener('input', () => {
    const center = bangaloreMap.getCenter();
    const lng = parseFloat(hSlider.value);
    bangaloreMap.setView([center.lat, lng], bangaloreMap.getZoom(), { animate: true, duration: 0.3 });
  });

  // Vertical pan slider → latitude
  vSlider.addEventListener('input', () => {
    const center = bangaloreMap.getCenter();
    const lat = parseFloat(vSlider.value);
    bangaloreMap.setView([lat, center.lng], bangaloreMap.getZoom(), { animate: true, duration: 0.3 });
  });

  // Zoom slider
  zSlider.addEventListener('input', () => {
    const zoom = parseInt(zSlider.value);
    bangaloreMap.setZoom(zoom, { animate: true });
  });

  // Initial sync
  syncMapSliders();
}

function syncMapSliders() {
  if (!bangaloreMap) return;
  const center = bangaloreMap.getCenter();
  const zoom = bangaloreMap.getZoom();

  const hSlider = document.getElementById('map-pan-h');
  const vSlider = document.getElementById('map-pan-v');
  const zSlider = document.getElementById('map-zoom-slider');
  const zoomVal = document.getElementById('map-zoom-val');

  if (hSlider) hSlider.value = center.lng.toFixed(4);
  if (vSlider) vSlider.value = center.lat.toFixed(4);
  if (zSlider) zSlider.value = zoom;
  if (zoomVal) zoomVal.textContent = zoom + 'x';
}

function refreshMapData() {
  const hour = document.getElementById('map-hour')?.value || 12;
  const weather = document.getElementById('map-weather')?.value || 'Sunny';
  const traffic = document.getElementById('map-traffic')?.value || 'Medium';
  const surge = document.getElementById('map-surge')?.value || 1.0;

  // Fetch zone metrics
  fetch(`/api/zones/metrics?hour=${hour}&weather=${weather}&traffic=${traffic}&surge=${surge}`)
    .then(r => r.json())
    .then(data => {
      if (data.metrics) {
        currentZoneData = data.metrics;
        renderZonesOnMap(data.metrics);
        renderZoneGrid(data.metrics);
      }
    })
    .catch(err => console.error('Map data fetch failed:', err));

  // Fetch signals
  fetch(`/api/signals?hour=${hour}&weather=${weather}&traffic=${traffic}`)
    .then(r => r.json())
    .then(data => {
      updateSignalBar(data);
    })
    .catch(() => {});

  // Also refresh decisions
  refreshDecisions();
}

function renderZonesOnMap(metrics) {
  if (!bangaloreMap || !zoneLayerGroup) return;
  zoneLayerGroup.clearLayers();

  Object.entries(metrics).forEach(([zoneId, zm]) => {
    // Determine color based on risk
    let fillColor;
    const dp = zm.delay_probability || 0;
    if (dp < 0.25) fillColor = '#2ed573';
    else if (dp < 0.45) fillColor = '#f59e0b';
    else if (dp < 0.65) fillColor = '#ff6b6b';
    else fillColor = '#ff4757';

    const fillOpacity = 0.25 + dp * 0.35;

    // Draw zone circle with brighter, thicker border
    const circle = L.circle(zm.centroid, {
      radius: 1400,
      color: fillColor,
      fillColor: fillColor,
      fillOpacity: fillOpacity,
      weight: 3,
      opacity: 0.9,
      dashArray: '6 4'
    }).addTo(zoneLayerGroup);

    // Outer glow ring for emphasis
    L.circle(zm.centroid, {
      radius: 1600,
      color: fillColor,
      fillColor: 'transparent',
      fillOpacity: 0,
      weight: 1.5,
      opacity: 0.3,
      dashArray: '2 6'
    }).addTo(zoneLayerGroup);

    // Popup with zone details
    const popupContent = `
      <div style="min-width:220px;padding:4px">
        <div style="font-family:'Space Grotesk';font-weight:700;font-size:1.05rem;margin-bottom:10px;color:${zm.color || fillColor};border-bottom:1px solid rgba(255,255,255,0.1);padding-bottom:8px">
          📍 ${zm.zone_name}
        </div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:.8rem">
          <div style="color:#9ca3af">📦 Demand</div><div style="text-align:right;font-weight:600;color:#fff">${zm.demand_per_hour?.toFixed(0) || 0}/hr</div>
          <div style="color:#9ca3af">🚴 Riders</div><div style="text-align:right;font-weight:600;color:#fff">${zm.active_riders || 0}</div>
          <div style="color:#9ca3af">⏱️ Avg ETA</div><div style="text-align:right;font-weight:600;color:#fff">${zm.avg_eta_min?.toFixed(1) || 0} min</div>
          <div style="color:#9ca3af">⚠️ Delay Risk</div><div style="text-align:right;font-weight:700;color:${fillColor}">${(dp * 100).toFixed(0)}%</div>
          <div style="color:#9ca3af">📊 Risk Level</div><div style="text-align:right;font-weight:700;text-transform:uppercase;color:${fillColor}">${zm.risk_level}</div>
        </div>
      </div>
    `;
    circle.bindPopup(popupContent, {
      className: 'dark-popup',
      closeButton: true
    });

    // Zone label — larger and brighter
    const label = L.divIcon({
      className: 'zone-map-label',
      html: `<div style="font-family:'Space Grotesk';font-size:12px;font-weight:700;color:${fillColor};text-shadow:0 0 8px ${fillColor}44, 0 2px 8px rgba(0,0,0,.9);text-align:center;white-space:nowrap;pointer-events:none;letter-spacing:0.3px">${zm.zone_name}<br><span style="font-family:'JetBrains Mono';font-size:10px;opacity:.9;background:rgba(0,0,0,0.5);padding:1px 6px;border-radius:4px">${(dp * 100).toFixed(0)}% risk</span></div>`,
      iconSize: [120, 36],
      iconAnchor: [60, 18]
    });
    L.marker(zm.centroid, { icon: label, interactive: false }).addTo(zoneLayerGroup);
  });
}

function renderZoneGrid(metrics) {
  const grid = document.getElementById('zone-grid');
  if (!grid) return;

  grid.innerHTML = Object.entries(metrics).map(([zoneId, zm]) => {
    const dp = zm.delay_probability || 0;
    let riskColor;
    if (dp < 0.25) riskColor = '#2ed573';
    else if (dp < 0.45) riskColor = '#f59e0b';
    else if (dp < 0.65) riskColor = '#ff6b6b';
    else riskColor = '#ff4757';

    return `
      <div class="zone-card" style="--zone-color:${zm.color || riskColor}">
        <div style="position:absolute;top:0;left:0;right:0;height:3px;background:${zm.color || riskColor};border-radius:3px 3px 0 0;opacity:.8"></div>
        <div class="zone-card-name" style="color:${zm.color || '#fff'}">${zm.zone_name}</div>
        <div class="zone-card-metric"><span>Demand</span><span class="val">${zm.demand_per_hour?.toFixed(0) || 0}/hr</span></div>
        <div class="zone-card-metric"><span>Riders</span><span class="val">${zm.active_riders || 0}</span></div>
        <div class="zone-card-metric"><span>Avg ETA</span><span class="val">${zm.avg_eta_min?.toFixed(1) || 0}m</span></div>
        <div class="zone-card-metric"><span>Delay</span><span class="val" style="color:${riskColor}">${(dp * 100).toFixed(0)}%</span></div>
        <div class="zone-card-risk ${zm.risk_level}">${zm.risk_level}</div>
      </div>
    `;
  }).join('');
}

function updateSignalBar(signals) {
  const peakEl = document.getElementById('sig-peak-text');
  const weatherIcon = document.getElementById('sig-weather-icon');
  const weatherText = document.getElementById('sig-weather-text');
  const trafficText = document.getElementById('sig-traffic-text');
  const stressVal = document.getElementById('sig-stress-val');

  if (peakEl && signals.peak_info) {
    peakEl.textContent = signals.peak_info.label || 'Moderate';
    const peakChip = document.getElementById('sig-peak');
    if (peakChip) {
      peakChip.className = 'signal-chip' + (signals.is_peak ? ' warn' : '');
    }
  }
  if (weatherIcon) weatherIcon.textContent = signals.weather_icon || '☀️';
  if (weatherText) weatherText.textContent = signals.weather || 'Sunny';
  if (trafficText) trafficText.textContent = signals.traffic_level || 'Medium';
  if (stressVal) {
    stressVal.textContent = (signals.operational_stress || 0).toFixed(2);
    const stressChip = document.getElementById('sig-stress');
    if (stressChip) {
      const stress = signals.operational_stress || 0;
      stressChip.className = 'signal-chip' + (stress > 0.6 ? ' danger' : stress > 0.3 ? ' warn' : '');
    }
  }

  // Weather chip
  const weatherChip = document.getElementById('sig-weather');
  if (weatherChip) {
    const sev = signals.weather_severity || 0;
    weatherChip.className = 'signal-chip' + (sev >= 4 ? ' danger' : sev >= 2 ? ' warn' : '');
  }

  // Traffic chip
  const trafficChip = document.getElementById('sig-traffic');
  if (trafficChip) {
    const tl = signals.traffic_level || 'Medium';
    trafficChip.className = 'signal-chip' + (tl === 'Jam' ? ' danger' : tl === 'High' ? ' warn' : '');
  }
}


// ═══════════════════════════════════════════════════════════════
//  DECISION INTELLIGENCE UI
// ═══════════════════════════════════════════════════════════════

function refreshDecisions() {
  const hour = document.getElementById('map-hour')?.value || 12;
  const weather = document.getElementById('map-weather')?.value || 'Sunny';
  const traffic = document.getElementById('map-traffic')?.value || 'Medium';
  const surge = document.getElementById('map-surge')?.value || 1.0;

  fetch('/api/decisions', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ hour: parseFloat(hour), weather, traffic, surge: parseFloat(surge) })
  })
    .then(r => r.json())
    .then(data => {
      renderDecisionSummary(data.summary);
      renderDecisionActions(data.actions);
      renderZoneRiskGrid(data.zone_risks);
    })
    .catch(err => console.error('Decisions fetch failed:', err));
}

function renderDecisionSummary(summary) {
  if (!summary) return;

  const statusEl = document.getElementById('ds-status');
  const riskEl = document.getElementById('ds-risk-zones');
  const actionsEl = document.getElementById('ds-actions');
  const delayEl = document.getElementById('ds-delay-reduction');

  if (statusEl) {
    const status = summary.overall_status || 'healthy';
    statusEl.textContent = status.toUpperCase();
    statusEl.style.color = status === 'critical' ? 'var(--red)' :
                           status === 'warning' ? 'var(--amber)' : 'var(--green)';
  }
  if (riskEl) riskEl.textContent = summary.high_risk_zones || 0;
  if (actionsEl) actionsEl.textContent = summary.total_actions || 0;
  if (delayEl) delayEl.textContent = (summary.estimated_total_delay_reduction_pct || 0) + '%';
}

function renderDecisionActions(actions) {
  const container = document.getElementById('decision-actions');
  if (!container || !actions) return;

  if (actions.length === 0) {
    container.innerHTML = `<div class="decision-action-card"><div class="da-icon">✅</div><div class="da-content"><div class="da-title">All systems nominal</div><div class="da-impact">No interventions needed at this time</div></div></div>`;
    return;
  }

  container.innerHTML = actions.map(a => `
    <div class="decision-action-card priority-${a.priority}">
      <div class="da-icon">${a.icon}</div>
      <div class="da-content">
        <div class="da-title">${a.title}</div>
        <div class="da-impact">↗ ${a.impact}</div>
        <div class="da-cost">Cost: ${a.cost}</div>
      </div>
      <div class="da-badge ${a.priority}">${a.priority}</div>
    </div>
  `).join('');
}

function renderZoneRiskGrid(zoneRisks) {
  const grid = document.getElementById('zone-risk-grid');
  if (!grid || !zoneRisks) return;

  grid.innerHTML = Object.entries(zoneRisks).map(([zoneId, zr]) => {
    const score = zr.score || 0;
    let barColor;
    if (score < 30) barColor = '#2ed573';
    else if (score < 50) barColor = '#f59e0b';
    else if (score < 70) barColor = '#ff6b6b';
    else barColor = '#ff4757';

    return `
      <div class="zone-risk-item">
        <div class="zr-name">${zr.zone_name}</div>
        <div class="zr-score" style="color:${barColor}">${score.toFixed(0)}</div>
        <div style="font-size:.65rem;color:var(--text3);text-transform:uppercase">${zr.level}</div>
        <div class="zr-bar"><div class="zr-bar-fill" style="width:${score}%;background:${barColor}"></div></div>
      </div>
    `;
  }).join('');
}


// ═══════════════════════════════════════════════════════════════
//  SCENARIO SIMULATOR UI
// ═══════════════════════════════════════════════════════════════

function initScenarioSimulator() {
  // Slider value displays
  const sliderPairs = [
    ['sc-base-surge', 'sc-base-surge-val', v => v + 'x'],
    ['sc-mod-surge', 'sc-mod-surge-val', v => v + 'x'],
    ['sc-base-rider', 'sc-base-rider-val', v => Math.round(v * 100) + '%'],
    ['sc-mod-rider', 'sc-mod-rider-val', v => Math.round(v * 100) + '%'],
  ];

  sliderPairs.forEach(([sliderId, valId, fmt]) => {
    const slider = document.getElementById(sliderId);
    const valEl = document.getElementById(valId);
    if (slider && valEl) {
      slider.addEventListener('input', () => {
        valEl.textContent = fmt(parseFloat(slider.value));
      });
    }
  });

  // Run Comparison button
  const btn = document.getElementById('btn-scenario');
  if (btn) {
    btn.addEventListener('click', runScenarioComparison);
  }

  // Preset buttons
  document.querySelectorAll('.btn-preset').forEach(btn => {
    btn.addEventListener('click', () => {
      const preset = btn.dataset.preset;
      applyScenarioPreset(preset);
    });
  });
}

function applyScenarioPreset(presetName) {
  fetch('/api/scenario/presets')
    .then(r => r.json())
    .then(presets => {
      const preset = presets[presetName];
      if (!preset) return;

      const p = preset.params;
      const setVal = (id, val) => {
        const el = document.getElementById(id);
        if (el) { el.value = val; el.dispatchEvent(new Event('input')); }
      };

      // Set scenario side
      setVal('sc-mod-weather', p.weather);
      setVal('sc-mod-traffic', p.traffic);
      setVal('sc-mod-surge', p.surge_multiplier);
      setVal('sc-mod-rider', p.rider_availability);
    })
    .catch(() => {});
}

function runScenarioComparison() {
  const baseline = {
    weather: document.getElementById('sc-base-weather')?.value || 'Sunny',
    traffic: document.getElementById('sc-base-traffic')?.value || 'Medium',
    surge_multiplier: parseFloat(document.getElementById('sc-base-surge')?.value || 1.0),
    rider_availability: parseFloat(document.getElementById('sc-base-rider')?.value || 1.0)
  };

  const scenario = {
    weather: document.getElementById('sc-mod-weather')?.value || 'Rainy',
    traffic: document.getElementById('sc-mod-traffic')?.value || 'High',
    surge_multiplier: parseFloat(document.getElementById('sc-mod-surge')?.value || 1.5),
    rider_availability: parseFloat(document.getElementById('sc-mod-rider')?.value || 0.8)
  };

  const btn = document.getElementById('btn-scenario');
  if (btn) {
    btn.textContent = '⏳  Running Simulation...';
    btn.disabled = true;
  }

  fetch('/api/scenario', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ baseline, scenario, start_hour: 11, duration_hours: 4 })
  })
    .then(r => r.json())
    .then(data => {
      renderScenarioResults(data);
      if (btn) {
        btn.textContent = '⚡  RUN COMPARISON';
        btn.disabled = false;
      }
    })
    .catch(err => {
      console.error('Scenario failed:', err);
      if (btn) {
        btn.textContent = '⚡  RUN COMPARISON';
        btn.disabled = false;
      }
    });
}

function renderScenarioResults(data) {
  const container = document.getElementById('scenario-results');
  const grid = document.getElementById('scenario-compare-grid');
  if (!container || !grid) return;

  container.style.display = 'block';

  const b = data.baseline;
  const s = data.scenario;
  const d = data.delta;

  const metrics = [
    { label: 'Avg ETA', baseVal: b.avg_eta_min + ' min', modVal: s.avg_eta_min + ' min',
      delta: d.avg_eta_min, unit: ' min', lowerBetter: true },
    { label: 'Delay Rate', baseVal: b.delay_rate_pct + '%', modVal: s.delay_rate_pct + '%',
      delta: d.delay_rate_pct, unit: '%', lowerBetter: true },
    { label: 'Throughput', baseVal: b.throughput_per_hour + '/hr', modVal: s.throughput_per_hour + '/hr',
      delta: d.throughput_per_hour, unit: '/hr', lowerBetter: false },
    { label: 'Cost/Delivery', baseVal: '₹' + b.cost_per_delivery, modVal: '₹' + s.cost_per_delivery,
      delta: d.cost_per_delivery, unit: '', lowerBetter: true, prefix: '₹' },
    { label: 'Customer Sat.', baseVal: b.customer_satisfaction + '%', modVal: s.customer_satisfaction + '%',
      delta: d.customer_satisfaction, unit: '%', lowerBetter: false },
    { label: 'Lost Revenue', baseVal: '₹' + b.lost_revenue_inr?.toLocaleString(), modVal: '₹' + s.lost_revenue_inr?.toLocaleString(),
      delta: d.lost_revenue_inr, unit: '', lowerBetter: true, prefix: '₹' },
  ];

  grid.innerHTML = metrics.map(m => {
    const deltaNum = m.delta || 0;
    const isGood = m.lowerBetter ? deltaNum < 0 : deltaNum > 0;
    const isBad = m.lowerBetter ? deltaNum > 0 : deltaNum < 0;
    const deltaClass = isBad ? 'negative' : isGood ? 'positive' : 'neutral';
    const arrow = deltaNum > 0 ? '↑' : deltaNum < 0 ? '↓' : '→';
    const modColor = isBad ? 'var(--red)' : isGood ? 'var(--green)' : 'var(--text1)';

    return `
      <div class="scenario-metric-card">
        <div class="sc-metric-label">${m.label}</div>
        <div class="sc-metric-row">
          <span class="sc-base-val">${m.baseVal}</span>
          <span class="sc-arrow">→</span>
          <span class="sc-mod-val" style="color:${modColor}">${m.modVal}</span>
        </div>
        <div class="sc-delta ${deltaClass}">${arrow} ${Math.abs(deltaNum).toFixed(1)}${m.unit}</div>
      </div>
    `;
  }).join('');

  // Scroll to results
  container.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}


// ═══════════════════════════════════════════════════════════════
//  INITIALIZE NEW MODULES
// ═══════════════════════════════════════════════════════════════

// Wait for DOM and Leaflet to be ready
window.addEventListener('load', () => {
  // Small delay to let existing modules initialize first
  setTimeout(() => {
    initMapEngine();
    initScenarioSimulator();
  }, 3200);  // after loader animation completes
});
