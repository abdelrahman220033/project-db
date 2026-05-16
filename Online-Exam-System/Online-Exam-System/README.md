# 🎓 ExamPro — Online Examination System

A **professional, production-ready** online examination platform built with Python Flask, MySQL, and a stunning dark futuristic UI.

---

## ✨ Features

| Feature | Details |
|---------|---------|
| **Authentication** | Register, Login, Logout with bcrypt password hashing |
| **Dashboard** | Animated stats, exam listing, result history |
| **Exam Engine** | MCQ + True/False, countdown timer, question navigator |
| **Results** | Instant score, pass/fail, full answer review |
| **Bilingual** | English ↔ Arabic with RTL layout support |
| **Security** | Parameterised queries, session auth, one-attempt-only |
| **Networking** | Runs on `0.0.0.0:5000` — accessible from any device on LAN |

---

## 📁 Project Structure

```
Online-Exam-System/
├── app.py              ← Flask application (routes, logic)
├── config.py           ← Configuration (DB, secret key, host)
├── requirements.txt    ← Python dependencies
├── database.sql        ← Complete MySQL schema + sample data
├── README.md           ← This file
│
├── static/
│   ├── css/
│   │   └── style.css   ← Dark futuristic theme + animations
│   ├── js/
│   │   ├── script.js   ← Core JS (particles, lang, navbar)
│   │   └── exam.js     ← Exam engine (timer, nav, submit)
│   └── images/         ← Place any images here
│
└── templates/
    ├── layout.html     ← Base layout (navbar, flash, particles)
    ├── login.html      ← Login page
    ├── register.html   ← Registration + password strength
    ├── dashboard.html  ← Student dashboard
    ├── exam.html       ← Exam interface
    ├── result.html     ← Results & answer review
    └── index.html      ← Redirect entry point
```

---

## ⚙️ Setup Guide

### Prerequisites

- Python 3.10+
- MySQL 8.0+ (or MariaDB 10.6+)
- VS Code (recommended)
- pip

---

### Step 1 — Clone / Open in VS Code

```bash
# If using git
git clone <your-repo-url>
cd Online-Exam-System

# Or just open the folder in VS Code
code .
```

---

### Step 2 — Create Python Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

---

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

---

### Step 4 — Set Up MySQL Database

Open your MySQL client (MySQL Workbench, DBeaver, or terminal):

```bash
mysql -u root -p
```

Then run:

```sql
SOURCE /path/to/Online-Exam-System/database.sql;
```

Or in MySQL Workbench: **File → Run SQL Script → select `database.sql`**

---

### Step 5 — Configure Database Credentials

Edit `config.py`:

```python
MYSQL_HOST     = 'localhost'
MYSQL_USER     = 'root'          # your MySQL username
MYSQL_PASSWORD = 'your_password' # your MySQL password
MYSQL_DB       = 'online_exam_db'
MYSQL_PORT     = 3306
```

**Using environment variables (recommended for production):**

```bash
export MYSQL_USER=root
export MYSQL_PASSWORD=your_password
export SECRET_KEY=your_very_long_secret_key_here
```

---

### Step 6 — Run the Application

```bash
python app.py
```

You should see:

```
 * Running on http://0.0.0.0:5000
 * Running on http://192.168.x.x:5000   ← your LAN IP
```

Open your browser at: **http://localhost:5000**

---

### Step 7 — Demo Login

| Field | Value |
|-------|-------|
| Email | `ahmed@demo.com` |
| Password | `Password123` |

---

## 🌐 Network Access (LAN / Server IP)

The app is configured to run on `host='0.0.0.0'` which means:

```
http://YOUR_SERVER_IP:5000
```

**How to find your server IP:**

```bash
# Windows
ipconfig

# macOS / Linux
ifconfig   # or: ip addr show
```

Example: If your IP is `192.168.1.10`, any device on the same network can visit:
```
http://192.168.1.10:5000
```

**Make sure your firewall allows port 5000:**

```bash
# Ubuntu / Debian
sudo ufw allow 5000

# CentOS / RHEL
sudo firewall-cmd --add-port=5000/tcp --permanent && sudo firewall-cmd --reload
```

---

## 🗄️ Database Schema

```
users        → id, full_name, email, password (bcrypt), student_id
exams        → id, title, title_ar, description, duration, pass_score
questions    → id, exam_id, question_text, question_text_ar, type, correct_answer, points
choices      → id, question_id, choice_key (A/B/C/D), choice_text, choice_text_ar
results      → id, user_id, exam_id, score, total_marks, percentage, passed
user_answers → id, result_id, question_id, user_answer, is_correct
```

---

## 🔒 Security Features

- **bcrypt** password hashing (salt factor 12)
- **Parameterised SQL queries** — no injection possible
- **Flask sessions** — server-side, signed cookies
- **Login required** decorator on all exam/result routes
- **One attempt only** — enforced at DB level (UNIQUE constraint) and route level
- **Form validation** — both client-side and server-side
- **CSRF protection** via Flask sessions (same-site cookie)

---

## 🛠️ VS Code Extensions (Recommended)

- Python (Microsoft)
- Pylance
- MySQL (formulahendry)
- Better Jinja (samuelcolvin)
- Auto Rename Tag
- Prettier

---

## 🚀 Production Deployment Tips

1. Set `DEBUG = False` in `config.py`
2. Use a strong random `SECRET_KEY`
3. Use **Gunicorn** + **Nginx** in production:
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```
4. Use environment variables for all secrets
5. Enable HTTPS with Let's Encrypt (Certbot)
6. Restrict MySQL user to only necessary privileges

---

## 📄 License

MIT — Free for educational and commercial use.

---

*Built with ❤️ — ExamPro Online Examination System*
