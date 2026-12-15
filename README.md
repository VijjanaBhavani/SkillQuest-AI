# SkillQuest AI

Students don't know if their resume is strong, which company to target, or when to apply. SkillQuest AI scores your resume per role, maps company skills, builds a time-aware roadmap, and makes learning a game with XP quests and AI boss interviews.

---

## Problem Statement

College students often rely on generic resume checklists that ignore how skill expectations differ across roles and companies.
Without clear gap visibility or a timeline-aware plan, they either miss key fundamentals or apply too early and burn interview cooldowns.
SkillQuest AI turns scattered placement prep into a structured, measurable, and motivating feedback loop.

---

## Our Solution

SkillQuest AI parses a student's PDF or form-built resume, scores readiness against pre-built job description weightages across 4 tech roles and 6 company modes, and builds a personalized Quest Map based on available preparation time (`3 Months` to `2 Years`). Students earn XP by completing skill quests, practicing mock interviews against AI Company Bosses, solving daily debugging challenges, and exporting an updated ATS-friendly PDF resume backed by SQLite persistence.

---

## Key Features

- **1-Click Demo & Custom Onboarding**: Jump in instantly as demo student Aarav Sharma or create a custom student profile with college year, prep horizon, target role, and target company.
- **AI + Deterministic Resume Parser & Builder**: Extracts skills from uploaded PDFs (`pypdf` + Gemini `2.5-flash` with offline keyword fallback) or validates input through the Guided Resume Builder Form.
- **Role-Specific Score & Top 3 Best-Fit Matcher**: Evaluates JD-weighted readiness across 4 roles and 6 company targets, ranking best-fit roles with interactive Plotly charts and skill gap progress bars.
- **Fog-of-War Apply Gate (80%+ Threshold)**: Locks direct company application links until readiness reaches `80%` and shows interview chances relative to a `42%` student baseline.
- **Time-Aware Quest Map & Auto-Resume Sync**: Switches between **Survival Sprint Mode** (`3–6 Months`) and **Legend Mastery Mode** (`1–2 Years`), automatically syncing completed quest skills to SQLite and the resume.
- **Pure-Python ATS Resume PDF Export**: Generates downloadable Draft or Final Interview-Ready PDF resumes displaying verified quest skills and project deliverables.
- **Boss Arena (AI Mock Interview Battle)**: Challenges weak/missing skills against a `100 HP` company boss using Gemini or a curated fallback bank, grading answers (`0–10`) for HP damage and readiness boosts (`+5%` per defeat, up to `+15%`).
- **Daily Mystery Loot Box & 25-Min Focus Timer**: Rewards daily technical MCQs (`+50 XP` + streak increase) and deep-work Pomodoro sprints (`+30 XP`).
- **Deadline Tracker, Beyond-Skills Vault & SQLite Inspector**: Tracks pre-loaded 2027 and custom deadlines, surfaces curated hackathons/certifications, and provides a live view of all 5 SQLite tables.

---

## How It Works

1. **Onboard**: Choose **1-Click Demo Student Login** or submit **Create Your Student Profile** on the login screen.
2. **Parse or Build Resume**: Open **Resume & Role Match** to upload a PDF resume, load the sample resume, or submit the Guided Resume Builder Form.
3. **Inspect Company Match & Gaps**: Review your Top 3 Best-Fit Roles, switch roles/companies, and inspect your JD-weighted skill breakdown.
4. **Complete Time-Aware Quests**: Visit **Quest Map** to calibrate your timeline (`3 Months`–`2 Years`), complete high-weightage quests (`+100–150 XP`), and auto-sync mastered skills to your resume.
5. **Defeat Bosses, Track Deadlines & Export PDF**: Battle the Boss in **Boss Arena**, unlock direct application portals at `80%+` readiness on **Command Center**, track applications in **Deadlines & Vault**, and download your **Resume PDF**.

---

## Tech Stack

- **Language & Framework**: Python + Streamlit (`streamlit`, dark Obsidian UI configured in `.streamlit/config.toml`)
- **AI & Validation**: Google GenAI SDK (`google-genai`, `gemini-2.5-flash`) + `pydantic` structured outputs, with deterministic offline fallbacks
- **PDF Processing**: `pypdf` for PDF text extraction + pure-Python PDF 1.4 generator in `ai_engine.py`
- **Data Visualization**: `plotly` (`plotly.graph_objects`)
- **Database**: Built-in `sqlite3` (`skillquest.db`)

---

## Database

SkillQuest AI initializes 5 relational tables in `skillquest.db` via `database.py`:

- `users`: Stores student profile metadata, target role/company, XP, streak, readiness score, boss HP/defeats, last loot date, and Pomodoro count.
- `resumes`: Stores resume contact details, education/project summaries, `skills_json`, `skill_levels_json`, `quest_skills_json`, raw text, and parser mode.
- `quests`: Persists generated roadmap quests, JD weightages, XP rewards, curated resource links, and `pending`/`completed` status.
- `deadlines`: Stores pre-loaded 2027 internship/placement opportunities and user-created custom deadlines.
- `interview_logs`: Logs Boss Arena interview turns with question, student answer, score (`0–10`), damage dealt, boss HP after strike, feedback, and model answer.

---

## How JD Weightage Works

`jd_data.py` stores the industry skill dataset used for scoring and roadmap prioritization:

- **Canonical Skill Catalog (`SKILL_CATALOG`)**: Defines 22 core technical skills with keyword aliases (for resume parsing), estimated study hours, free learning URLs, and Sprint vs Mastery tags.
- **Role & Company Matrix (`ROLE_COMPANY_WEIGHTAGES`)**: Maps 4 target roles (`Software Development Engineer (SDE)`, `AI / Machine Learning Engineer`, `Data Analyst`, `Full-Stack Web Developer`) across 6 company modes (`All Companies (Core Industry Standard)`, `Google`, `Microsoft`, `Amazon`, `Infosys / Service-Based Tech`, `High-Growth Startup`). Every role-company dictionary sums to exactly `100` at import time.
- **Readiness Calculation (`score_role_readiness`)**: Multiplies each skill's JD weight by the student's resume proficiency (`0.0–1.0`, promoted to `1.0` when its quest is completed), sums the earned weights, and adds a Boss defeat bonus (`+5%` per boss defeated, capped at `+15%`), up to `100%`.

---

## Screenshots

### Dashboard (Command Center)
![Dashboard](screenshots/2.png)

### Resume Score & Skill Gap Breakdown
![Resume Score](screenshots/6.png)

### Company DNA & Top 3 Best-Fit Roles
![Company DNA](screenshots/5.png)

### Roadmap / Quest Map
![Roadmap / Quest Map](screenshots/7.png)

### Boss Arena
![Boss Arena](screenshots/9.png)

### Resume Parser, Guided Builder & PDF Export Flow
![Resume PDF & Builder](screenshots/4.png)

---

## How to Run Locally

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd skillquest
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv .venv
   # Windows (PowerShell)
   .\.venv\Scripts\Activate.ps1
   # macOS / Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   # Windows (PowerShell)
   Copy-Item .env.example .env
   # macOS / Linux
   cp .env.example .env
   ```
   Open `.env` and set your `GEMINI_API_KEY` (optional — if omitted or left as placeholder, SkillQuest AI runs cleanly using its built-in Deterministic Engine).

5. **Run the application**
   ```bash
   python -m streamlit run app.py
   ```

---

## Future Scope

- Internship vs Job Mode
- Extra-Curricular Suggestions
- Daily Motivation Quote
- Deadline Reminders & Smart Alerts: When a new Scholarship, Internship, or Job Title is added that matches the student's profile, send an early reminder so student can apply early, with Official Application Link
- Scholarship & Internship Discovery

---

## Author

**VijjanaBhavani**
