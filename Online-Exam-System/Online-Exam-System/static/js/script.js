/* ============================================================
   script.js — Online Examination System
   Core JS: particles, navbar, language switcher, flash auto-dismiss
   ============================================================ */

'use strict';

// ── LANGUAGE SYSTEM ──────────────────────────────────────────
(function initLanguage() {
    const savedLang = localStorage.getItem('examLang') || 'en';
    applyLanguage(savedLang);

    const btn = document.getElementById('langToggle');
    if (btn) {
        btn.addEventListener('click', () => {
            const current = document.documentElement.getAttribute('data-lang') || 'en';
            const next = current === 'en' ? 'ar' : 'en';
            applyLanguage(next);

            // Persist to server session
            fetch('/set_language', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ lang: next })
            }).catch(() => {});
        });
    }
})();

function applyLanguage(lang) {
    const html = document.documentElement;
    html.setAttribute('data-lang', lang);
    html.setAttribute('dir', lang === 'ar' ? 'rtl' : 'ltr');
    html.setAttribute('lang', lang);
    localStorage.setItem('examLang', lang);

    // Toggle lang-btn spans
    const enSpan = document.querySelector('#langToggle .lang-en');
    const arSpan = document.querySelector('#langToggle .lang-ar');
    if (enSpan && arSpan) {
        enSpan.style.display = lang === 'ar' ? 'none' : 'inline';
        arSpan.style.display = lang === 'ar' ? 'inline' : 'none';
    }

    // Toggle .lang-en / .lang-ar elements
    document.querySelectorAll('.lang-en').forEach(el => {
        el.style.display = lang === 'ar' ? 'none' : '';
    });
    document.querySelectorAll('.lang-ar').forEach(el => {
        el.style.display = lang === 'ar' ? '' : 'none';
    });

    // Translate [data-en] / [data-ar] elements
    document.querySelectorAll('[data-en]').forEach(el => {
        const txt = el.getAttribute(lang === 'ar' ? 'data-ar' : 'data-en');
        if (txt) el.textContent = txt;
    });
}

// ── NAVBAR SCROLL ─────────────────────────────────────────────
window.addEventListener('scroll', () => {
    const nav = document.getElementById('navbar');
    if (nav) {
        nav.classList.toggle('scrolled', window.scrollY > 20);
    }
}, { passive: true });

// ── AUTO-DISMISS FLASH MESSAGES ───────────────────────────────
setTimeout(() => {
    document.querySelectorAll('.flash').forEach(el => {
        el.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
        el.style.opacity = '0';
        el.style.transform = 'translateX(20px)';
        setTimeout(() => el.remove(), 400);
    });
}, 4500);

// ── PASSWORD VISIBILITY TOGGLE ────────────────────────────────
function togglePassword(fieldId) {
    const input = document.getElementById(fieldId);
    const icon  = document.getElementById(fieldId + '-icon');
    if (!input) return;
    const isText = input.type === 'text';
    input.type = isText ? 'password' : 'text';
    if (icon) {
        icon.classList.toggle('fa-eye', isText);
        icon.classList.toggle('fa-eye-slash', !isText);
    }
}

// ── PARTICLE CANVAS BACKGROUND ───────────────────────────────
(function initParticles() {
    const canvas = document.getElementById('particleCanvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    let W, H, particles = [];
    const COUNT = window.innerWidth < 768 ? 40 : 80;

    class Particle {
        constructor() { this.reset(true); }
        reset(initial) {
            this.x = Math.random() * W;
            this.y = initial ? Math.random() * H : H + 10;
            this.r = Math.random() * 1.5 + 0.3;
            this.speed = Math.random() * 0.4 + 0.1;
            this.drift = (Math.random() - 0.5) * 0.15;
            this.opacity = Math.random() * 0.5 + 0.1;
            this.hue = Math.random() < 0.5 ? 210 : 185; // blue or cyan
        }
        update() {
            this.y -= this.speed;
            this.x += this.drift;
            if (this.y < -10) this.reset(false);
        }
        draw() {
            ctx.save();
            ctx.globalAlpha = this.opacity;
            ctx.fillStyle = `hsl(${this.hue}, 80%, 65%)`;
            ctx.shadowColor = `hsl(${this.hue}, 80%, 65%)`;
            ctx.shadowBlur = 6;
            ctx.beginPath();
            ctx.arc(this.x, this.y, this.r, 0, Math.PI * 2);
            ctx.fill();
            ctx.restore();
        }
    }

    function resize() {
        W = canvas.width  = window.innerWidth;
        H = canvas.height = window.innerHeight;
    }

    function init() {
        resize();
        particles = Array.from({ length: COUNT }, () => new Particle());
    }

    function loop() {
        ctx.clearRect(0, 0, W, H);
        particles.forEach(p => { p.update(); p.draw(); });
        requestAnimationFrame(loop);
    }

    window.addEventListener('resize', resize, { passive: true });
    init();
    loop();
})();

// ── ANIMATED COUNTER (for dashboard stat values) ──────────────
document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.stat-value').forEach(el => {
        const raw = el.textContent.trim();
        const num = parseFloat(raw);
        if (isNaN(num) || raw.includes('—')) return;
        el.textContent = '0';
        let current = 0;
        const step = num / 40;
        const iv = setInterval(() => {
            current = Math.min(current + step, num);
            el.textContent = raw.includes('%')
                ? Math.round(current) + '%'
                : Math.round(current);
            if (current >= num) clearInterval(iv);
        }, 20);
    });

    // Card entrance animation
    document.querySelectorAll('.glass-card').forEach((card, i) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        card.style.transition = `opacity 0.5s ease ${i * 0.07}s, transform 0.5s ease ${i * 0.07}s`;
        requestAnimationFrame(() => {
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        });
    });
});
