from pathlib import Path
from datetime import date, timedelta, time
import psycopg2

# Load V3 environment
cfg = {}
for line in Path(".env").read_text(encoding="utf-8-sig").splitlines():
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        cfg[k.strip()] = v.strip().strip('"').strip("'")

conn = psycopg2.connect(
    host=cfg.get("DB_HOST", "localhost"),
    port=cfg.get("DB_PORT", "5432"),
    dbname=cfg.get("DB_NAME", ""),
    user=cfg.get("DB_USER", ""),
    password=cfg.get("DB_PASSWORD", "")
)

try:
    cur = conn.cursor()

    cur.execute("SELECT current_database(), current_schema()")
    db, schema = cur.fetchone()

    if db != "hospital_future3000" or schema != "public":
        raise RuntimeError(
            f"Wrong database/schema: {db}.{schema}. No data inserted."
        )

    print("CONNECTED:", db, schema)

    # 30 fictional patients
    patient_names = [
        "Amina Rahman", "Sakib Hasan", "Nusrat Jahan",
        "Tanvir Ahmed", "Maliha Islam", "Arif Hossain",
        "Sumaiya Akter", "Rafiul Karim", "Farhana Yasmin",
        "Mehedi Hasan", "Sadia Sultana", "Rakibul Islam",
        "Nabila Chowdhury", "Imran Hossain", "Tanjila Akter",
        "Shakil Ahmed", "Mim Akter", "Fahim Rahman",
        "Jannatul Ferdous", "Sabbir Khan", "Nafisa Islam",
        "Rashedul Alam", "Priya Das", "Asif Mahmud",
        "Tasnim Ara", "Shuvo Roy", "Mahin Ahmed",
        "Sanjida Haque", "Riad Hossain", "Lamia Noor"
    ]

    for i, name in enumerate(patient_names, 1):
        cur.execute(
            "SELECT 1 FROM patients WHERE full_name = %s",
            (f"DEMO Patient {i:02d} - {name}",)
        )
        if not cur.fetchone():
            cur.execute("""
                INSERT INTO patients
                (full_name, age, gender, phone, address)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                f"DEMO Patient {i:02d} - {name}",
                18 + (i * 3) % 55,
                "Female" if i % 2 == 0 else "Male",
                f"0190000{i:04d}",
                f"Demo Area {i}, Dhaka"
            ))

    # 12 fictional doctors
    doctor_data = [
        ("Rahman", "Cardiology", 800),
        ("Ahmed", "Medicine", 600),
        ("Islam", "Neurology", 1000),
        ("Hossain", "Orthopedics", 900),
        ("Akter", "Gynecology", 800),
        ("Karim", "Pediatrics", 700),
        ("Hasan", "Dermatology", 750),
        ("Chowdhury", "ENT", 650),
        ("Sultana", "Dental", 600),
        ("Mahmud", "Surgery", 1200),
        ("Yasmin", "Ophthalmology", 700),
        ("Alam", "Psychiatry", 900)
    ]

    for i, (name, specialty, fee) in enumerate(doctor_data, 1):
        full_name = f"DEMO Dr. {name}"
        cur.execute(
            "SELECT 1 FROM doctors WHERE full_name = %s",
            (full_name,)
        )
        if not cur.fetchone():
            cur.execute("""
                INSERT INTO doctors
                (full_name, specialty, phone, consultation_fee)
                VALUES (%s, %s, %s, %s)
            """, (full_name, specialty, f"0180000{i:04d}", fee))

    # Get demo IDs
    cur.execute("""
        SELECT patient_id FROM patients
        WHERE full_name LIKE 'DEMO Patient %'
        ORDER BY patient_id
    """)
    patients = [r[0] for r in cur.fetchall()]

    cur.execute("""
        SELECT doctor_id FROM doctors
        WHERE full_name LIKE 'DEMO Dr. %'
        ORDER BY doctor_id
    """)
    doctors = [r[0] for r in cur.fetchall()]

    if len(patients) < 30 or len(doctors) < 12:
        raise RuntimeError("Demo patient/doctor records incomplete.")

    # 25 appointments
    cur.execute("""
        SELECT COUNT(*) FROM appointments a
        JOIN patients p ON p.patient_id = a.patient_id
        JOIN doctors d ON d.doctor_id = a.doctor_id
        WHERE p.full_name LIKE 'DEMO Patient %'
          AND d.full_name LIKE 'DEMO Dr. %'
    """)
    if cur.fetchone()[0] == 0:
        for i in range(25):
            cur.execute("""
                INSERT INTO appointments
                (patient_id, doctor_id, appointment_date,
                 appointment_time, status)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                patients[i % len(patients)],
                doctors[i % len(doctors)],
                date.today() + timedelta(days=(i % 15) - 5),
                time(9 + (i % 8), (i % 4) * 15),
                ["Scheduled", "Completed", "Scheduled", "Cancelled"][i % 4]
            ))

    # 30 billing records
    cur.execute("""
        SELECT COUNT(*) FROM bills
        WHERE description LIKE 'DEMO - %'
    """)
    if cur.fetchone()[0] == 0:
        for i in range(30):
            cur.execute("""
                INSERT INTO bills
                (patient_id, description, amount, bill_date, payment_status)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                patients[i % len(patients)],
                f"DEMO - Hospital Service Bill {i+1:02d}",
                500 + (i * 275) % 5000,
                date.today() - timedelta(days=i % 20),
                ["Paid", "Unpaid", "Paid"][i % 3]
            ))

    # 25 pharmacy items
    medicines = [
        "Paracetamol 500mg", "Vitamin C 500mg",
        "Antacid Tablets", "Oral Saline", "Calcium Tablets",
        "Vitamin D3", "Cetirizine 10mg", "Zinc Tablets",
        "Cough Syrup", "Antiseptic Solution",
        "Multivitamin", "Iron Tablets", "Eye Drops",
        "Saline Nasal Spray", "Skin Cream",
        "ORS Sachet", "Bandage Roll", "Medical Gloves",
        "Surgical Mask", "Digital Thermometer",
        "Medical Tape", "Cotton Pack", "Hand Sanitizer",
        "Gauze Dressing", "First Aid Kit"
    ]

    cur.execute("""
        SELECT COUNT(*) FROM medicines
        WHERE medicine_name LIKE 'DEMO - %'
    """)
    if cur.fetchone()[0] == 0:
        for i, medicine in enumerate(medicines):
            cur.execute("""
                INSERT INTO medicines
                (medicine_name, quantity, unit_price, expiry_date)
                VALUES (%s, %s, %s, %s)
            """, (
                f"DEMO - {medicine}",
                20 + i * 3,
                20 + i * 7,
                date.today() + timedelta(days=180 + i * 5)
            ))

    # 20 laboratory records
    tests = [
        "Complete Blood Count", "Blood Sugar",
        "Lipid Profile", "Liver Function Test",
        "Kidney Function Test", "Urine Routine",
        "Thyroid Profile", "Hemoglobin Test",
        "Blood Group", "ESR Test",
        "Serum Creatinine", "Uric Acid",
        "Electrolytes", "Vitamin D Test",
        "Vitamin B12 Test", "HbA1c",
        "CRP Test", "Calcium Test",
        "Cholesterol Test", "Malaria Screening"
    ]

    cur.execute("""
        SELECT COUNT(*) FROM lab_tests
        WHERE test_name LIKE 'DEMO - %'
    """)
    if cur.fetchone()[0] == 0:
        for i, test in enumerate(tests):
            cur.execute("""
                INSERT INTO lab_tests
                (patient_id, test_name, test_cost, result, test_date)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                patients[i % len(patients)],
                f"DEMO - {test}",
                200 + i * 50,
                "Pending" if i % 3 == 0 else "Normal",
                date.today() - timedelta(days=i % 10)
            ))

    # 8 activity log entries
    cur.execute("SELECT username FROM users WHERE role = 'admin' LIMIT 1")
    row = cur.fetchone()
    admin_name = row[0] if row else "demo_admin"

    cur.execute("""
        SELECT COUNT(*) FROM audit_logs
        WHERE action LIKE 'DEMO - %'
    """)
    if cur.fetchone()[0] == 0:
        actions = [
            "Demo data initialized",
            "Demo patient records prepared",
            "Demo doctor directory prepared",
            "Demo appointments prepared",
            "Demo billing records prepared",
            "Demo pharmacy inventory prepared",
            "Demo laboratory records prepared",
            "Demo dashboard data prepared"
        ]
        for action in actions:
            cur.execute("""
                INSERT INTO audit_logs (username, action)
                VALUES (%s, %s)
            """, (admin_name, f"DEMO - {action}"))

    conn.commit()

    print("\n========== DEMO DATA SUMMARY ==========")
    for table in [
        "patients", "doctors", "appointments", "bills",
        "medicines", "lab_tests", "audit_logs"
    ]:
        cur.execute(f"SELECT COUNT(*) FROM {table}")
        print(f"{table:15}: {cur.fetchone()[0]} total records")

    print("\nSUCCESS: DEMO DATA INSERTED")
    print("Existing records were not deleted.")

except Exception:
    conn.rollback()
    raise

finally:
    conn.close()
