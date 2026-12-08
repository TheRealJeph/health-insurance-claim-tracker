# Health Insurance Claim Tracker
MVP starter: Django REST Framework + React + TypeScript + Vite. PostgreSQL connection is Supabase-compatible.

## Backend (PowerShell)
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver

## Frontend (second terminal)
cd frontend
npm install
Copy-Item .env.example .env
npm run dev

Open http://localhost:5173. API: http://127.0.0.1:8000/api/

For Supabase, create a project and set DATABASE_URL in backend/.env to its PostgreSQL connection string. Leave it empty to use local SQLite first. Put the supplied hospital reception image at frontend/public/images/hospital-background.png.

This is a development MVP. Before handling real health information, configure production secrets, HTTPS, private file storage and signed downloads, email password recovery, audit logging, rate limiting, malware scanning, backups and applicable privacy compliance.


## Account registration and officer approval

The public registration form supports two account types:

- **Patient:** registration activates the account immediately and returns a login token.
- **Insurance Officer:** registration requires a selected healthcare facility. The account is created inactive with `officer_approval_status=pending`; no login token is issued.

An administrator must be created manually with `python manage.py createsuperuser`. In Django Admin, open **Users**, select pending officer accounts, and use the **Approve selected insurance officer registrations** or **Reject selected insurance officer registrations** action. Approved officers become active and can sign in. Rejected officers remain inactive.

The public registration API does not accept the `admin` role. The facilities list is publicly readable so officer applicants can select their facility.

After pulling these changes into an existing local checkout, activate the backend virtual environment and run:

```powershell
python manage.py migrate
```
