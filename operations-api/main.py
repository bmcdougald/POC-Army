from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey, Text, CheckConstraint, text, Date
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship
from datetime import datetime, date
from typing import List, Optional
from pydantic import BaseModel
import os
import httpx
import time

# Database setup with retry logic
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@database:5432/army_readiness")

def get_db_engine():
    max_retries = 5
    retry_delay = 5
    
    for attempt in range(max_retries):
        try:
            engine = create_engine(DATABASE_URL)
            # Test connection
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print("Database connection successful")
            return engine
        except Exception as e:
            print(f"Database connection attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                print(f"Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
            else:
                raise Exception("Could not connect to database after multiple attempts")

engine = get_db_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Models
class Unit(Base):
    __tablename__ = "units"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    type = Column(String(50), nullable=False)
    parent_unit_id = Column(Integer, ForeignKey("units.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    personnel = relationship("Personnel", back_populates="unit")
    equipment = relationship("Equipment", back_populates="unit")
    missions = relationship("Mission", back_populates="unit")

class Personnel(Base):
    __tablename__ = "personnel"
    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    rank = Column(String(20), nullable=False)
    unit_id = Column(Integer, ForeignKey("units.id"), nullable=False)
    status = Column(String(20), default="AVAILABLE")
    current_assignment_id = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    unit = relationship("Unit", back_populates="personnel")
    qualifications = relationship("PersonnelQualification", back_populates="personnel")

class Qualification(Base):
    __tablename__ = "qualifications"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
    description = Column(Text)
    personnel = relationship("PersonnelQualification", back_populates="qualification")

class PersonnelQualification(Base):
    __tablename__ = "personnel_qualifications"
    personnel_id = Column(Integer, ForeignKey("personnel.id"), primary_key=True)
    qualification_id = Column(Integer, ForeignKey("qualifications.id"), primary_key=True)
    achieved_date = Column(Date, nullable=False)
    expiry_date = Column(Date)
    personnel = relationship("Personnel", back_populates="qualifications")
    qualification = relationship("Qualification", back_populates="personnel")

class Equipment(Base):
    __tablename__ = "equipment"
    id = Column(Integer, primary_key=True, index=True)
    designation = Column(String(20), unique=True, nullable=False)
    type = Column(String(50), nullable=False)
    unit_id = Column(Integer, ForeignKey("units.id"), nullable=False)
    status = Column(String(20), default="AVAILABLE")
    current_assignment_id = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    unit = relationship("Unit", back_populates="equipment")

class Mission(Base):
    __tablename__ = "missions"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    unit_id = Column(Integer, ForeignKey("units.id"), nullable=False)
    mission_date = Column(Date, nullable=False)
    status = Column(String(20), default="PLANNED")
    readiness_score = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    unit = relationship("Unit", back_populates="missions")
    requirements = relationship("MissionRequirement", back_populates="mission")
    assignments = relationship("MissionAssignment", back_populates="mission")

class MissionRequirement(Base):
    __tablename__ = "mission_requirements"
    id = Column(Integer, primary_key=True, index=True)
    mission_id = Column(Integer, ForeignKey("missions.id"), nullable=False)
    requirement_type = Column(String(20), nullable=False)
    required_value = Column(String(100), nullable=False)
    required_quantity = Column(Integer, nullable=False)
    description = Column(Text)
    mission = relationship("Mission", back_populates="requirements")

class MissionAssignment(Base):
    __tablename__ = "mission_assignments"
    id = Column(Integer, primary_key=True, index=True)
    mission_id = Column(Integer, ForeignKey("missions.id"), nullable=False)
    assignable_type = Column(String(20), nullable=False)
    assignable_id = Column(Integer, nullable=False)
    role = Column(String(50))
    assigned_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(20), default="ASSIGNED")
    mission = relationship("Mission", back_populates="assignments")

class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String(50), nullable=False)
    entity_type = Column(String(20), nullable=False)
    entity_id = Column(Integer, nullable=False)
    previous_status = Column(String(20))
    new_status = Column(String(20))
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

# Pydantic models
class UnitResponse(BaseModel):
    id: int
    name: str
    type: str
    parent_unit_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True

class PersonnelResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    rank: str
    unit_id: int
    status: str
    current_assignment_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True

class EquipmentResponse(BaseModel):
    id: int
    designation: str
    type: str
    unit_id: int
    status: str
    current_assignment_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True

class MissionRequirementResponse(BaseModel):
    id: int
    mission_id: int
    requirement_type: str
    required_value: str
    required_quantity: int
    description: Optional[str] = None

    class Config:
        from_attributes = True

class MissionAssignmentResponse(BaseModel):
    id: int
    mission_id: int
    assignable_type: str
    assignable_id: int
    role: Optional[str] = None
    assigned_at: datetime
    status: str

    class Config:
        from_attributes = True

class MissionResponse(BaseModel):
    id: int
    name: str
    unit_id: int
    mission_date: date
    status: str
    readiness_score: int
    created_at: datetime
    requirements: List[MissionRequirementResponse] = []
    assignments: List[MissionAssignmentResponse] = []

    class Config:
        from_attributes = True

class ReadinessCheck(BaseModel):
    mission_id: int
    ready: bool
    score: int
    issues: List[str]

class AssignmentRequest(BaseModel):
    mission_id: int
    personnel_assignments: List[dict]
    equipment_assignments: List[dict]

class EventResponse(BaseModel):
    id: int
    event_type: str
    entity_type: str
    entity_id: int
    previous_status: Optional[str] = None
    new_status: Optional[str] = None
    description: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

# FastAPI app
app = FastAPI(title="Unit Readiness Operations API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"]
)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Health check
@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "operations-api"}

# Unit endpoints
@app.get("/units", response_model=List[UnitResponse])
def get_units(db: Session = Depends(get_db)):
    return db.query(Unit).all()

@app.get("/units/{unit_id}", response_model=UnitResponse)
def get_unit(unit_id: int, db: Session = Depends(get_db)):
    unit = db.query(Unit).filter(Unit.id == unit_id).first()
    if not unit:
        raise HTTPException(status_code=404, detail="Unit not found")
    return unit

# Personnel endpoints
@app.get("/personnel", response_model=List[PersonnelResponse])
def get_personnel(unit_id: Optional[int] = None, status: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Personnel)
    if unit_id:
        query = query.filter(Personnel.unit_id == unit_id)
    if status:
        query = query.filter(Personnel.status == status)
    return query.all()

@app.get("/personnel/{personnel_id}", response_model=PersonnelResponse)
def get_personnel_by_id(personnel_id: int, db: Session = Depends(get_db)):
    personnel = db.query(Personnel).filter(Personnel.id == personnel_id).first()
    if not personnel:
        raise HTTPException(status_code=404, detail="Personnel not found")
    return personnel

@app.put("/personnel/{personnel_id}/status")
def update_personnel_status(personnel_id: int, status: str, db: Session = Depends(get_db)):
    personnel = db.query(Personnel).filter(Personnel.id == personnel_id).first()
    if not personnel:
        raise HTTPException(status_code=404, detail="Personnel not found")
    
    old_status = personnel.status
    personnel.status = status
    db.commit()
    
    # Create event
    event = Event(
        event_type="STATUS_CHANGE",
        entity_type="PERSONNEL",
        entity_id=personnel_id,
        previous_status=old_status,
        new_status=status,
        description=f"Personnel {personnel.first_name} {personnel.last_name} status changed from {old_status} to {status}"
    )
    db.add(event)
    db.commit()
    
    # Recalculate affected missions
    recalculate_mission_readiness(db, personnel.unit_id)
    
    return {"message": "Status updated successfully", "old_status": old_status, "new_status": status}

# Equipment endpoints
@app.get("/equipment", response_model=List[EquipmentResponse])
def get_equipment(unit_id: Optional[int] = None, status: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Equipment)
    if unit_id:
        query = query.filter(Equipment.unit_id == unit_id)
    if status:
        query = query.filter(Equipment.status == status)
    return query.all()

@app.get("/equipment/{equipment_id}", response_model=EquipmentResponse)
def get_equipment_by_id(equipment_id: int, db: Session = Depends(get_db)):
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if not equipment:
        raise HTTPException(status_code=404, detail="Equipment not found")
    return equipment

@app.put("/equipment/{equipment_id}/status")
def update_equipment_status(equipment_id: int, status: str, db: Session = Depends(get_db)):
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if not equipment:
        raise HTTPException(status_code=404, detail="Equipment not found")
    
    old_status = equipment.status
    equipment.status = status
    db.commit()
    
    # Create event
    event = Event(
        event_type="STATUS_CHANGE",
        entity_type="EQUIPMENT",
        entity_id=equipment_id,
        previous_status=old_status,
        new_status=status,
        description=f"Equipment {equipment.designation} status changed from {old_status} to {status}"
    )
    db.add(event)
    db.commit()
    
    # Recalculate affected missions
    recalculate_mission_readiness(db, equipment.unit_id)
    
    return {"message": "Status updated successfully", "old_status": old_status, "new_status": status}

# Mission endpoints
@app.get("/missions", response_model=List[MissionResponse])
def get_missions(unit_id: Optional[int] = None, status: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Mission)
    if unit_id:
        query = query.filter(Mission.unit_id == unit_id)
    if status:
        query = query.filter(Mission.status == status)
    return query.all()

@app.get("/missions/{mission_id}", response_model=MissionResponse)
def get_mission(mission_id: int, db: Session = Depends(get_db)):
    mission = db.query(Mission).filter(Mission.id == mission_id).first()
    if not mission:
        raise HTTPException(status_code=404, detail="Mission not found")
    return mission

@app.post("/missions")
def create_mission(name: str, unit_id: int, mission_date: date, db: Session = Depends(get_db)):
    mission = Mission(name=name, unit_id=unit_id, mission_date=mission_date)
    db.add(mission)
    db.commit()
    db.refresh(mission)
    return mission

@app.post("/missions/{mission_id}/requirements")
def add_mission_requirement(mission_id: int, requirement_type: str, required_value: str, 
                            required_quantity: int, description: str, db: Session = Depends(get_db)):
    mission = db.query(Mission).filter(Mission.id == mission_id).first()
    if not mission:
        raise HTTPException(status_code=404, detail="Mission not found")
    
    requirement = MissionRequirement(
        mission_id=mission_id,
        requirement_type=requirement_type,
        required_value=required_value,
        required_quantity=required_quantity,
        description=description
    )
    db.add(requirement)
    db.commit()
    db.refresh(requirement)
    return requirement

@app.get("/missions/{mission_id}/readiness", response_model=ReadinessCheck)
def check_mission_readiness(mission_id: int, db: Session = Depends(get_db)):
    mission = db.query(Mission).filter(Mission.id == mission_id).first()
    if not mission:
        raise HTTPException(status_code=404, detail="Mission not found")
    
    requirements = db.query(MissionRequirement).filter(MissionRequirement.mission_id == mission_id).all()
    issues = []
    score = 0
    total_requirements = len(requirements)
    
    if total_requirements == 0:
        return ReadinessCheck(mission_id=mission_id, ready=True, score=100, issues=[])
    
    for req in requirements:
        if req.requirement_type == "PERSONNEL":
            available = db.query(Personnel).filter(
                Personnel.unit_id == mission.unit_id,
                Personnel.status == "AVAILABLE"
            ).count()
            if available < req.required_quantity:
                issues.append(f"Insufficient personnel: {available} available, {req.required_quantity} required")
            else:
                score += 1
                
        elif req.requirement_type == "QUALIFICATION":
            qualified = db.query(Personnel).join(PersonnelQualification).join(Qualification).filter(
                Personnel.unit_id == mission.unit_id,
                Personnel.status == "AVAILABLE",
                Qualification.name == req.required_value
            ).count()
            if qualified < req.required_quantity:
                issues.append(f"Insufficient {req.required_value} qualified personnel: {qualified} available, {req.required_quantity} required")
            else:
                score += 1
                
        elif req.requirement_type == "EQUIPMENT":
            available = db.query(Equipment).filter(
                Equipment.unit_id == mission.unit_id,
                Equipment.status == "AVAILABLE",
                Equipment.type == req.required_value
            ).count()
            if available < req.required_quantity:
                issues.append(f"Insufficient {req.required_value}: {available} available, {req.required_quantity} required")
            else:
                score += 1
    
    readiness_score = int((score / total_requirements) * 100) if total_requirements > 0 else 0
    ready = readiness_score == 100
    
    # Update mission readiness
    mission.readiness_score = readiness_score
    mission.status = "READY" if ready else "NOT_READY"
    db.commit()
    
    return ReadinessCheck(mission_id=mission_id, ready=ready, score=readiness_score, issues=issues)

@app.post("/missions/{mission_id}/assignments")
def create_mission_assignment(mission_id: int, assignment: AssignmentRequest, db: Session = Depends(get_db)):
    mission = db.query(Mission).filter(Mission.id == mission_id).first()
    if not mission:
        raise HTTPException(status_code=404, detail="Mission not found")
    
    # Clear existing assignments
    db.query(MissionAssignment).filter(MissionAssignment.mission_id == mission_id).delete()
    
    # Add personnel assignments
    for personnel_assign in assignment.personnel_assignments:
        mission_assignment = MissionAssignment(
            mission_id=mission_id,
            assignable_type="PERSONNEL",
            assignable_id=personnel_assign["id"],
            role=personnel_assign.get("role"),
            status="ASSIGNED"
        )
        db.add(mission_assignment)
        
        # Update personnel assignment
        personnel = db.query(Personnel).filter(Personnel.id == personnel_assign["id"]).first()
        if personnel:
            personnel.current_assignment_id = mission_id
            personnel.status = "ASSIGNED"
    
    # Add equipment assignments
    for equipment_assign in assignment.equipment_assignments:
        mission_assignment = MissionAssignment(
            mission_id=mission_id,
            assignable_type="EQUIPMENT",
            assignable_id=equipment_assign["id"],
            role=equipment_assign.get("role"),
            status="ASSIGNED"
        )
        db.add(mission_assignment)
        
        # Update equipment assignment
        equipment = db.query(Equipment).filter(Equipment.id == equipment_assign["id"]).first()
        if equipment:
            equipment.current_assignment_id = mission_id
            equipment.status = "ASSIGNED"
    
    db.commit()
    
    # Recalculate readiness
    check_mission_readiness(mission_id, db)
    
    return {"message": "Assignments created successfully"}

# Events endpoints
@app.get("/events", response_model=List[EventResponse])
def get_events(limit: int = 50, db: Session = Depends(get_db)):
    return db.query(Event).order_by(Event.created_at.desc()).limit(limit).all()

@app.post("/events")
def create_event(event_type: str, entity_type: str, entity_id: int, 
                previous_status: Optional[str] = None, new_status: Optional[str] = None,
                description: Optional[str] = None, db: Session = Depends(get_db)):
    event = Event(
        event_type=event_type,
        entity_type=entity_type,
        entity_id=entity_id,
        previous_status=previous_status,
        new_status=new_status,
        description=description
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event

# Optimization Engine integration
@app.post("/missions/{mission_id}/optimize")
async def optimize_mission(mission_id: int, db: Session = Depends(get_db)):
    """Call the optimization engine to generate mission assignments"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"http://optimization-engine:8001/optimize/{mission_id}",
                timeout=30.0
            )
            if response.status_code == 200:
                return response.json()
            else:
                raise HTTPException(status_code=500, detail="Optimization service unavailable")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Optimization failed: {str(e)}")

# Helper function to recalculate mission readiness
def recalculate_mission_readiness(db: Session, unit_id: int):
    missions = db.query(Mission).filter(Mission.unit_id == unit_id).all()
    for mission in missions:
        try:
            check_mission_readiness(mission.id, db)
        except Exception:
            pass

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
