# UAE Food Safety Compliance Manager

A comprehensive web application for managing certifications, compliance, training, and health & safety records for food and beverage workers in the UAE.

## Features

- **Worker Management**: Add, view, and track all workers with complete profile information
- **Certifications Tracking**: Manage multiple certification types (Food Handler, HACCP, Allergen Awareness, Fire Safety, First Aid, Health Screening)
- **Training Management**: Schedule and track training sessions with completion status
- **Health & Safety Records**: Document inspection findings and corrective actions
- **Compliance Tracking**: Monitor regulatory compliance and identify issues
- **Dashboard**: Real-time statistics and insights

## Tech Stack

### Backend
- FastAPI (Python)
- In-memory database (proof of concept)
- RESTful API endpoints
- Deployed on Fly.io

### Frontend
- React + TypeScript
- Vite
- Tailwind CSS
- shadcn/ui components
- Lucide icons

## Project Structure

```
uae-food-safety-compliance/
├── backend/              # FastAPI backend application
│   ├── app/
│   │   ├── __init__.py
│   │   └── main.py      # Main application with API endpoints
│   ├── pyproject.toml   # Python dependencies
│   └── poetry.lock
├── frontend/            # React frontend application
│   ├── src/
│   │   ├── App.tsx     # Main application component
│   │   ├── components/ # UI components (shadcn/ui)
│   │   └── main.tsx
│   ├── package.json
│   └── .env            # Environment variables
└── README.md
```

## Getting Started

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Install dependencies:
   ```bash
   poetry install
   ```

3. Start the development server:
   ```bash
   poetry run fastapi dev app/main.py
   ```

The backend will be available at http://localhost:8000

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Configure the backend URL in `.env`:
   ```
   VITE_API_URL=http://localhost:8000
   ```

4. Start the development server:
   ```bash
   npm run dev
   ```

The frontend will be available at http://localhost:5173

## Deployment

### Backend Deployment

The backend is deployed on Fly.io:
```bash
# Deploy from backend directory
fly deploy
```

Backend URL: https://app-mepqnbmk.fly.dev

### Frontend Deployment

The frontend is deployed as a static site:
```bash
# Build the frontend
cd frontend
npm run build

# Deploy the dist/ folder
```

Frontend URL: https://certification-management-app-gen75r2t.devinapps.com

## API Endpoints

### Workers
- `GET /workers` - Get all workers
- `GET /workers/{id}` - Get worker by ID
- `POST /workers` - Create new worker
- `PUT /workers/{id}` - Update worker
- `DELETE /workers/{id}` - Delete worker

### Certifications
- `GET /certifications` - Get all certifications
- `GET /certifications/{id}` - Get certification by ID
- `POST /certifications` - Create new certification
- `PUT /certifications/{id}` - Update certification
- `DELETE /certifications/{id}` - Delete certification

### Trainings
- `GET /trainings` - Get all trainings
- `GET /trainings/{id}` - Get training by ID
- `POST /trainings` - Create new training
- `PUT /trainings/{id}` - Update training
- `DELETE /trainings/{id}` - Delete training

### Health & Safety
- `GET /health-safety` - Get all health & safety records
- `GET /health-safety/{id}` - Get record by ID
- `POST /health-safety` - Create new record
- `PUT /health-safety/{id}` - Update record
- `DELETE /health-safety/{id}` - Delete record

### Compliance
- `GET /compliance` - Get all compliance records
- `GET /compliance/{id}` - Get record by ID
- `POST /compliance` - Create new record
- `PUT /compliance/{id}` - Update record
- `DELETE /compliance/{id}` - Delete record

### Dashboard
- `GET /dashboard/stats` - Get dashboard statistics

## Important Notes

- The backend uses an in-memory database, so data will be reset when the server restarts
- This is a proof of concept implementation
- For production use, integrate with a persistent database (PostgreSQL, MongoDB, etc.)

## Testing

To run lint checks:
```bash
cd frontend
npm run lint
```

## License

MIT
