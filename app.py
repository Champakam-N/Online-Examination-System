"""
Online Examination System - Flask Backend
=========================================
A complete exam management system with Admin and User modules.
"""

from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3
import hashlib
import random
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'exam_system_secret_key_2024'

DB_PATH = 'exam_system.db'

SUBJECTS = ['Python', 'Java', 'OS', 'SQL', 'JavaScript']

# ─────────────────────────────────────────────
# DATABASE SETUP
# ─────────────────────────────────────────────

def get_db():
    """Get a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database schema."""
    conn = get_db()
    c = conn.cursor()

    # Users table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Questions table
    c.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            question_type TEXT NOT NULL,   -- 'MCQ' or 'Writing'
            question_text TEXT NOT NULL,
            option_a TEXT,
            option_b TEXT,
            option_c TEXT,
            option_d TEXT,
            correct_answer TEXT,           -- For MCQ: 'A','B','C','D'; For Writing: keywords
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Results table
    c.execute('''
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            score REAL NOT NULL,
            total REAL NOT NULL,
            percentage REAL NOT NULL,
            submitted_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')

    # Admin table
    c.execute('''
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')

    # Seed default admin if not exists
    admin_password = hash_password('admin123')
    c.execute('INSERT OR IGNORE INTO admins (username, password) VALUES (?, ?)',
              ('admin', admin_password))

    conn.commit()
    conn.close()

def hash_password(password):
    """Hash a password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()

# ─────────────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────────────

def is_user_logged_in():
    return 'user_id' in session

def is_admin_logged_in():
    return 'admin_id' in session

def get_attempted_subjects(user_id):
    """Return list of subjects already attempted by user."""
    conn = get_db()
    rows = conn.execute('SELECT subject FROM results WHERE user_id = ?', (user_id,)).fetchall()
    conn.close()
    return [r['subject'] for r in rows]

# ─────────────────────────────────────────────
# GENERAL ROUTES
# ─────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')

# ─────────────────────────────────────────────
# USER AUTH ROUTES
# ─────────────────────────────────────────────

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        email = request.form['email'].strip()
        password = request.form['password']

        if not username or not email or not password:
            return render_template('register.html', error='All fields are required.')

        conn = get_db()
        try:
            conn.execute(
                'INSERT INTO users (username, email, password) VALUES (?, ?, ?)',
                (username, email, hash_password(password))
            )
            conn.commit()
            conn.close()
            return redirect(url_for('login', success='Account created! Please log in.'))
        except sqlite3.IntegrityError:
            conn.close()
            return render_template('register.html', error='Username or email already exists.')

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    session.pop('admin_id', None)
    session.pop('admin_username', None)
    success = request.args.get('success', '')
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']

        conn = get_db()
        user = conn.execute(
            'SELECT * FROM users WHERE username = ? AND password = ?',
            (username, hash_password(password))
        ).fetchone()
        conn.close()

        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Invalid username or password.')

    return render_template('login.html', success=success)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# ─────────────────────────────────────────────
# USER DASHBOARD & EXAM ROUTES
# ─────────────────────────────────────────────
@app.route('/dashboard')
def dashboard():
    if not is_user_logged_in():
        return redirect(url_for('login'))

    conn = get_db()
    subjects_status = []

    for s in SUBJECTS:
        attempts = conn.execute(
            'SELECT * FROM results WHERE user_id = ? AND subject = ?',
            (session['user_id'], s)
        ).fetchall()

        attempt_count = len(attempts)
        attempts_left = 3 - attempt_count

        locked = False

        # Lock if 100% scored
        for a in attempts:
            if a['percentage'] == 100:
                locked = True
                attempts_left = 0

        # Lock if 3 attempts done
        if attempt_count >= 3:
            locked = True
            attempts_left = 0

        subjects_status.append({
            'name': s,
            'attempted': locked,
            'attempts_left': attempts_left,
            'attempt_count': attempt_count
        })

    conn.close()

    return render_template('dashboard.html',
                           username=session['username'],
                           subjects=subjects_status)

@app.route('/exam/<subject>')
def start_exam(subject):
    if not is_user_logged_in():
        return redirect(url_for('login'))

    if subject not in SUBJECTS:
        return redirect(url_for('dashboard'))

    conn = get_db()

    attempts = conn.execute(
        '''SELECT * FROM results 
        WHERE user_id = ? AND subject = ?''',
        (session['user_id'], subject)
    ).fetchall()

    # ❌ Block if already got 100%
    for a in attempts:
        if a['percentage'] == 100:
            conn.close()
            return redirect(url_for('dashboard'))

    # ❌ Block if already 3 attempts
    if len(attempts) >= 3:
        conn.close()
        return redirect(url_for('dashboard'))

    conn = get_db()

        # Fetch ALL MCQ questions
    mcq_qs = conn.execute(
        'SELECT * FROM questions WHERE subject = ? AND question_type = ? ORDER BY RANDOM()',
        (subject, 'MCQ')
    ).fetchall()

    # Fetch ALL Writing questions
    writing_qs = conn.execute(
        'SELECT * FROM questions WHERE subject = ? AND question_type = ? ORDER BY RANDOM()',
        (subject, 'Writing')
    ).fetchall()

    conn.close()

    # Check if enough questions exist
    if len(mcq_qs) < 5 or len(writing_qs) < 5:
        return render_template('dashboard.html',
                               username=session['username'],
                               subjects=[{'name': s, 'attempted': s in attempted} for s in SUBJECTS],
                               error=f'Not enough questions for {subject}. Admin must add more.')

    # Store question IDs in session
    session['exam_subject'] = subject
    session['exam_mcq_ids'] = [q['id'] for q in mcq_qs]
    session['exam_writing_ids'] = [q['id'] for q in writing_qs]

    questions = [dict(q) for q in mcq_qs] + [dict(q) for q in writing_qs]

    total_questions = len(mcq_qs) + len(writing_qs)

    return render_template('exam.html',
                        subject=subject,
                        questions=questions,
                        mcq_count=len(mcq_qs),
                        writing_count=len(writing_qs),
                        total_questions=total_questions)

@app.route('/submit_exam', methods=['POST'])
def submit_exam():
    if not is_user_logged_in():
        return redirect(url_for('login'))

    subject = session.get('exam_subject')
    mcq_ids = session.get('exam_mcq_ids', [])
    writing_ids = session.get('exam_writing_ids', [])

    if not subject:
        return redirect(url_for('dashboard'))

    conn = get_db()
    score = 0.0
    total = len(mcq_ids) + len(writing_ids)
    results_detail = []

    # ── Evaluate MCQ (1 point each) ──
    for qid in mcq_ids:
        q = conn.execute('SELECT * FROM questions WHERE id = ?', (qid,)).fetchone()
        user_answer = request.form.get(f'q_{qid}', '').strip().upper()
        correct = q['correct_answer'].strip().upper()
        is_correct = (user_answer == correct)
        if is_correct:
            score += 1.0
        results_detail.append({
            'id': qid,
            'type': 'MCQ',
            'text': q['question_text'],
            'option_a': q['option_a'],
            'option_b': q['option_b'],
            'option_c': q['option_c'],
            'option_d': q['option_d'],
            'user_answer': user_answer,
            'correct_answer': correct,
            'is_correct': is_correct,
            'points_earned': 1.0 if is_correct else 0.0
        })

    # ── Evaluate Writing (1 point per question, partial by keyword match) ──
    for qid in writing_ids:
        q = conn.execute('SELECT * FROM questions WHERE id = ?', (qid,)).fetchone()
        user_answer = request.form.get(f'q_{qid}', '').strip().lower()
        keywords_raw = q['correct_answer'] or ''
        keywords = [k.strip().lower() for k in keywords_raw.split(',') if k.strip()]
        matched = [k for k in keywords if k in user_answer]
        partial = (len(matched) / len(keywords)) if keywords else 0.0
        earned = round(partial, 2)
        score += earned
        results_detail.append({
            'id': qid,
            'type': 'Writing',
            'text': q['question_text'],
            'user_answer': request.form.get(f'q_{qid}', '').strip(),
            'keywords': keywords,
            'matched_keywords': matched,
            'points_earned': earned
        })

    score = round(score, 2)
    percentage = round((score / total) * 100, 2)

    # Save result to DB
    conn.execute(
        'INSERT INTO results (user_id, subject, score, total, percentage) VALUES (?, ?, ?, ?, ?)',
        (session['user_id'], subject, score, total, percentage)
    )
    conn.commit()
    conn.close()

    # Clear exam session
    session.pop('exam_subject', None)
    session.pop('exam_mcq_ids', None)
    session.pop('exam_writing_ids', None)

    return render_template('result.html',
                           subject=subject,
                           score=score,
                           total=total,
                           percentage=percentage,
                           details=results_detail)

# ─────────────────────────────────────────────
# ADMIN AUTH ROUTES
# ─────────────────────────────────────────────

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    session.pop('user_id', None)
    session.pop('username', None)
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']

        conn = get_db()
        admin = conn.execute(
            'SELECT * FROM admins WHERE username = ? AND password = ?',
            (username, hash_password(password))
        ).fetchone()
        conn.close()

        if admin:
            session['admin_id'] = admin['id']
            session['admin_username'] = admin['username']
            return redirect(url_for('admin_dashboard'))
        else:
            return render_template('admin_login.html', error='Invalid credentials.')

    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_id', None)
    session.pop('admin_username', None)
    return redirect(url_for('admin_login'))

# ─────────────────────────────────────────────
# ADMIN DASHBOARD & MANAGEMENT ROUTES
# ─────────────────────────────────────────────

@app.route('/admin/dashboard')
def admin_dashboard():
    if not is_admin_logged_in():
        return redirect(url_for('admin_login'))

    conn = get_db()
    total_users = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    total_questions = conn.execute('SELECT COUNT(*) FROM questions').fetchone()[0]
    total_exams = conn.execute('SELECT COUNT(*) FROM results').fetchone()[0]
    conn.close()

    return render_template('admin_dashboard.html',
                           admin=session['admin_username'],
                           total_users=total_users,
                           total_questions=total_questions,
                           total_exams=total_exams)

@app.route('/admin/add_question', methods=['GET', 'POST'])
def add_question():
    if not is_admin_logged_in():
        return redirect(url_for('admin_login'))

    if request.method == 'POST':
        subject = request.form['subject']
        q_type = request.form['question_type']
        q_text = request.form['question_text'].strip()

        if q_type == 'MCQ':
            option_a = request.form.get('option_a', '').strip()
            option_b = request.form.get('option_b', '').strip()
            option_c = request.form.get('option_c', '').strip()
            option_d = request.form.get('option_d', '').strip()
            correct = request.form.get('correct_answer', '').strip().upper()

            conn = get_db()
            conn.execute(
                '''INSERT INTO questions
                   (subject, question_type, question_text, option_a, option_b, option_c, option_d, correct_answer)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                (subject, q_type, q_text, option_a, option_b, option_c, option_d, correct)
            )
            conn.commit()
            conn.close()

        elif q_type == 'Writing':
            keywords = request.form.get('keywords', '').strip()

            conn = get_db()
            conn.execute(
                '''INSERT INTO questions
                   (subject, question_type, question_text, correct_answer)
                   VALUES (?, ?, ?, ?)''',
                (subject, q_type, q_text, keywords)
            )
            conn.commit()
            conn.close()

        return redirect(url_for('add_question', success=1))

    success = request.args.get('success', 0)
    return render_template('add_question.html', subjects=SUBJECTS, success=success)

@app.route('/admin/questions')
def view_questions():
    if not is_admin_logged_in():
        return redirect(url_for('admin_login'))

    subject_filter = request.args.get('subject', 'All')
    conn = get_db()
    if subject_filter == 'All':
        questions = conn.execute('SELECT * FROM questions ORDER BY subject, question_type').fetchall()
    else:
        questions = conn.execute(
            'SELECT * FROM questions WHERE subject = ? ORDER BY question_type',
            (subject_filter,)
        ).fetchall()
    conn.close()

    return render_template('view_questions.html',
                           questions=questions,
                           subjects=['All'] + SUBJECTS,
                           selected=subject_filter)

@app.route('/admin/delete_question/<int:qid>', methods=['POST'])
def delete_question(qid):
    if not is_admin_logged_in():
        return redirect(url_for('admin_login'))
    conn = get_db()
    conn.execute('DELETE FROM questions WHERE id = ?', (qid,))
    conn.commit()
    conn.close()
    return redirect(url_for('view_questions'))

@app.route('/admin/users')
def view_users():
    if not is_admin_logged_in():
        return redirect(url_for('admin_login'))

    conn = get_db()
    users = conn.execute(
        '''SELECT u.*, COUNT(r.id) as exam_count
           FROM users u LEFT JOIN results r ON u.id = r.user_id
           GROUP BY u.id ORDER BY u.created_at DESC'''
    ).fetchall()
    conn.close()

    return render_template('view_users.html', users=users)
@app.route('/admin/results')
def view_results():
    if not is_admin_logged_in():
        return redirect(url_for('admin_login'))

    from collections import defaultdict

    conn = get_db()
    rows = conn.execute(
        '''SELECT r.*, u.username
           FROM results r
           JOIN users u ON r.user_id = u.id
           WHERE r.percentage = (
               SELECT MAX(r2.percentage)
               FROM results r2
               WHERE r2.user_id = r.user_id 
               AND r2.subject = r.subject
           )
           ORDER BY u.username'''
    ).fetchall()
    conn.close()

    grouped_results = defaultdict(list)

    for r in rows:
        grouped_results[r['username']].append(r)

    return render_template('view_results.html', results=grouped_results)

@app.route('/admin/delete_user/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    if not is_admin_logged_in():
        return redirect(url_for('admin_login'))

    conn = get_db()

    conn.execute('DELETE FROM results WHERE user_id = ?', (user_id,))
    conn.execute('DELETE FROM users WHERE id = ?', (user_id,))

    conn.commit()
    conn.close()

    return redirect(url_for('view_users'))

@app.route('/admin/user/<int:user_id>')
def user_details(user_id):
    if not is_admin_logged_in():
        return redirect(url_for('admin_login'))

    from collections import defaultdict

    conn = get_db()

    # USER INFO
    user = conn.execute(
        'SELECT * FROM users WHERE id = ?', (user_id,)
    ).fetchone()

    # ALL RESULTS
    rows = conn.execute(
        'SELECT * FROM results WHERE user_id = ? ORDER BY subject, submitted_at DESC',
        (user_id,)
    ).fetchall()

    conn.close()

    # GROUP BY SUBJECT
    subject_data = defaultdict(list)

    for r in rows:
        subject_data[r['subject']].append(r)

    # BUILD FINAL DATA
    final_data = []

    for subject, attempts in subject_data.items():
        best = max(attempts, key=lambda x: x['percentage'])

        final_data.append({
            'subject': subject,
            'attempts': attempts,
            'attempt_count': len(attempts),
            'best_score': best['percentage'],
            'best_attempt': best
        })

    total_attempts = len(rows)
    best_score = max([r['percentage'] for r in rows], default=0)
    subjects = list(subject_data.keys())

    return render_template(
        'user_details.html',
        user=user,
        data=final_data,
        total_attempts=total_attempts,
        best_score=best_score,
        subjects=subjects
    )
# ─────────────────────────────────────────────
# RUN
# ─────────────────────────────────────────────

if __name__ == '__main__':
    init_db()
    print(" Database initialized.")
    print(" Starting Online Examination System...")
    print("   Admin login: http://127.0.0.1:5000/admin/login")
    print("   User login:  http://127.0.0.1:5000/login")
    print("   Default admin — username: admin | password: admin123")
    app.run(debug=True)
