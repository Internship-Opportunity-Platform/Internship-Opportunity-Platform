-- إنشاء جدول الشركات (مهمة IOP-3 و IOP-4)
CREATE TABLE IF NOT EXISTS companies (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    phone VARCHAR(20) NULL,
    description TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- إنشاء جدول فرص التدريب (مهمة IOP-2 و IOP-5)
CREATE TABLE IF NOT EXISTS internships (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    company_id BIGINT UNSIGNED NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    requirements TEXT NOT NULL,
    location VARCHAR(255) NOT NULL,
    duration VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE
);

-- إضافة بيانات تجريبية جاهزة للعرض أمام الدكتورة
INSERT INTO companies (name, email, password, phone, description) VALUES
('TechNova Solutions', 'hr@technova.com', '$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi', '+963944000111', 'Software development and cloud solutions company.');

INSERT INTO internships (company_id, title, description, requirements, location, duration) VALUES
(1, 'Frontend Web Developer Intern', 'Build responsive user interfaces using HTML, CSS, and JS.', '3rd or 4th year IT student, knowledge of Git.', 'Damascus / Hybrid', '3 Months'),
(1, 'Backend Laravel Intern', 'Assist in developing REST APIs and MySQL databases.', 'Basic PHP and Laravel knowledge.', 'Remote', '2 Months');