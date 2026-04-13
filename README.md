# ExamPortal — Online Examination System

A full-featured online exam platform built with **Flask + SQLite**.

---

## 🗂 Project Structure

```
exam_system/
├── app.py                  # Main Flask application
├── seed_data.py            # Sample questions seeder
├── requirements.txt        # Python dependencies
├── exam_system.db          # SQLite database (auto-created on first run)
├── templates/
│   ├── base.html           # Shared layout
│   ├── index.html          # Landing page
│   ├── login.html          # User login
│   ├── register.html       # User registration
│   ├── dashboard.html      # Subject selection
│   ├── exam.html           # Exam page with timer
│   ├── result.html         # Results with review
│   ├── admin_login.html    # Admin login
│   ├── admin_dashboard.html
│   ├── add_question.html
│   ├── view_questions.html
│   ├── view_users.html
│   └── view_results.html
└── static/
    └── style.css           # Complete stylesheet
```

---

## ⚡ Quick Start

### 1. Install dependencies
```bash
pip install flask
# or
pip install -r requirements.txt
```

### 2. Run the app (this auto-creates the DB)
```bash
python app.py
```

### 3. Seed sample questions (first time only)
Open a second terminal in the same folder:
```bash
python seed_data.py
```

### 4. Open in browser
- **User interface:** http://127.0.0.1:5000
- **Admin panel:**   http://127.0.0.1:5000/admin/login

---

## 🔑 Default Credentials

| Role  | Username | Password  |
|-------|----------|-----------|
| Admin | admin    | admin123  |

Users register themselves at `/register`.

---

## 📋 Features

### Admin Module
- Secure admin login (separate from user login)
- Dashboard with live counts: users / questions / exams
- Add MCQ questions with 4 options + correct answer
- Add Writing questions with comma-separated evaluation keywords
- Filter, view and delete all questions
- View all registered users with exam count
- View all exam results with pass/fail status

### User Module
- Register + login with SHA-256 password hashing
- Subject selection dashboard (Python, Java, OS, SQL, JavaScript)
- Attempted subjects are disabled — one attempt per subject
- Session management with Flask sessions

### Exam Module
- 5 MCQ + 5 Writing questions, randomly selected
- 10-minute countdown timer (JavaScript)
- Auto-submit when time expires
- Manual submit with confirmation modal
- Browser tab-leave warning during exam

### Evaluation
- **MCQ:** 1 point for exact answer match (A/B/C/D)
- **Writing:** Partial marks — points = matched keywords ÷ total keywords
- Total: 10 points (5 MCQ × 1pt + 5 Writing × 1pt)

### Results
- Score display (e.g., 7.50 / 10)
- Percentage with grade badge
- Full answer review: correct answer shown for MCQ, matched keywords highlighted for Writing
- Results stored in database

---

## 🗄 Database Schema

```sql
users        (id, username, email, password, created_at)
admins       (id, username, password)
questions    (id, subject, question_type, question_text,
              option_a, option_b, option_c, option_d,
              correct_answer, created_at)
results      (id, user_id, subject, score, total,
              percentage, submitted_at)
```

---

## 🔧 Configuration

In `app.py`, change `app.secret_key` to a secure random string before deploying:
```python
app.secret_key = 'your-very-secret-key-here'
```

---

## 📝 Notes

- The seed script adds 6 MCQ + 6 Writing questions per subject (30 MCQ + 30 Writing total), giving randomness across attempts.
- Each exam draws 5 MCQ + 5 Writing randomly from the pool.
- Writing evaluation is keyword-based; encourage descriptive answers.
