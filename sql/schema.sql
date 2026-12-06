-- HMS FUTURE 3000 V3 schema. Safe additive setup: does not drop existing tables/data.
-- Connect to hospital_db before running this file. The application also runs this schema automatically.
CREATE TABLE IF NOT EXISTS users (
  user_id SERIAL PRIMARY KEY, username VARCHAR(60) UNIQUE NOT NULL,
  password_hash TEXT NOT NULL, role VARCHAR(20) NOT NULL DEFAULT 'staff',
  patient_id INTEGER NULL, doctor_id INTEGER NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
ALTER TABLE users ADD COLUMN IF NOT EXISTS patient_id INTEGER NULL;
ALTER TABLE users ADD COLUMN IF NOT EXISTS doctor_id INTEGER NULL;
ALTER TABLE users ADD COLUMN IF NOT EXISTS is_active BOOLEAN NOT NULL DEFAULT TRUE;
ALTER TABLE users ADD COLUMN IF NOT EXISTS created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP;
CREATE TABLE IF NOT EXISTS patients (
 patient_id SERIAL PRIMARY KEY, full_name VARCHAR(120) NOT NULL, age INTEGER CHECK(age>=0),
 gender VARCHAR(20), phone VARCHAR(30), address TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS doctors (
 doctor_id SERIAL PRIMARY KEY, full_name VARCHAR(120) NOT NULL, specialty VARCHAR(100), phone VARCHAR(30),
 consultation_fee NUMERIC(10,2) DEFAULT 0 CHECK(consultation_fee>=0)
);
CREATE TABLE IF NOT EXISTS appointments (
 appointment_id SERIAL PRIMARY KEY, patient_id INTEGER NOT NULL REFERENCES patients(patient_id) ON DELETE CASCADE,
 doctor_id INTEGER NOT NULL REFERENCES doctors(doctor_id) ON DELETE RESTRICT,
 appointment_date DATE NOT NULL, appointment_time TIME NOT NULL, status VARCHAR(30) DEFAULT 'Scheduled'
);
CREATE TABLE IF NOT EXISTS bills (
 bill_id SERIAL PRIMARY KEY, patient_id INTEGER NOT NULL REFERENCES patients(patient_id) ON DELETE CASCADE,
 description VARCHAR(200) NOT NULL, amount NUMERIC(10,2) NOT NULL CHECK(amount>=0),
 bill_date DATE DEFAULT CURRENT_DATE, payment_status VARCHAR(30) DEFAULT 'Unpaid'
);
CREATE TABLE IF NOT EXISTS medicines (
 medicine_id SERIAL PRIMARY KEY, medicine_name VARCHAR(120) NOT NULL, quantity INTEGER NOT NULL DEFAULT 0 CHECK(quantity>=0),
 unit_price NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK(unit_price>=0), expiry_date DATE
);
CREATE TABLE IF NOT EXISTS lab_tests (
 test_id SERIAL PRIMARY KEY, patient_id INTEGER REFERENCES patients(patient_id) ON DELETE SET NULL,
 test_name VARCHAR(120) NOT NULL, test_cost NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK(test_cost>=0),
 result TEXT, test_date DATE DEFAULT CURRENT_DATE
);
CREATE TABLE IF NOT EXISTS audit_logs (
 log_id BIGSERIAL PRIMARY KEY, username VARCHAR(60) NOT NULL, action VARCHAR(160) NOT NULL,
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_appointments_date ON appointments(appointment_date);
CREATE INDEX IF NOT EXISTS idx_bills_patient ON bills(patient_id);
