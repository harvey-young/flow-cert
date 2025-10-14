from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import date, datetime
from typing import List, Optional
from enum import Enum
from .whatsapp_webhook import router as whatsapp_router
from .whatsapp_service import whatsapp_service
from .document_storage import document_storage
from .config import whatsapp_config

app = FastAPI()

# Disable CORS. Do not remove this for full-stack development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

app.include_router(whatsapp_router)

class CertificationStatus(str, Enum):
    ACTIVE = "active"
    EXPIRED = "expired"
    EXPIRING_SOON = "expiring_soon"

class CertificationType(str, Enum):
    FOOD_HANDLER = "food_handler"
    ALLERGEN_AWARENESS = "allergen_awareness"
    HACCP = "haccp"
    FIRE_SAFETY = "fire_safety"
    FIRST_AID = "first_aid"
    HEALTH_SCREENING = "health_screening"

class TrainingStatus(str, Enum):
    SCHEDULED = "scheduled"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class ComplianceStatus(str, Enum):
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    PENDING = "pending"

class Worker(BaseModel):
    id: Optional[int] = None
    name: str
    email: str
    phone: str
    position: str
    hire_date: date
    status: str = "active"

class Certification(BaseModel):
    id: Optional[int] = None
    worker_id: int
    type: CertificationType
    issue_date: date
    expiry_date: date
    issuing_authority: str
    certificate_number: str
    status: CertificationStatus

class Training(BaseModel):
    id: Optional[int] = None
    worker_id: int
    title: str
    description: str
    scheduled_date: date
    completion_date: Optional[date] = None
    duration_hours: float
    trainer_name: str
    status: TrainingStatus

class HealthSafety(BaseModel):
    id: Optional[int] = None
    worker_id: int
    inspection_date: date
    type: str
    findings: str
    corrective_actions: Optional[str] = None
    follow_up_date: Optional[date] = None
    status: ComplianceStatus

class ComplianceRecord(BaseModel):
    id: Optional[int] = None
    worker_id: int
    record_date: date
    regulation: str
    status: ComplianceStatus
    notes: Optional[str] = None

workers_db: List[Worker] = []
certifications_db: List[Certification] = []
trainings_db: List[Training] = []
health_safety_db: List[HealthSafety] = []
compliance_db: List[ComplianceRecord] = []

worker_counter = 1
certification_counter = 1
training_counter = 1
health_safety_counter = 1
compliance_counter = 1

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}

@app.get("/workers", response_model=List[Worker])
async def get_workers():
    return workers_db

@app.get("/workers/{worker_id}", response_model=Worker)
async def get_worker(worker_id: int):
    worker = next((w for w in workers_db if w.id == worker_id), None)
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")
    return worker

@app.post("/workers", response_model=Worker)
async def create_worker(worker: Worker):
    global worker_counter
    worker.id = worker_counter
    worker_counter += 1
    workers_db.append(worker)
    return worker

@app.put("/workers/{worker_id}", response_model=Worker)
async def update_worker(worker_id: int, worker: Worker):
    index = next((i for i, w in enumerate(workers_db) if w.id == worker_id), None)
    if index is None:
        raise HTTPException(status_code=404, detail="Worker not found")
    worker.id = worker_id
    workers_db[index] = worker
    return worker

@app.delete("/workers/{worker_id}")
async def delete_worker(worker_id: int):
    index = next((i for i, w in enumerate(workers_db) if w.id == worker_id), None)
    if index is None:
        raise HTTPException(status_code=404, detail="Worker not found")
    workers_db.pop(index)
    return {"message": "Worker deleted successfully"}

@app.get("/certifications", response_model=List[Certification])
async def get_certifications(worker_id: Optional[int] = None):
    if worker_id:
        return [c for c in certifications_db if c.worker_id == worker_id]
    return certifications_db

@app.get("/certifications/{certification_id}", response_model=Certification)
async def get_certification(certification_id: int):
    cert = next((c for c in certifications_db if c.id == certification_id), None)
    if not cert:
        raise HTTPException(status_code=404, detail="Certification not found")
    return cert

@app.post("/certifications", response_model=Certification)
async def create_certification(certification: Certification):
    global certification_counter
    certification.id = certification_counter
    certification_counter += 1
    certifications_db.append(certification)
    return certification

@app.put("/certifications/{certification_id}", response_model=Certification)
async def update_certification(certification_id: int, certification: Certification):
    index = next((i for i, c in enumerate(certifications_db) if c.id == certification_id), None)
    if index is None:
        raise HTTPException(status_code=404, detail="Certification not found")
    certification.id = certification_id
    certifications_db[index] = certification
    return certification

@app.delete("/certifications/{certification_id}")
async def delete_certification(certification_id: int):
    index = next((i for i, c in enumerate(certifications_db) if c.id == certification_id), None)
    if index is None:
        raise HTTPException(status_code=404, detail="Certification not found")
    certifications_db.pop(index)
    return {"message": "Certification deleted successfully"}

@app.get("/trainings", response_model=List[Training])
async def get_trainings(worker_id: Optional[int] = None):
    if worker_id:
        return [t for t in trainings_db if t.worker_id == worker_id]
    return trainings_db

@app.get("/trainings/{training_id}", response_model=Training)
async def get_training(training_id: int):
    training = next((t for t in trainings_db if t.id == training_id), None)
    if not training:
        raise HTTPException(status_code=404, detail="Training not found")
    return training

@app.post("/trainings", response_model=Training)
async def create_training(training: Training):
    global training_counter
    training.id = training_counter
    training_counter += 1
    trainings_db.append(training)
    return training

@app.put("/trainings/{training_id}", response_model=Training)
async def update_training(training_id: int, training: Training):
    index = next((i for i, t in enumerate(trainings_db) if t.id == training_id), None)
    if index is None:
        raise HTTPException(status_code=404, detail="Training not found")
    training.id = training_id
    trainings_db[index] = training
    return training

@app.delete("/trainings/{training_id}")
async def delete_training(training_id: int):
    index = next((i for i, t in enumerate(trainings_db) if t.id == training_id), None)
    if index is None:
        raise HTTPException(status_code=404, detail="Training not found")
    trainings_db.pop(index)
    return {"message": "Training deleted successfully"}

@app.get("/health-safety", response_model=List[HealthSafety])
async def get_health_safety_records(worker_id: Optional[int] = None):
    if worker_id:
        return [h for h in health_safety_db if h.worker_id == worker_id]
    return health_safety_db

@app.get("/health-safety/{record_id}", response_model=HealthSafety)
async def get_health_safety_record(record_id: int):
    record = next((h for h in health_safety_db if h.id == record_id), None)
    if not record:
        raise HTTPException(status_code=404, detail="Health & Safety record not found")
    return record

@app.post("/health-safety", response_model=HealthSafety)
async def create_health_safety_record(record: HealthSafety):
    global health_safety_counter
    record.id = health_safety_counter
    health_safety_counter += 1
    health_safety_db.append(record)
    return record

@app.put("/health-safety/{record_id}", response_model=HealthSafety)
async def update_health_safety_record(record_id: int, record: HealthSafety):
    index = next((i for i, h in enumerate(health_safety_db) if h.id == record_id), None)
    if index is None:
        raise HTTPException(status_code=404, detail="Health & Safety record not found")
    record.id = record_id
    health_safety_db[index] = record
    return record

@app.delete("/health-safety/{record_id}")
async def delete_health_safety_record(record_id: int):
    index = next((i for i, h in enumerate(health_safety_db) if h.id == record_id), None)
    if index is None:
        raise HTTPException(status_code=404, detail="Health & Safety record not found")
    health_safety_db.pop(index)
    return {"message": "Health & Safety record deleted successfully"}

@app.get("/compliance", response_model=List[ComplianceRecord])
async def get_compliance_records(worker_id: Optional[int] = None):
    if worker_id:
        return [c for c in compliance_db if c.worker_id == worker_id]
    return compliance_db

@app.get("/compliance/{record_id}", response_model=ComplianceRecord)
async def get_compliance_record(record_id: int):
    record = next((c for c in compliance_db if c.id == record_id), None)
    if not record:
        raise HTTPException(status_code=404, detail="Compliance record not found")
    return record

@app.post("/compliance", response_model=ComplianceRecord)
async def create_compliance_record(record: ComplianceRecord):
    global compliance_counter
    record.id = compliance_counter
    compliance_counter += 1
    compliance_db.append(record)
    return record

@app.put("/compliance/{record_id}", response_model=ComplianceRecord)
async def update_compliance_record(record_id: int, record: ComplianceRecord):
    index = next((i for i, c in enumerate(compliance_db) if c.id == record_id), None)
    if index is None:
        raise HTTPException(status_code=404, detail="Compliance record not found")
    record.id = record_id
    compliance_db[index] = record
    return record

@app.delete("/compliance/{record_id}")
async def delete_compliance_record(record_id: int):
    index = next((i for i, c in enumerate(compliance_db) if c.id == record_id), None)
    if index is None:
        raise HTTPException(status_code=404, detail="Compliance record not found")
    compliance_db.pop(index)
    return {"message": "Compliance record deleted successfully"}

@app.get("/dashboard/stats")
async def get_dashboard_stats():
    total_workers = len(workers_db)
    active_workers = len([w for w in workers_db if w.status == "active"])
    total_certifications = len(certifications_db)
    active_certs = len([c for c in certifications_db if c.status == CertificationStatus.ACTIVE])
    expiring_soon = len([c for c in certifications_db if c.status == CertificationStatus.EXPIRING_SOON])
    expired_certs = len([c for c in certifications_db if c.status == CertificationStatus.EXPIRED])
    pending_trainings = len([t for t in trainings_db if t.status == TrainingStatus.SCHEDULED])
    completed_trainings = len([t for t in trainings_db if t.status == TrainingStatus.COMPLETED])
    compliance_issues = len([c for c in compliance_db if c.status == ComplianceStatus.NON_COMPLIANT])
    
    return {
        "total_workers": total_workers,
        "active_workers": active_workers,
        "total_certifications": total_certifications,
        "active_certifications": active_certs,
        "expiring_soon": expiring_soon,
        "expired_certifications": expired_certs,
        "pending_trainings": pending_trainings,
        "completed_trainings": completed_trainings,
        "compliance_issues": compliance_issues
    }

@app.get("/whatsapp/config")
async def get_whatsapp_config():
    """Get WhatsApp configuration status"""
    return {
        "is_configured": whatsapp_config.is_configured(),
        "missing_credentials": whatsapp_config.get_missing_credentials(),
        "api_version": whatsapp_config.api_version
    }

@app.post("/notifications/certification-reminder/{certification_id}")
async def send_certification_reminder(certification_id: int):
    """Send WhatsApp reminder for a certification"""
    cert = next((c for c in certifications_db if c.id == certification_id), None)
    if not cert:
        raise HTTPException(status_code=404, detail="Certification not found")
    
    worker = next((w for w in workers_db if w.id == cert.worker_id), None)
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")
    
    try:
        result = await whatsapp_service.send_certification_reminder(
            worker_name=worker.name,
            phone=worker.phone,
            cert_type=cert.type.value.replace("_", " ").title(),
            expiry_date=str(cert.expiry_date)
        )
        return {"status": "success", "message": "Reminder sent", "whatsapp_response": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/notifications/training-reminder/{training_id}")
async def send_training_reminder(training_id: int):
    """Send WhatsApp reminder for a training"""
    training = next((t for t in trainings_db if t.id == training_id), None)
    if not training:
        raise HTTPException(status_code=404, detail="Training not found")
    
    worker = next((w for w in workers_db if w.id == training.worker_id), None)
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")
    
    try:
        result = await whatsapp_service.send_training_reminder(
            worker_name=worker.name,
            phone=worker.phone,
            training_title=training.title,
            scheduled_date=str(training.scheduled_date)
        )
        return {"status": "success", "message": "Reminder sent", "whatsapp_response": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/documents")
async def get_documents(worker_id: Optional[int] = None, from_phone: Optional[str] = None):
    """Get all documents with optional filtering"""
    documents = document_storage.get_documents(worker_id=worker_id, from_phone=from_phone)
    return documents

@app.get("/documents/{doc_id}")
async def get_document(doc_id: str):
    """Get a specific document by ID"""
    doc = document_storage.get_document(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc

@app.post("/documents/{doc_id}/associate-worker/{worker_id}")
async def associate_document_with_worker(doc_id: str, worker_id: int):
    """Associate a document with a worker"""
    worker = next((w for w in workers_db if w.id == worker_id), None)
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")
    
    success = document_storage.associate_with_worker(doc_id, worker_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {"status": "success", "message": "Document associated with worker"}

@app.post("/documents/{doc_id}/associate-certification/{certification_id}")
async def associate_document_with_certification(doc_id: str, certification_id: int):
    """Associate a document with a certification"""
    cert = next((c for c in certifications_db if c.id == certification_id), None)
    if not cert:
        raise HTTPException(status_code=404, detail="Certification not found")
    
    success = document_storage.associate_with_certification(doc_id, certification_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {"status": "success", "message": "Document associated with certification"}

@app.delete("/documents/{doc_id}")
async def delete_document(doc_id: str):
    """Delete a document"""
    success = document_storage.delete_document(doc_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {"message": "Document deleted successfully"}
