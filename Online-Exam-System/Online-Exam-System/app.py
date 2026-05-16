# ============================================================
# app.py — Main Flask Application
# Online Examination System
# ============================================================

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, jsonify
)
import mysql.connector
from mysql.connector import Error
import bcrypt
from functools import wraps
from config import Config
import re

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = Config.SECRET_KEY


# ============================================================
# DATABASE HELPERS
# ============================================================

def get_db():
    """Return a fresh MySQL connection."""
    try:
        conn = mysql.connector.connect(
            host=Config.MYSQL_HOST,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            database=Config.MYSQL_DB,
            port=Config.MYSQL_PORT,
            charset='utf8mb4',
            use_unicode=True
        )
        return conn
    except Error as e:
        print(f"[DB ERROR] {e}")
        return None


def query_db(sql, params=(), fetchone=False, commit=False):
    """
    Execute a parameterised SQL statement.
    Returns rows on SELECT, lastrowid on INSERT, True on UPDATE/DELETE.
    Returns None on error.
    """
    conn = get_db()
    if conn is None:
        return None
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params)
        if commit:
            conn.commit()
            return cursor.lastrowid
        if fetchone:
            return cursor.fetchone()
        return cursor.fetchall()
    except Error as e:
        print(f"[QUERY ERROR] {e}")
        return None
    finally:
        try:
            cursor.close()
            conn.close()
        except Exception:
            pass


# ============================================================
# AUTH DECORATOR
# ============================================================

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated


# ============================================================
# ROUTES — PUBLIC
# ============================================================

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


# ── REGISTER ─────────────────────────────────────────────────
@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        full_name  = request.form.get('full_name', '').strip()
        email      = request.form.get('email', '').strip().lower()
        password   = request.form.get('password', '')
        confirm_pw = request.form.get('confirm_password', '')
        student_id = request.form.get('student_id', '').strip()

        # ── Validation ────────────────────────────────────────
        errors = []
        if not full_name or len(full_name) < 3:
            errors.append('Full name must be at least 3 characters.')
        if not re.match(r'^[\w.+-]+@[\w-]+\.\w{2,}$', email):
            errors.append('Please enter a valid email address.')
        if len(password) < 8:
            errors.append('Password must be at least 8 characters.')
        if not re.search(r'[A-Z]', password):
            errors.append('Password must contain at least one uppercase letter.')
        if not re.search(r'\d', password):
            errors.append('Password must contain at least one number.')
        if password != confirm_pw:
            errors.append('Passwords do not match.')

        existing = query_db('SELECT id FROM users WHERE email=%s', (email,), fetchone=True)
        if existing:
            errors.append('An account with this email already exists.')

        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('register.html',
                                   full_name=full_name, email=email,
                                   student_id=student_id)

        # ── Hash password & insert ────────────────────────────
        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        uid = query_db(
            'INSERT INTO users (full_name, email, password, student_id) VALUES (%s,%s,%s,%s)',
            (full_name, email, hashed, student_id),
            commit=True
        )
        if uid:
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Registration failed. Please try again.', 'error')

    return render_template('register.html')


# ── LOGIN ─────────────────────────────────────────────────────
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not email or not password:
            flash('Please fill in all fields.', 'error')
            return render_template('login.html', email=email)

        user = query_db('SELECT * FROM users WHERE email=%s', (email,), fetchone=True)

        if user and bcrypt.checkpw(password.encode(), user['password'].encode()):
            session.permanent = True
            session['user_id']   = user['id']
            session['full_name'] = user['full_name']
            session['email']     = user['email']
            session['student_id'] = user.get('student_id', '')
            flash(f"Welcome back, {user['full_name']}!", 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'error')

    return render_template('login.html')


# ── LOGOUT ────────────────────────────────────────────────────
@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('login'))


# ============================================================
# ROUTES — PROTECTED
# ============================================================

# ── DASHBOARD ─────────────────────────────────────────────────
@app.route('/dashboard')
@login_required
def dashboard():
    user_id = session['user_id']

    # Get active exams
    exams = query_db('SELECT * FROM exams WHERE is_active=1 ORDER BY created_at DESC') or []

    # Check which exams the user has already attempted
    attempted = query_db(
        'SELECT exam_id FROM results WHERE user_id=%s', (user_id,)
    ) or []
    attempted_ids = {r['exam_id'] for r in attempted}

    # Get user's results
    results = query_db(
        '''SELECT r.*, e.title, e.title_ar, e.pass_score
           FROM results r
           JOIN exams e ON r.exam_id = e.id
           WHERE r.user_id = %s
           ORDER BY r.submitted_at DESC''',
        (user_id,)
    ) or []

    return render_template('dashboard.html',
                           exams=exams,
                           attempted_ids=attempted_ids,
                           results=results)


# ── EXAM ──────────────────────────────────────────────────────
@app.route('/exam/<int:exam_id>')
@login_required
def exam(exam_id):
    user_id = session['user_id']

    # Check if already attempted
    existing = query_db(
        'SELECT id FROM results WHERE user_id=%s AND exam_id=%s',
        (user_id, exam_id), fetchone=True
    )
    if existing:
        flash('You have already completed this exam. Only one attempt is allowed.', 'warning')
        return redirect(url_for('result', exam_id=exam_id))

    # Load exam
    exam_data = query_db('SELECT * FROM exams WHERE id=%s AND is_active=1', (exam_id,), fetchone=True)
    if not exam_data:
        flash('Exam not found or inactive.', 'error')
        return redirect(url_for('dashboard'))

    # Load questions with choices
    questions = query_db(
        'SELECT * FROM questions WHERE exam_id=%s ORDER BY order_num',
        (exam_id,)
    ) or []

    for q in questions:
        if q['question_type'] == 'mcq':
            q['choices'] = query_db(
                'SELECT * FROM choices WHERE question_id=%s ORDER BY choice_key',
                (q['id'],)
            ) or []
        else:
            q['choices'] = []

    return render_template('exam.html', exam=exam_data, questions=questions)


# ── SUBMIT EXAM ───────────────────────────────────────────────
@app.route('/submit_exam', methods=['POST'])
@login_required
def submit_exam():
    user_id = session['user_id']
    exam_id = request.form.get('exam_id', type=int)

    if not exam_id:
        flash('Invalid submission.', 'error')
        return redirect(url_for('dashboard'))

    # Prevent double submission
    existing = query_db(
        'SELECT id FROM results WHERE user_id=%s AND exam_id=%s',
        (user_id, exam_id), fetchone=True
    )
    if existing:
        return redirect(url_for('result', exam_id=exam_id))

    exam_data = query_db('SELECT * FROM exams WHERE id=%s', (exam_id,), fetchone=True)
    questions = query_db(
        'SELECT * FROM questions WHERE exam_id=%s ORDER BY order_num', (exam_id,)
    ) or []

    # ── Score calculation ─────────────────────────────────────
    score = 0
    total = sum(q['points'] for q in questions)
    answers_to_save = []

    for q in questions:
        key      = f'question_{q["id"]}'
        user_ans = request.form.get(key, '').strip()
        correct  = q['correct_answer'].strip()
        is_ok    = (user_ans.upper() == correct.upper()) if user_ans else False
        if is_ok:
            score += q['points']
        answers_to_save.append((q['id'], user_ans, int(is_ok)))

    percentage = round((score / total * 100), 2) if total else 0
    passed     = 1 if percentage >= exam_data['pass_score'] else 0

    # ── Save result ───────────────────────────────────────────
    result_id = query_db(
        '''INSERT INTO results (user_id, exam_id, score, total_marks, percentage, passed)
           VALUES (%s, %s, %s, %s, %s, %s)''',
        (user_id, exam_id, score, total, percentage, passed),
        commit=True
    )

    if result_id:
        # Save individual answers
        conn = get_db()
        if conn:
            try:
                cursor = conn.cursor()
                for (qid, ans, ok) in answers_to_save:
                    cursor.execute(
                        'INSERT INTO user_answers (result_id, question_id, user_answer, is_correct) VALUES (%s,%s,%s,%s)',
                        (result_id, qid, ans, ok)
                    )
                conn.commit()
            except Error as e:
                print(f"[SAVE ANSWERS ERROR] {e}")
            finally:
                cursor.close()
                conn.close()

    return redirect(url_for('result', exam_id=exam_id))


# ── RESULT ────────────────────────────────────────────────────
@app.route('/result/<int:exam_id>')
@login_required
def result(exam_id):
    user_id = session['user_id']

    result_row = query_db(
        '''SELECT r.*, e.title, e.title_ar, e.pass_score, e.duration
           FROM results r
           JOIN exams e ON r.exam_id = e.id
           WHERE r.user_id=%s AND r.exam_id=%s''',
        (user_id, exam_id), fetchone=True
    )

    if not result_row:
        flash('Result not found.', 'error')
        return redirect(url_for('dashboard'))

    # Load answers with question details
    answers = query_db(
        '''SELECT ua.*, q.question_text, q.question_text_ar,
                  q.correct_answer, q.question_type, q.points
           FROM user_answers ua
           JOIN questions q ON ua.question_id = q.id
           WHERE ua.result_id = %s
           ORDER BY q.order_num''',
        (result_row['id'],)
    ) or []

    # Attach choices for MCQ
    for a in answers:
        if a['question_type'] == 'mcq':
            choices = query_db(
                'SELECT * FROM choices WHERE question_id=%s ORDER BY choice_key',
                (a['question_id'],)
            ) or []
            a['choices_map'] = {c['choice_key']: c['choice_text'] for c in choices}
            a['choices_map_ar'] = {c['choice_key']: c.get('choice_text_ar', c['choice_text']) for c in choices}
        else:
            a['choices_map']    = {}
            a['choices_map_ar'] = {}

    return render_template('result.html', result=result_row, answers=answers)


# ── API: Language preference (AJAX) ───────────────────────────
@app.route('/set_language', methods=['POST'])
def set_language():
    lang = request.json.get('lang', 'en')
    session['lang'] = lang if lang in ('en', 'ar') else 'en'
    return jsonify({'status': 'ok', 'lang': session['lang']})


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == '__main__':
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )
