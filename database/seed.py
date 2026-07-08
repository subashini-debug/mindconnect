"""
database/seed.py
-----------------
Populates the database with sample records so the app is immediately usable
for demos and testing: 1 admin, several psychologists, several patients,
appointments, payments, reviews and messages.

Run directly:
    python -m database.seed
"""

import json
import random
from datetime import datetime, timedelta

import bcrypt

from database.database import init_db, get_session
from database.models import User, Psychologist, Admin, Appointment, Payment, Review, Message, Notification


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


SPECIALTIES = [
    "Anxiety & Stress", "Depression", "Relationship Counseling",
    "Trauma & PTSD", "Child & Adolescent", "Addiction Recovery",
    "Family Therapy", "Grief Counseling"
]

LANGUAGES = ["English", "Spanish", "Hindi", "Tamil", "French", "Mandarin"]


def seed():
    init_db()
    with get_session() as db:
        if db.query(User).count() > 0:
            print("Database already seeded. Skipping.")
            return

        # ---------------- Admin ----------------
        admin_user = User(
            full_name="Alex Morgan",
            email="admin@mindconnect.com",
            password_hash=hash_password("Admin@123"),
            role="admin",
            gender="Non-binary",
        )
        db.add(admin_user)
        db.flush()
        db.add(Admin(user_id=admin_user.id, access_level="super"))

        # ---------------- Psychologists ----------------
        psych_names = [
            ("Dr. Sarah Chen", "Female"), ("Dr. James Wilson", "Male"),
            ("Dr. Priya Nair", "Female"), ("Dr. Michael Brown", "Male"),
            ("Dr. Elena Rossi", "Female"), ("Dr. Arjun Mehta", "Male"),
        ]
        psychologists = []
        for i, (name, gender) in enumerate(psych_names):
            u = User(
                full_name=name,
                email=f"{name.split()[1].lower()}@mindconnect.com",
                password_hash=hash_password("Psych@123"),
                role="psychologist",
                gender=gender,
                date_of_birth=f"19{80+i}-0{(i%9)+1}-15",
            )
            db.add(u)
            db.flush()

            availability = {
                "Monday": ["09:00", "10:00", "14:00", "15:00"],
                "Wednesday": ["09:00", "11:00", "16:00"],
                "Friday": ["10:00", "13:00", "17:00"],
            }
            p = Psychologist(
                user_id=u.id,
                specialty=SPECIALTIES[i % len(SPECIALTIES)],
                qualifications="Ph.D. Clinical Psychology, Licensed Practitioner",
                languages=", ".join(random.sample(LANGUAGES, 2)),
                years_experience=random.randint(3, 20),
                consultation_fee=round(random.uniform(40, 150), 2),
                bio=f"{name} specializes in {SPECIALTIES[i % len(SPECIALTIES)]} "
                    f"with a client-centered, evidence-based approach.",
                availability_json=json.dumps(availability),
                is_approved=True,
                average_rating=round(random.uniform(3.8, 5.0), 1),
                total_reviews=random.randint(5, 60),
            )
            db.add(p)
            db.flush()
            psychologists.append(p)

        # ---------------- Patients ----------------
        patient_names = ["Jordan Lee", "Taylor Kim", "Sam Patel", "Riley Johnson"]
        patients = []
        for i, name in enumerate(patient_names):
            u = User(
                full_name=name,
                email=f"{name.split()[0].lower()}@example.com",
                password_hash=hash_password("Patient@123"),
                role="patient",
                gender=random.choice(["Male", "Female", "Non-binary"]),
                date_of_birth=f"19{90+i}-0{(i%9)+1}-10",
            )
            db.add(u)
            db.flush()
            patients.append(u)

        db.flush()

        # ---------------- Appointments, Payments, Reviews ----------------
        today = datetime.utcnow().date()
        for i in range(10):
            patient = random.choice(patients)
            psych = random.choice(psychologists)
            day_offset = random.randint(-15, 15)
            appt_date = today + timedelta(days=day_offset)
            status = "completed" if day_offset < 0 else random.choice(["pending", "confirmed"])

            appt = Appointment(
                patient_id=patient.id,
                psychologist_id=psych.id,
                appointment_date=appt_date.isoformat(),
                appointment_time=random.choice(["09:00", "10:00", "14:00", "16:00"]),
                duration_minutes=45,
                status=status,
                session_type=random.choice(["video", "chat"]),
                reason_for_visit="Seeking support for daily stress management.",
                notes="Client reports improved mood since last session." if status == "completed" else None,
            )
            db.add(appt)
            db.flush()

            payment_status = "paid" if status == "completed" else "pending"
            db.add(Payment(
                appointment_id=appt.id,
                amount=psych.consultation_fee,
                payment_method=random.choice(["card", "upi", "paypal"]),
                status=payment_status,
                transaction_ref=f"TXN{1000+i}",
                invoice_number=f"INV-{2026}{1000+i}",
            ))

            if status == "completed":
                db.add(Review(
                    appointment_id=appt.id,
                    patient_id=patient.id,
                    psychologist_id=psych.id,
                    rating=random.randint(4, 5),
                    comment="Very helpful and understanding session.",
                ))

        # ---------------- Sample messages ----------------
        p1, psy1 = patients[0], psychologists[0]
        db.add(Message(sender_id=p1.id, receiver_id=psy1.user_id,
                        content="Hi Doctor, looking forward to our session."))
        db.add(Message(sender_id=psy1.user_id, receiver_id=p1.id,
                        content="Hello! Looking forward to it too. See you then."))

        # ---------------- Sample notifications ----------------
        db.add(Notification(
            user_id=p1.id, title="Appointment Confirmed",
            message="Your appointment has been confirmed.", category="appointment"
        ))

        db.commit()
        print("Database seeded successfully.")
        print("Login credentials:")
        print("  Admin:        admin@mindconnect.com / Admin@123")
        print("  Psychologist: chen@mindconnect.com / Psych@123 (and others)")
        print("  Patient:      jordan@example.com / Patient@123")


if __name__ == "__main__":
    seed()
