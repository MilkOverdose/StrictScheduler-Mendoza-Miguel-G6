# StrictScheduler

A Django web application designed to help users—especially students—plan personal goals, structure daily routines chronologically, and track daily completion without distraction.

## Core Feature: Goal & Routine Creation

* **Goal Management (CRUD):** Members can create, view, edit, and delete personal Goals with a title, description, category (`ACADEMIC`, `HEALTH`, `CAREER`, `PERSONAL`), target date, and status (`ACTIVE`, `COMPLETED`, `PAUSED`).
* **Routine Scheduling (CRUD):** Members can attach time-bound daily or weekly Routines (`start_time`, `end_time`, frequency, notes) to any of their active Goals and view them in a chronological schedule.
* **Daily Check-ins & Progress Tracking:** Members can mark routines completed for the current day (`RoutineLog`), automatically updating the parent Goal's completion progress bar.
* **Role-Based Access Control:**
  * **Member (`MEMBER`):** Full CRUD access restricted strictly to their own Goals and Routines.
  * **Admin (`ADMIN`):** System-wide visibility across all users' Goals and Routines with summary metrics and username filtering.
* **Validation & Business Rules:**
  * Goal target dates cannot be set in the past.
  * Routine end times must be strictly after start times.
  * Overlapping active routines for the same user are blocked to prevent double-booking.
  * Routines can only be linked to Goals owned by the logged-in user.

## Setup & Installation

1. Clone the repository and switch to the `develop` branch:
   ```bash
   git clone <your-repository-url>
   cd StrictScheduler-Mendoza-Miguel-G6
   git checkout develop
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # Windows (PowerShell)
   .\venv\Scripts\Activate.ps1
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root (`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`), apply migrations, and start the development server:
   ```bash
   python manage.py migrate
   python manage.py runserver 8080
   ```

## Running Automated Tests

Run the automated test suite in `core/tests.py` covering form validation, time-slot conflict checks, authentication, role-based access control, cross-user record protection, and daily check-ins:

```bash
python manage.py test
```
