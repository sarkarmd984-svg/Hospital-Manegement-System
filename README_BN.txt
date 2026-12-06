HMS FUTURE 3000 V3 — QUICK START (Windows)
==========================================

1) PostgreSQL / pgAdmin-এ hospital_db database আগে থেকেই থাকলে সেটিই ব্যবহার হবে। না থাকলে pgAdmin-এ CREATE DATABASE hospital_db; রান করুন।
2) এই folder-এর .env.example ফাইল কপি করে .env নাম দিন।
3) .env ফাইলে PostgreSQL-এর DB_PASSWORD-এ নিজের postgres password লিখুন। DB_NAME=hospital_db রাখুন।
4) run.bat ডাবল-ক্লিক করুন। প্রথমবার Python package install হবে এবং V3 প্রয়োজনীয় টেবিল তৈরি করবে।
5) users টেবিলে কোনো account না থাকলে প্রথমবার অ্যাপ নিজেই administrator username/password তৈরি করতে বলবে। Password কমপক্ষে 10 অক্ষরের দিন।
6) Admin login করে User Access থেকে staff/doctor/patient account তৈরি করতে পারবেন। Doctor/Patient role-এর জন্য Linked Profile ID দিন।

FEATURES
- FUTURE 3000 dark futuristic dashboard and navigation
- PostgreSQL connection using .env configuration
- Secure password hashing (PBKDF2-HMAC-SHA256)
- Role-based login: Admin, Staff, Doctor, Patient
- Dashboard statistics and upcoming appointments
- Patients, Doctors, Appointments, Billing, Pharmacy, Laboratory modules
- Search, create, update and delete (admin update/delete; role-specific creation)
- User account creation, password reset, enable/disable
- Administrator activity log
- Existing patient/doctor/appointment/billing records are not dropped or reset

IMPORTANT
- V3 schema is additive and does not DROP existing tables or records.
- Use demo/sample data only. This classroom project is not certified for real patient records.
- Ensure your existing V2 schema uses the same PostgreSQL table/column names (hospital_db, patients.full_name, doctors.full_name, etc.).
- If your database password is wrong, correct .env; do not change or reset PostgreSQL data.
