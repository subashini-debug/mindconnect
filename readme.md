# 🧠 MindConnect — Virtual Mental Health Platform

MindConnect is a Streamlit-based platform that lets patients discover, book,
and securely communicate with licensed psychologists, with dedicated
dashboards for patients, psychologists, and administrators, plus an
AI-powered wellness assistant.

> ⚠️ **Not a crisis service.** MindConnect is a booking/communication
> platform and general wellness aid. It is not a substitute for emergency
> services. Anyone in crisis should contact local emergency services or a
> crisis line immediately.

---

## Features

- **Authentication**: secure registration/login, bcrypt password hashing, role-based access (patient / psychologist / admin)
- **Psychologist directory**: search, filters, ratings, reviews, qualifications, languages, fees, availability
- **Appointments**: book, cancel, reschedule, view history, avoid double-booking
- **Secure chat**: timestamped messaging, scoped to actual patient–psychologist relationships
- **Video consultation**: professional placeholder UI with join flow + session timer (ready to wire into a real video SDK)
- **Payments**: payment UI, invoices, payment history
- **AI Wellness Assistant**: powered by Groq (Llama models) — educational only, with a deterministic crisis-response safety layer
- **Psychologist dashboard**: today's/upcoming appointments, earnings, patient history, session notes, availability scheduler, personal analytics
- **Admin dashboard**: user management, psychologist approvals, appointment monitoring, revenue analytics, reviews/feedback, CSV reports
- **Analytics**: interactive Plotly charts (revenue, appointments, active users, top psychologists, specialties, demographics, ratings)

---

## Tech Stack

Python 3.12+ · Streamlit · SQLAlchemy (SQLite by default, PostgreSQL-ready) · Pandas · Plotly · Groq API · bcrypt · python-dotenv

---

## Project Structure

```text
MindConnect/
├── app.py                     # Main entry point & router
├── requirements.txt
├── .env.example
├── database/                  # Models, connection, schema, seed data
├── authentication/            # Login, registration, auth utilities
├── ai/                        # Groq-powered wellness assistant
├── dashboards/                # Patient / Psychologist / Admin dashboards
├── pages/                     # Home, directory, booking, chat, video, payments, FAQ, profile, settings
├── analytics/                 # Plotly chart builders
├── utils/                     # Validators, helpers, email service
└── assets/                    # CSS theme, images
```

---

## Installation

1. **Clone/copy the project** and move into the folder:
   ```bash
   cd MindConnect
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   ```bash
   cp .env.example .env
   ```
   Then edit `.env` and set at minimum:
   ```
   GROQ_API_KEY=your_groq_api_key_here
   ```
   Get a free Groq API key at https://console.groq.com. Without it, the AI
   Assistant page will still load and show a graceful fallback message.

5. **Run the app**:
   ```bash
   streamlit run app.py
   ```
   On first run, the app automatically creates `database.db` and seeds it
   with demo accounts (see below).

6. Open the URL Streamlit prints (typically http://localhost:8501).

---

## Demo Credentials (auto-seeded)

| Role         | Email                        | Password     |
|--------------|-------------------------------|---------------|
| Admin        | admin@mindconnect.com         | Admin@123     |
| Psychologist | chen@mindconnect.com          | Psych@123     |
| Psychologist | wilson@mindconnect.com        | Psych@123     |
| Patient      | jordan@example.com            | Patient@123   |

(Additional psychologists and patients are also seeded — see `database/seed.py`.)

---

## Switching to PostgreSQL

Set `DATABASE_URL` in `.env`:
```
DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/mindconnect
```
Install the driver: `pip install psycopg2-binary`, then run the app — tables
are created automatically via SQLAlchemy on first run.

---

## Security Notes

- Passwords are hashed with **bcrypt**, never stored in plaintext.
- Database access goes through **SQLAlchemy's ORM/parameterized queries**, protecting against SQL injection.
- Role-based route guards (`require_role`) gate every sensitive page.
- Chat is scoped so patients and psychologists can only message people they have an actual appointment relationship with.
- The `payments.py` page demonstrates a payment **UI/flow only** — it does not collect or store real card data. In production, integrate a PCI-compliant processor (Stripe, Razorpay, etc.) via their hosted checkout / tokenization APIs instead of handling raw card numbers.
- The AI assistant has a hard-coded, non-LLM-dependent crisis-response path that activates on self-harm/suicide language, ensuring crisis messaging is consistent regardless of model behavior.

---

## AI Assistant Scope

The Groq-powered assistant (`ai/groq_assistant.py`) is restricted by system
prompt and code-level guardrails to:
- General wellness education, coping strategies, and stress-management tips
- Explaining therapy modalities in general terms
- Helping users prepare questions for their therapist
- Summarizing user-provided educational articles

It is explicitly instructed **never** to diagnose, prescribe medication, or
claim to replace a licensed psychologist, and self-harm/suicide language is
intercepted before it ever reaches the LLM, routing instead to a fixed,
compassionate crisis-resources response.

---

## License

This is a demonstration/reference project. Adapt licensing, compliance
review (e.g., HIPAA/GDPR as applicable to your jurisdiction), and
production-hardening before handling real patient data.
