-- ============================================================
-- Online Examination System - Complete Database Schema
-- ============================================================

CREATE DATABASE IF NOT EXISTS online_exam_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE online_exam_db;

-- ============================================================
-- TABLE: users
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    full_name   VARCHAR(100) NOT NULL,
    email       VARCHAR(150) NOT NULL UNIQUE,
    password    VARCHAR(255) NOT NULL,
    student_id  VARCHAR(50),
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- TABLE: exams
-- ============================================================
CREATE TABLE IF NOT EXISTS exams (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    title        VARCHAR(200) NOT NULL,
    title_ar     VARCHAR(200),
    description  TEXT,
    description_ar TEXT,
    duration     INT DEFAULT 30,  -- minutes
    pass_score   INT DEFAULT 60,  -- percentage
    is_active    TINYINT(1) DEFAULT 1,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- TABLE: questions
-- ============================================================
CREATE TABLE IF NOT EXISTS questions (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    exam_id      INT NOT NULL,
    question_text    TEXT NOT NULL,
    question_text_ar TEXT,
    question_type    ENUM('mcq', 'true_false') DEFAULT 'mcq',
    correct_answer   VARCHAR(255) NOT NULL,
    points           INT DEFAULT 1,
    order_num        INT DEFAULT 0,
    FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- TABLE: choices (for MCQ questions)
-- ============================================================
CREATE TABLE IF NOT EXISTS choices (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    question_id  INT NOT NULL,
    choice_key   CHAR(1) NOT NULL,  -- A, B, C, D
    choice_text  VARCHAR(500) NOT NULL,
    choice_text_ar VARCHAR(500),
    FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- TABLE: results
-- ============================================================
CREATE TABLE IF NOT EXISTS results (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    user_id      INT NOT NULL,
    exam_id      INT NOT NULL,
    score        INT DEFAULT 0,
    total_marks  INT DEFAULT 0,
    percentage   DECIMAL(5,2) DEFAULT 0.00,
    passed       TINYINT(1) DEFAULT 0,
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE,
    UNIQUE KEY unique_attempt (user_id, exam_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- TABLE: user_answers
-- ============================================================
CREATE TABLE IF NOT EXISTS user_answers (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    result_id    INT NOT NULL,
    question_id  INT NOT NULL,
    user_answer  VARCHAR(255),
    is_correct   TINYINT(1) DEFAULT 0,
    FOREIGN KEY (result_id) REFERENCES results(id) ON DELETE CASCADE,
    FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- SAMPLE DATA: Exam
-- ============================================================
INSERT INTO exams (title, title_ar, description, description_ar, duration, pass_score, is_active)
VALUES (
    'Computer Science Fundamentals',
    'أساسيات علوم الحاسوب',
    'A comprehensive exam covering core concepts in computer science, networking, and programming.',
    'اختبار شامل يغطي المفاهيم الأساسية في علوم الحاسوب والشبكات والبرمجة.',
    45,
    60,
    1
);

-- ============================================================
-- SAMPLE DATA: Questions (MCQ)
-- ============================================================
INSERT INTO questions (exam_id, question_text, question_text_ar, question_type, correct_answer, points, order_num)
VALUES
(1, 'What does CPU stand for?', 'ماذا تعني اختصار CPU؟', 'mcq', 'B', 1, 1),
(1, 'Which data structure uses LIFO (Last In, First Out) principle?', 'أي هيكل بيانات يستخدم مبدأ LIFO؟', 'mcq', 'A', 1, 2),
(1, 'What is the time complexity of binary search?', 'ما هو تعقيد الوقت لخوارزمية البحث الثنائي؟', 'mcq', 'C', 1, 3),
(1, 'Which protocol is used for secure web communication?', 'أي بروتوكول يُستخدم للتواصل الآمن على الويب؟', 'mcq', 'B', 1, 4),
(1, 'What does HTML stand for?', 'ماذا يرمز اختصار HTML؟', 'mcq', 'A', 1, 5),
(1, 'Which of the following is NOT a programming language?', 'أي مما يلي ليس لغة برمجة؟', 'mcq', 'D', 1, 6),
(1, 'What is the primary function of an operating system?', 'ما هي الوظيفة الأساسية لنظام التشغيل؟', 'mcq', 'B', 1, 7),
(1, 'In SQL, which command is used to retrieve data from a database?', 'في SQL، أي أمر يُستخدم لاسترجاع البيانات من قاعدة البيانات؟', 'mcq', 'C', 1, 8),
(1, 'What does RAM stand for?', 'ماذا يرمز اختصار RAM؟', 'mcq', 'A', 1, 9),
(1, 'Which layer of the OSI model is responsible for routing?', 'أي طبقة في نموذج OSI مسؤولة عن التوجيه؟', 'mcq', 'C', 1, 10),
-- True/False questions
(1, 'Python is a compiled programming language.', 'بايثون لغة برمجة مُترجمة (compiled).', 'true_false', 'False', 1, 11),
(1, 'The Internet and the World Wide Web are the same thing.', 'الإنترنت والويب (World Wide Web) هما نفس الشيء.', 'true_false', 'False', 1, 12),
(1, 'A byte consists of 8 bits.', 'البايت يتكون من 8 بتات.', 'true_false', 'True', 1, 13),
(1, 'JavaScript is primarily a server-side programming language.', 'جافاسكريبت هي بالأساس لغة برمجة من جانب الخادم.', 'true_false', 'False', 1, 14),
(1, 'SQL stands for Structured Query Language.', 'SQL اختصار لـ Structured Query Language.', 'true_false', 'True', 1, 15);

-- ============================================================
-- SAMPLE DATA: Choices for MCQ questions
-- ============================================================
-- Q1: What does CPU stand for?
INSERT INTO choices (question_id, choice_key, choice_text, choice_text_ar) VALUES
(1,'A','Central Process Unit','وحدة المعالجة المركزية'),
(1,'B','Central Processing Unit','وحدة المعالجة المركزية'),
(1,'C','Computer Personal Unit','وحدة الكمبيوتر الشخصي'),
(1,'D','Core Processing Utility','أداة المعالجة الأساسية');

-- Q2: LIFO data structure
INSERT INTO choices (question_id, choice_key, choice_text, choice_text_ar) VALUES
(2,'A','Stack','المكدس'),
(2,'B','Queue','الطابور'),
(2,'C','Linked List','القائمة المرتبطة'),
(2,'D','Tree','الشجرة');

-- Q3: Binary search complexity
INSERT INTO choices (question_id, choice_key, choice_text, choice_text_ar) VALUES
(3,'A','O(n)','O(n)'),
(3,'B','O(n²)','O(n²)'),
(3,'C','O(log n)','O(log n)'),
(3,'D','O(1)','O(1)');

-- Q4: Secure web protocol
INSERT INTO choices (question_id, choice_key, choice_text, choice_text_ar) VALUES
(4,'A','HTTP','HTTP'),
(4,'B','HTTPS','HTTPS'),
(4,'C','FTP','FTP'),
(4,'D','SMTP','SMTP');

-- Q5: HTML stands for
INSERT INTO choices (question_id, choice_key, choice_text, choice_text_ar) VALUES
(5,'A','HyperText Markup Language','لغة ترميز النص التشعبي'),
(5,'B','High Transfer Markup Language','لغة ترميز النقل العالي'),
(5,'C','HyperText Management Language','لغة إدارة النص التشعبي'),
(5,'D','Home Tool Markup Language','لغة ترميز أداة المنزل');

-- Q6: Not a programming language
INSERT INTO choices (question_id, choice_key, choice_text, choice_text_ar) VALUES
(6,'A','Python','بايثون'),
(6,'B','Java','جافا'),
(6,'C','Ruby','روبي'),
(6,'D','HTML','HTML');

-- Q7: OS primary function
INSERT INTO choices (question_id, choice_key, choice_text, choice_text_ar) VALUES
(7,'A','Manage hardware resources','إدارة موارد الأجهزة'),
(7,'B','Manage hardware and software resources','إدارة موارد الأجهزة والبرامج'),
(7,'C','Run web browsers','تشغيل متصفحات الويب'),
(7,'D','Provide internet access','توفير الوصول للإنترنت');

-- Q8: SQL retrieve data
INSERT INTO choices (question_id, choice_key, choice_text, choice_text_ar) VALUES
(8,'A','INSERT','INSERT'),
(8,'B','UPDATE','UPDATE'),
(8,'C','SELECT','SELECT'),
(8,'D','DELETE','DELETE');

-- Q9: RAM stands for
INSERT INTO choices (question_id, choice_key, choice_text, choice_text_ar) VALUES
(9,'A','Random Access Memory','ذاكرة الوصول العشوائي'),
(9,'B','Read Access Memory','ذاكرة الوصول القرائي'),
(9,'C','Rapid Access Memory','ذاكرة الوصول السريع'),
(9,'D','Read And Modify','اقرأ وعدّل');

-- Q10: OSI routing layer
INSERT INTO choices (question_id, choice_key, choice_text, choice_text_ar) VALUES
(10,'A','Data Link Layer','طبقة رابط البيانات'),
(10,'B','Transport Layer','طبقة النقل'),
(10,'C','Network Layer','طبقة الشبكة'),
(10,'D','Session Layer','طبقة الجلسة');

-- ============================================================
-- SAMPLE USERS (passwords are bcrypt hashed for "Password123")
-- Admin/Demo accounts for testing
-- ============================================================
INSERT INTO users (full_name, email, password, student_id) VALUES
('Ahmed Mohamed', 'ahmed@demo.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMeJf85znAAc3hNRZPclziT7Gy', 'STU-2024-001'),
('Sara Ali', 'sara@demo.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMeJf85znAAc3hNRZPclziT7Gy', 'STU-2024-002');
