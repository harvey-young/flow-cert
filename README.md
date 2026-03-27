# flow-cert

Compliance management for food & beverage workers in the UAE.

Food businesses operating under UAE food safety regulations carry a heavy administrative burden — tracking staff certifications, scheduling mandatory training, logging health inspections, and evidencing compliance across a workforce that often turns over quickly. Most operators manage this in spreadsheets, which creates risk: expired certificates go unnoticed, training lapses aren't caught, and inspections become stressful scrambles.

flow-cert replaces that with a single, clear system of record.

## What it does

- **Worker profiles** — one place for every employee's details and compliance status
- **Certification tracking** — monitors Food Handler, HACCP, Allergen Awareness, Fire Safety, First Aid, and Health Screening certificates with expiry alerts
- **Training management** — schedule sessions, track completion, maintain history
- **Health & Safety records** — log inspection findings and corrective actions
- **Compliance records** — track regulatory status per worker, surface issues early
- **Dashboard** — at-a-glance view of where the business stands

## Running locally

**Backend**
```bash
cd backend
poetry install
poetry run fastapi dev app/main.py
# http://localhost:8000
```

**Frontend**
```bash
cd frontend
npm install
# set VITE_API_URL=http://localhost:8000 in frontend/.env
npm run dev
# http://localhost:5173
```
