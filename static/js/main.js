/* ============================================
   HOTEL MANAGEMENT SYSTEM - MAIN JS
   ============================================ */

'use strict';

/* ── Sidebar Toggle ── */
const HMS = {
  init() {
    this.sidebar      = document.querySelector('.sidebar');
    this.mainContent  = document.querySelector('.main-content');
    this.navbar       = document.querySelector('.navbar');
    this.sidebarToggle= document.querySelector('[data-sidebar-toggle]');
    this.mobileToggle = document.querySelector('[data-mobile-toggle]');

    this._bindSidebar();
    this._bindDropdowns();
    this._bindTabs();
    this._bindModals();
    this._bindTooltips();
    this._bindSortable();
    this._initCharts();
    this._bindSearchHighlight();
  },

  /* ── Sidebar ── */
  _bindSidebar() {
    if (!this.sidebarToggle) return;

    this.sidebarToggle.addEventListener('click', () => {
      const collapsed = this.sidebar.classList.toggle('collapsed');
      this.mainContent?.classList.toggle('sidebar-collapsed', collapsed);
      this.navbar?.classList.toggle('sidebar-collapsed', collapsed);
      localStorage.setItem('sidebar_collapsed', collapsed ? '1' : '0');
    });

    // Restore state
    if (localStorage.getItem('sidebar_collapsed') === '1') {
      this.sidebar?.classList.add('collapsed');
      this.mainContent?.classList.add('sidebar-collapsed');
      this.navbar?.classList.add('sidebar-collapsed');
    }

    // Mobile
    this.mobileToggle?.addEventListener('click', () => {
      this.sidebar?.classList.toggle('mobile-open');
    });

    // Close sidebar on outside click (mobile)
    document.addEventListener('click', (e) => {
      if (window.innerWidth <= 768 &&
          this.sidebar?.classList.contains('mobile-open') &&
          !this.sidebar.contains(e.target) &&
          !this.mobileToggle?.contains(e.target)) {
        this.sidebar.classList.remove('mobile-open');
      }
    });
  },

  /* ── Dropdowns ── */
  _bindDropdowns() {
    document.querySelectorAll('[data-dropdown]').forEach(trigger => {
      const target = document.querySelector(trigger.dataset.dropdown);
      if (!target) return;

      trigger.addEventListener('click', (e) => {
        e.stopPropagation();
        const isOpen = target.classList.contains('open');
        document.querySelectorAll('.dropdown-menu.open').forEach(m => m.classList.remove('open'));
        if (!isOpen) target.classList.add('open');
      });
    });

    document.addEventListener('click', () => {
      document.querySelectorAll('.dropdown-menu.open').forEach(m => m.classList.remove('open'));
    });
  },

  /* ── Tabs ── */
  _bindTabs() {
    document.querySelectorAll('.tab-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const container = btn.closest('[data-tabs]') || btn.closest('.tabs')?.parentElement;
        const target    = btn.dataset.tab;
        if (!target) return;

        // Deactivate all
        container?.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        container?.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));

        // Activate
        btn.classList.add('active');
        const panel = container?.querySelector(`[data-tab-panel="${target}"]`);
        panel?.classList.add('active');
      });
    });

    // Activate first tab if none active
    document.querySelectorAll('[data-tabs]').forEach(container => {
      if (!container.querySelector('.tab-btn.active')) {
        container.querySelector('.tab-btn')?.click();
      }
    });
  },

  /* ── Modals ── */
  _bindModals() {
    // Open
    document.querySelectorAll('[data-modal-open]').forEach(btn => {
      btn.addEventListener('click', () => {
        const modal = document.querySelector(`#${btn.dataset.modalOpen}`);
        modal?.classList.add('open');
        document.body.style.overflow = 'hidden';
      });
    });

    // Close
    document.querySelectorAll('[data-modal-close]').forEach(btn => {
      btn.addEventListener('click', () => {
        btn.closest('.modal-overlay')?.classList.remove('open');
        document.body.style.overflow = '';
      });
    });

    // Backdrop
    document.querySelectorAll('.modal-overlay').forEach(overlay => {
      overlay.addEventListener('click', (e) => {
        if (e.target === overlay) {
          overlay.classList.remove('open');
          document.body.style.overflow = '';
        }
      });
    });

    // Escape
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        document.querySelectorAll('.modal-overlay.open').forEach(o => {
          o.classList.remove('open');
          document.body.style.overflow = '';
        });
      }
    });
  },

  /* ── Tooltips ── */
  _bindTooltips() {
    const tip = document.createElement('div');
    tip.id = 'tooltip';
    tip.style.cssText = `
      position:fixed; background:var(--bg-elevated); border:1px solid var(--border-light);
      color:var(--text-secondary); padding:.3rem .6rem; border-radius:4px; font-size:.75rem;
      pointer-events:none; z-index:9999; white-space:nowrap; opacity:0; transition:opacity .15s;
    `;
    document.body.appendChild(tip);

    document.querySelectorAll('[data-tip]').forEach(el => {
      el.addEventListener('mouseenter', (e) => {
        tip.textContent = el.dataset.tip;
        tip.style.opacity = '1';
        this._positionTip(e, tip);
      });
      el.addEventListener('mousemove', (e) => this._positionTip(e, tip));
      el.addEventListener('mouseleave', () => { tip.style.opacity = '0'; });
    });
  },

  _positionTip(e, tip) {
    tip.style.left = (e.clientX + 10) + 'px';
    tip.style.top  = (e.clientY - 28) + 'px';
  },

  /* ── Table sorting ── */
  _bindSortable() {
    document.querySelectorAll('th.sortable').forEach(th => {
      th.addEventListener('click', () => {
        const table = th.closest('table');
        const tbody = table?.querySelector('tbody');
        if (!tbody) return;

        const col   = [...th.parentElement.children].indexOf(th);
        const asc   = th.dataset.sort !== 'asc';

        // Reset all
        table.querySelectorAll('th.sortable').forEach(t => { delete t.dataset.sort; t.querySelector('.sort-icon')?.remove(); });

        th.dataset.sort = asc ? 'asc' : 'desc';
        const icon = document.createElement('span');
        icon.className = 'sort-icon';
        icon.textContent = asc ? ' ↑' : ' ↓';
        th.appendChild(icon);

        const rows = [...tbody.querySelectorAll('tr')];
        rows.sort((a, b) => {
          const av = a.cells[col]?.textContent.trim() || '';
          const bv = b.cells[col]?.textContent.trim() || '';
          const n  = (v) => parseFloat(v.replace(/[^0-9.-]/g, ''));
          const an = n(av), bn = n(bv);
          if (!isNaN(an) && !isNaN(bn)) return asc ? an - bn : bn - an;
          return asc ? av.localeCompare(bv) : bv.localeCompare(av);
        });

        rows.forEach(r => tbody.appendChild(r));
      });
    });
  },

  /* ── Search highlight ── */
  _bindSearchHighlight() {
    const searchInputs = document.querySelectorAll('[data-table-search]');
    searchInputs.forEach(input => {
      const tableId = input.dataset.tableSearch;
      const table   = document.querySelector(`#${tableId}`);
      if (!table) return;

      input.addEventListener('input', () => {
        const q = input.value.toLowerCase();
        table.querySelectorAll('tbody tr').forEach(row => {
          const text = row.textContent.toLowerCase();
          row.style.display = text.includes(q) ? '' : 'none';
        });
      });
    });
  },

  /* ── Charts (simple canvas bars) ── */
  _initCharts() {
    document.querySelectorAll('[data-chart]').forEach(canvas => {
      const type = canvas.dataset.chart;
      if (type === 'bar')    this._drawBarChart(canvas);
      if (type === 'line')   this._drawLineChart(canvas);
      if (type === 'donut')  this._drawDonut(canvas);
    });
  },

  _drawBarChart(canvas) {
    const ctx = canvas.getContext('2d');
    const data = JSON.parse(canvas.dataset.values || '[]');
    const labels = JSON.parse(canvas.dataset.labels || '[]');
    if (!data.length) return;

    const W = canvas.width = canvas.offsetWidth || 400;
    const H = canvas.height = canvas.offsetHeight || 240;
    const pad = { top: 20, right: 20, bottom: 40, left: 50 };
    const chartW = W - pad.left - pad.right;
    const chartH = H - pad.top - pad.bottom;
    const max = Math.max(...data) * 1.1;
    const bw  = chartW / data.length * .6;
    const gap = chartW / data.length;

    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = 'rgba(201,168,76,0)';

    // Grid lines
    ctx.strokeStyle = 'rgba(42,42,42,.8)';
    ctx.lineWidth = 1;
    for (let i = 0; i <= 4; i++) {
      const y = pad.top + chartH * (1 - i / 4);
      ctx.beginPath();
      ctx.moveTo(pad.left, y);
      ctx.lineTo(pad.left + chartW, y);
      ctx.stroke();
      ctx.fillStyle = '#5a5040';
      ctx.font = '10px DM Sans, sans-serif';
      ctx.textAlign = 'right';
      ctx.fillText(Math.round(max * i / 4), pad.left - 6, y + 4);
    }

    // Bars
    data.forEach((val, i) => {
      const x = pad.left + gap * i + (gap - bw) / 2;
      const bh = (val / max) * chartH;
      const y  = pad.top + chartH - bh;

      const grad = ctx.createLinearGradient(0, y, 0, y + bh);
      grad.addColorStop(0, '#c9a84c');
      grad.addColorStop(1, 'rgba(201,168,76,.3)');
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.roundRect(x, y, bw, bh, [3, 3, 0, 0]);
      ctx.fill();

      // Label
      if (labels[i]) {
        ctx.fillStyle = '#5a5040';
        ctx.font = '10px DM Sans, sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText(labels[i], x + bw / 2, pad.top + chartH + 18);
      }
    });
  },

  _drawLineChart(canvas) {
    const ctx = canvas.getContext('2d');
    const data = JSON.parse(canvas.dataset.values || '[]');
    const labels = JSON.parse(canvas.dataset.labels || '[]');
    if (data.length < 2) return;

    const W = canvas.width = canvas.offsetWidth || 400;
    const H = canvas.height = canvas.offsetHeight || 240;
    const pad = { top: 20, right: 20, bottom: 40, left: 50 };
    const chartW = W - pad.left - pad.right;
    const chartH = H - pad.top - pad.bottom;
    const max = Math.max(...data) * 1.1;
    const min = Math.min(...data) * .9;
    const range = max - min;

    ctx.clearRect(0, 0, W, H);

    const px = (i) => pad.left + (i / (data.length - 1)) * chartW;
    const py = (v) => pad.top + chartH - ((v - min) / range) * chartH;

    // Grid
    ctx.strokeStyle = 'rgba(42,42,42,.8)';
    ctx.lineWidth = 1;
    for (let i = 0; i <= 4; i++) {
      const y = pad.top + chartH * i / 4;
      ctx.beginPath(); ctx.moveTo(pad.left, y); ctx.lineTo(pad.left + chartW, y); ctx.stroke();
      ctx.fillStyle = '#5a5040';
      ctx.font = '10px DM Sans, sans-serif'; ctx.textAlign = 'right';
      ctx.fillText(Math.round(max - (max - min) * i / 4), pad.left - 6, y + 4);
    }

    // Area fill
    ctx.beginPath();
    ctx.moveTo(px(0), py(data[0]));
    data.forEach((v, i) => { if (i > 0) ctx.lineTo(px(i), py(v)); });
    ctx.lineTo(px(data.length - 1), pad.top + chartH);
    ctx.lineTo(px(0), pad.top + chartH);
    ctx.closePath();
    const areaGrad = ctx.createLinearGradient(0, pad.top, 0, pad.top + chartH);
    areaGrad.addColorStop(0, 'rgba(201,168,76,.2)');
    areaGrad.addColorStop(1, 'rgba(201,168,76,0)');
    ctx.fillStyle = areaGrad;
    ctx.fill();

    // Line
    ctx.beginPath();
    ctx.moveTo(px(0), py(data[0]));
    data.forEach((v, i) => { if (i > 0) ctx.lineTo(px(i), py(v)); });
    ctx.strokeStyle = '#c9a84c';
    ctx.lineWidth = 2;
    ctx.lineJoin = 'round';
    ctx.stroke();

    // Dots
    data.forEach((v, i) => {
      ctx.beginPath();
      ctx.arc(px(i), py(v), 3.5, 0, Math.PI * 2);
      ctx.fillStyle = '#c9a84c';
      ctx.fill();
    });

    // Labels
    labels.forEach((l, i) => {
      ctx.fillStyle = '#5a5040';
      ctx.font = '10px DM Sans, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(l, px(i), pad.top + chartH + 18);
    });
  },

  _drawDonut(canvas) {
    const ctx = canvas.getContext('2d');
    const data   = JSON.parse(canvas.dataset.values || '[]');
    const labels = JSON.parse(canvas.dataset.labels || '[]');
    const colors = ['#c9a84c', '#5a9fd4', '#4caf7d', '#e05252', '#e8a23a'];
    if (!data.length) return;

    const W = canvas.width = canvas.offsetWidth || 200;
    const H = canvas.height = canvas.offsetHeight || 200;
    const cx = W / 2, cy = H / 2;
    const r = Math.min(W, H) / 2 - 20;
    const total = data.reduce((a, b) => a + b, 0);
    let startAngle = -Math.PI / 2;

    ctx.clearRect(0, 0, W, H);

    data.forEach((val, i) => {
      const slice = (val / total) * Math.PI * 2;
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.arc(cx, cy, r, startAngle, startAngle + slice);
      ctx.closePath();
      ctx.fillStyle = colors[i % colors.length];
      ctx.fill();

      // Inner gap
      ctx.beginPath();
      ctx.arc(cx, cy, r * .65, 0, Math.PI * 2);
      ctx.fillStyle = getComputedStyle(document.documentElement).getPropertyValue('--bg-card') || '#1a1a1a';
      ctx.fill();

      startAngle += slice;
    });

    // Center text
    ctx.textAlign = 'center';
    ctx.fillStyle = '#f0ead8';
    ctx.font = `bold 18px Cormorant Garamond, serif`;
    ctx.fillText(total, cx, cy + 4);
    ctx.font = '10px DM Sans, sans-serif';
    ctx.fillStyle = '#5a5040';
    ctx.fillText('Total', cx, cy + 18);
  }
};

/* ── Toast ── */
function showToast(message, type = 'info', duration = 4000) {
  let container = document.querySelector('.toast-container');
  if (!container) {
    container = document.createElement('div');
    container.className = 'toast-container';
    document.body.appendChild(container);
  }

  const icons = {
    success: `<svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M20 6L9 17l-5-5"/></svg>`,
    warning: `<svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M12 9v4m0 4h.01M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/></svg>`,
    danger:  `<svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><path d="M15 9l-6 6M9 9l6 6"/></svg>`,
    info:    `<svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><path d="M12 8v4m0 4h.01"/></svg>`,
  };

  const colorMap = {
    success: 'var(--success)', warning: 'var(--warning)', danger: 'var(--danger)', info: 'var(--info)'
  };

  const toast = document.createElement('div');
  toast.className = 'toast';
  toast.innerHTML = `
    <span style="color:${colorMap[type] || colorMap.info};flex-shrink:0">${icons[type] || icons.info}</span>
    <span style="color:var(--text-secondary);flex:1">${message}</span>
    <button onclick="this.closest('.toast').remove()" style="background:none;border:none;color:var(--text-muted);cursor:pointer;padding:0 0 0 .5rem;font-size:1rem">×</button>
  `;

  container.appendChild(toast);

  if (duration > 0) {
    setTimeout(() => {
      toast.classList.add('removing');
      setTimeout(() => toast.remove(), 300);
    }, duration);
  }
}

/* ── Confirm dialog ── */
function confirmAction(message, onConfirm) {
  let overlay = document.querySelector('#confirm-overlay');
  if (!overlay) {
    overlay = document.createElement('div');
    overlay.id = 'confirm-overlay';
    overlay.className = 'modal-overlay';
    overlay.innerHTML = `
      <div class="modal" style="max-width:380px">
        <div class="modal-header">
          <span class="modal-title">Confirm Action</span>
        </div>
        <div class="modal-body">
          <p id="confirm-message" style="color:var(--text-secondary);margin-bottom:0"></p>
        </div>
        <div class="modal-footer">
          <button class="btn btn-outline" id="confirm-cancel">Cancel</button>
          <button class="btn btn-danger" id="confirm-ok">Confirm</button>
        </div>
      </div>
    `;
    document.body.appendChild(overlay);

    overlay.querySelector('#confirm-cancel').addEventListener('click', () => {
      overlay.classList.remove('open');
      document.body.style.overflow = '';
    });
  }

  overlay.querySelector('#confirm-message').textContent = message;
  overlay.classList.add('open');
  document.body.style.overflow = 'hidden';

  const btn = overlay.querySelector('#confirm-ok');
  const newBtn = btn.cloneNode(true);
  btn.replaceWith(newBtn);

  newBtn.addEventListener('click', () => {
    overlay.classList.remove('open');
    document.body.style.overflow = '';
    onConfirm();
  });
}

/* ── Print ── */
function printPage(selector) {
  const el = selector ? document.querySelector(selector) : document.body;
  const win = window.open('', '_blank');
  win.document.write(`
    <html><head><title>Print</title>
    <link rel="stylesheet" href="../static/css/main.css">
    <style>body{background:#fff;color:#000}*{-webkit-print-color-adjust:exact}</style>
    </head><body>${el.innerHTML}</body></html>
  `);
  win.document.close();
  win.print();
}

/* ── Format helpers ── */
function formatCurrency(amount, currency = 'NPR') {
  return new Intl.NumberFormat('en-NP', { style: 'currency', currency }).format(amount);
}

function formatDate(date, opts = {}) {
  return new Intl.DateTimeFormat('en-GB', { day: '2-digit', month: 'short', year: 'numeric', ...opts }).format(new Date(date));
}

/* ── Auto-init ── */
document.addEventListener('DOMContentLoaded', () => HMS.init());
// Currency formatting for Nepali Rupees
function formatNPR(amount) {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'NPR',
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    }).format(amount).replace('NPR', 'रु');
}

// Format number with Indian numbering system (lakhs, crores)
function formatIndianNumber(amount) {
    if (amount >= 10000000) {
        return 'रु ' + (amount / 10000000).toFixed(2) + ' Cr';
    }
    if (amount >= 100000) {
        return 'रु ' + (amount / 100000).toFixed(2) + ' L';
    }
    if (amount >= 1000) {
        return 'रु ' + (amount / 1000).toFixed(1) + 'k';
    }
    return 'रु ' + amount.toLocaleString('en-IN');
}