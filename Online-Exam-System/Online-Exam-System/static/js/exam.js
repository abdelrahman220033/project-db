/* ============================================================
   exam.js — Online Examination System
   Exam logic: timer, question navigation, progress, submit
   ============================================================ */

'use strict';

// ── STATE ─────────────────────────────────────────────────────
let currentIndex = 0;
let answered = new Set();
const totalQ = typeof TOTAL_QUESTIONS !== 'undefined' ? TOTAL_QUESTIONS : 0;
const durationMin = typeof DURATION_MINUTES !== 'undefined' ? DURATION_MINUTES : 30;

// ── TIMER ─────────────────────────────────────────────────────
let secondsLeft = durationMin * 60;

function formatTime(s) {
    const m = Math.floor(s / 60);
    const sec = s % 60;
    return `${String(m).padStart(2,'0')}:${String(sec).padStart(2,'0')}`;
}

const timerEl = document.getElementById('timerDisplay');
const timerWrap = document.getElementById('examTimer');

const timerInterval = setInterval(() => {
    secondsLeft--;
    if (timerEl) timerEl.textContent = formatTime(secondsLeft);

    // Warning when ≤ 5 minutes
    if (secondsLeft <= 300 && timerWrap) {
        timerWrap.classList.add('timer-warning');
    }

    if (secondsLeft <= 0) {
        clearInterval(timerInterval);
        // Auto-submit
        showToast('Time is up! Submitting your exam…', 'warning');
        setTimeout(() => document.getElementById('examForm').submit(), 1500);
    }
}, 1000);

// ── QUESTION NAVIGATION ───────────────────────────────────────
function showQuestion(index) {
    // Hide all
    document.querySelectorAll('.question-card').forEach(card => {
        card.style.display = 'none';
    });

    // Show current
    const card = document.getElementById('question-' + index);
    if (card) {
        card.style.display = 'block';
        card.style.animation = 'none';
        requestAnimationFrame(() => { card.style.animation = 'fadeUp 0.35s ease'; });
    }

    // Update nav buttons
    document.querySelectorAll('.nav-btn').forEach((btn, i) => {
        btn.classList.remove('is-current');
        if (answered.has(i)) btn.classList.add('is-answered');
        else btn.classList.remove('is-answered');
    });
    const navBtn = document.getElementById('nav-' + (index + 1));
    if (navBtn) navBtn.classList.add('is-current');

    // Update progress
    updateProgress();
}

function goToQuestion(index) {
    currentIndex = index;
    showQuestion(index);
}

function nextQuestion() {
    if (currentIndex < totalQ - 1) {
        currentIndex++;
        showQuestion(currentIndex);
    }
}

function prevQuestion() {
    if (currentIndex > 0) {
        currentIndex--;
        showQuestion(currentIndex);
    }
}

// ── MARK ANSWERED ─────────────────────────────────────────────
function markAnswered(questionCardIndex) {
    // questionCardIndex here is the loop.index0 passed from template
    // We need to find which nav button to mark
    // The question-card's data-index attribute holds the 0-based index
    const card = document.querySelector(`.question-card[data-index="${questionCardIndex}"]`);
    if (!card) {
        // fallback: mark current
        answered.add(currentIndex);
    } else {
        const idx = parseInt(card.getAttribute('data-index'));
        answered.add(idx);
    }
    updateProgress();

    // Update nav btn
    document.querySelectorAll('.nav-btn').forEach((btn, i) => {
        if (answered.has(i)) btn.classList.add('is-answered');
        else btn.classList.remove('is-answered');
    });
}

function updateProgress() {
    const pct = totalQ > 0 ? (answered.size / totalQ * 100) : 0;
    const fill = document.getElementById('progressFill');
    const label = document.getElementById('progressLabel');
    if (fill) fill.style.width = pct + '%';
    if (label) label.textContent = answered.size + ' / ' + totalQ;
}

// ── SUBMIT MODAL ──────────────────────────────────────────────
function confirmSubmit() {
    const modalEl = document.getElementById('submitModal');
    const countEl = document.getElementById('answeredCount');
    if (countEl) countEl.textContent = answered.size;
    if (modalEl) modalEl.classList.add('active');
}

function closeModal() {
    const modalEl = document.getElementById('submitModal');
    if (modalEl) modalEl.classList.remove('active');
}

// Close modal on overlay click
document.getElementById('submitModal')?.addEventListener('click', function(e) {
    if (e.target === this) closeModal();
});

// Close on Escape
document.addEventListener('keydown', e => {
    if (e.key === 'Escape') closeModal();
    if (e.key === 'ArrowRight' || e.key === 'ArrowDown') nextQuestion();
    if (e.key === 'ArrowLeft'  || e.key === 'ArrowUp')   prevQuestion();
});

// ── TOAST NOTIFICATION ────────────────────────────────────────
function showToast(message, type = 'info') {
    const container = document.getElementById('flashContainer')
        || (() => {
            const c = document.createElement('div');
            c.id = 'flashContainer';
            c.className = 'flash-container';
            document.body.appendChild(c);
            return c;
        })();

    const toast = document.createElement('div');
    toast.className = `flash flash-${type}`;
    const icons = { success:'fa-circle-check', error:'fa-circle-xmark', warning:'fa-triangle-exclamation', info:'fa-circle-info' };
    toast.innerHTML = `<i class="fa-solid ${icons[type] || icons.info}"></i><span>${message}</span>`;
    container.appendChild(toast);
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(20px)';
        toast.style.transition = 'all 0.4s ease';
        setTimeout(() => toast.remove(), 400);
    }, 3500);
}

// ── INIT ──────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    showQuestion(0);

    // Detect already-selected radio inputs (page reload edge case)
    document.querySelectorAll('.choice-radio:checked').forEach(radio => {
        const card = radio.closest('.question-card');
        if (card) {
            const idx = parseInt(card.getAttribute('data-index'));
            answered.add(idx);
        }
    });

    updateProgress();
});
