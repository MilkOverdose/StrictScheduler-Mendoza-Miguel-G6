# StrictScheduler

A Django web application for managing personal goals, scheduling daily routines chronologically, and tracking daily routine check-ins with role-based access control (`ADMIN` and `MEMBER`).

## Setup & Installation

1. Clone the repository and navigate into the project folder:
   ```bash
   git clone https://github.com
   cd StrictScheduler-Mendoza-Miguel-G6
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

4. Configure environment variables in a `.env` file (`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`), run migrations, and start the server:
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

## Running Automated Tests

This project includes an automated Django test suite in `core/tests.py` covering form validation, past target-date rules, routine time-slot conflict detection, authentication enforcement, role-based access control, cross-user record protection (IDOR), and daily routine check-ins.

```bash
python manage.py test
```

Expected output:
```text
Ran 10 tests in 0.xxx s

OK
```
