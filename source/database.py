import os
from pathlib import Path
import psycopg2
from psycopg2.extras import RealDictCursor

ROOT = Path(__file__).resolve().parents[1]

def load_env():
    env_file = ROOT / '.env'
    if env_file.exists():
        for raw in env_file.read_text(encoding='utf-8').splitlines():
            line = raw.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue
            k, v = line.split('=', 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

load_env()
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': os.getenv('DB_PORT', '5432'),
    'dbname': os.getenv('DB_NAME', 'hospital_db'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', ''),
}

SCHEMA = r'''
CREATE TABLE IF NOT EXISTS users (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(60) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'staff',
    patient_id INTEGER NULL,
    doctor_id INTEGER NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
ALTER TABLE users ADD COLUMN IF NOT EXISTS patient_id INTEGER NULL;
ALTER TABLE users ADD COLUMN IF NOT EXISTS doctor_id INTEGER NULL;
ALTER TABLE users ADD COLUMN IF NOT EXISTS is_active BOOLEAN NOT NULL DEFAULT TRUE;
ALTER TABLE users ADD COLUMN IF NOT EXISTS created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP;

CREATE TABLE IF NOT EXISTS patients (
    patient_id SERIAL PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    age INTEGER CHECK (age >= 0),
    gender VARCHAR(20), phone VARCHAR(30), address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS doctors (
    doctor_id SERIAL PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    specialty VARCHAR(100), phone VARCHAR(30),
    consultation_fee NUMERIC(10,2) DEFAULT 0 CHECK (consultation_fee >= 0)
);
CREATE TABLE IF NOT EXISTS appointments (
    appointment_id SERIAL PRIMARY KEY,
    patient_id INTEGER NOT NULL REFERENCES patients(patient_id) ON DELETE CASCADE,
    doctor_id INTEGER NOT NULL REFERENCES doctors(doctor_id) ON DELETE RESTRICT,
    appointment_date DATE NOT NULL, appointment_time TIME NOT NULL,
    status VARCHAR(30) DEFAULT 'Scheduled'
);
CREATE TABLE IF NOT EXISTS bills (
    bill_id SERIAL PRIMARY KEY,
    patient_id INTEGER NOT NULL REFERENCES patients(patient_id) ON DELETE CASCADE,
    description VARCHAR(200) NOT NULL,
    amount NUMERIC(10,2) NOT NULL CHECK (amount >= 0),
    bill_date DATE DEFAULT CURRENT_DATE,
    payment_status VARCHAR(30) DEFAULT 'Unpaid'
);
CREATE TABLE IF NOT EXISTS medicines (
    medicine_id SERIAL PRIMARY KEY,
    medicine_name VARCHAR(120) NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 0 CHECK (quantity >= 0),
    unit_price NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (unit_price >= 0),
    expiry_date DATE
);
CREATE TABLE IF NOT EXISTS lab_tests (
    test_id SERIAL PRIMARY KEY,
    patient_id INTEGER REFERENCES patients(patient_id) ON DELETE SET NULL,
    test_name VARCHAR(120) NOT NULL,
    test_cost NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (test_cost >= 0),
    result TEXT,
    test_date DATE DEFAULT CURRENT_DATE
);
CREATE TABLE IF NOT EXISTS audit_logs (
    log_id BIGSERIAL PRIMARY KEY,
    username VARCHAR(60) NOT NULL,
    action VARCHAR(160) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_appointments_date ON appointments(appointment_date);
CREATE INDEX IF NOT EXISTS idx_bills_patient ON bills(patient_id);
'''

class Database:
    def __init__(self):
        self.conn = psycopg2.connect(**DB_CONFIG, connect_timeout=5)
        self.conn.autocommit = True
        with self.conn.cursor() as cur:
            cur.execute(SCHEMA)

    def query(self, sql, params=(), fetch=True):
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params or ())
            return cur.fetchall() if fetch and cur.description else None

    def one(self, sql, params=()):
        rows = self.query(sql, params)
        return rows[0] if rows else None

    def log(self, username, action):
        self.query('INSERT INTO audit_logs(username, action) VALUES (%s,%s)', (username, action), False)

    def close(self):
        if self.conn and not self.conn.closed:
            self.conn.close()
