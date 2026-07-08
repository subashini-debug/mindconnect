-- =============================================================================
-- MindConnect Database Schema
-- Compatible with SQLite and PostgreSQL (minor type tweaks noted inline)
-- =============================================================================

CREATE TABLE IF NOT EXISTS users (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,      -- PostgreSQL: SERIAL PRIMARY KEY
    full_name       VARCHAR(120) NOT NULL,
    email           VARCHAR(150) NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    role            VARCHAR(20) NOT NULL DEFAULT 'patient' CHECK (role IN ('patient','psychologist','admin')),
    phone           VARCHAR(30),
    gender          VARCHAR(20),
    date_of_birth   VARCHAR(10),
    profile_photo   VARCHAR(255),
    is_active       BOOLEAN DEFAULT 1,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS psychologists (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id             INTEGER NOT NULL UNIQUE REFERENCES users(id),
    specialty           VARCHAR(150) NOT NULL DEFAULT 'General Counseling',
    qualifications      VARCHAR(255),
    languages           VARCHAR(255),
    years_experience    INTEGER DEFAULT 0,
    consultation_fee    REAL DEFAULT 0.0,
    bio                 TEXT,
    availability_json   TEXT,
    is_approved         BOOLEAN DEFAULT 0,
    average_rating      REAL DEFAULT 0.0,
    total_reviews       INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS admins (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL UNIQUE REFERENCES users(id),
    access_level    VARCHAR(50) DEFAULT 'standard'
);

CREATE TABLE IF NOT EXISTS appointments (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id          INTEGER NOT NULL REFERENCES users(id),
    psychologist_id     INTEGER NOT NULL REFERENCES psychologists(id),
    appointment_date    VARCHAR(10) NOT NULL,
    appointment_time    VARCHAR(5) NOT NULL,
    duration_minutes    INTEGER DEFAULT 45,
    status              VARCHAR(20) DEFAULT 'pending'
                        CHECK (status IN ('pending','confirmed','completed','cancelled','rescheduled')),
    session_type        VARCHAR(20) DEFAULT 'video',
    notes               TEXT,
    reason_for_visit    TEXT,
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS payments (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    appointment_id      INTEGER NOT NULL UNIQUE REFERENCES appointments(id),
    amount              REAL NOT NULL,
    currency            VARCHAR(10) DEFAULT 'USD',
    payment_method      VARCHAR(30) DEFAULT 'card',
    status              VARCHAR(20) DEFAULT 'pending'
                        CHECK (status IN ('pending','paid','failed','refunded')),
    transaction_ref     VARCHAR(100),
    invoice_number      VARCHAR(50) UNIQUE,
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS reviews (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    appointment_id      INTEGER NOT NULL UNIQUE REFERENCES appointments(id),
    patient_id          INTEGER NOT NULL REFERENCES users(id),
    psychologist_id     INTEGER NOT NULL REFERENCES psychologists(id),
    rating              INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment             TEXT,
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS messages (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    sender_id       INTEGER NOT NULL REFERENCES users(id),
    receiver_id     INTEGER NOT NULL REFERENCES users(id),
    content         TEXT NOT NULL,
    is_read         BOOLEAN DEFAULT 0,
    timestamp       DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS notifications (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL REFERENCES users(id),
    title           VARCHAR(150) NOT NULL,
    message         TEXT NOT NULL,
    is_read         BOOLEAN DEFAULT 0,
    category        VARCHAR(30) DEFAULT 'general',
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Helpful indexes
CREATE INDEX IF NOT EXISTS idx_appointments_patient ON appointments(patient_id);
CREATE INDEX IF NOT EXISTS idx_appointments_psych ON appointments(psychologist_id);
CREATE INDEX IF NOT EXISTS idx_messages_sender ON messages(sender_id);
CREATE INDEX IF NOT EXISTS idx_messages_receiver ON messages(receiver_id);
CREATE INDEX IF NOT EXISTS idx_notifications_user ON notifications(user_id);
