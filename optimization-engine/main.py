from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey, Text, text, Date
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship
from datetime import datetime, date
from typing import List, Dict, Optional
from pydantic import BaseModel
import httpx
import os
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

# Models (simplified for optimization engine)
class Mission(Base):
    __tablename__ = "missions"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    unit_id = Column(Integer, ForeignKey("units.id"), nullable=False)
    mission_date = Column(Date, nullable=False)
    status = Column(String(20), default="PLANNED")
    readiness_score = Column(Integer, default=0)

class MissionRequirement(Base):
    __tablename__ = "mission_requirements"
    id = Column(Integer, primary_key=True, index=True)
    mission_id = Column(Integer, ForeignKey("missions.id"), nullable=False)
    requirement_type = Column(String(20), nullable=False)
    required_value = Column(String(100), nullable=False)
    required_quantity = Column(Integer, nullable=False)
    description = Column(Text)

class Personnel(Base):
    __tablename__ = "personnel"
    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    rank = Column(String(20), nullable=False)
    unit_id = Column(Integer, ForeignKey("units.id"), nullable=False)
    status = Column(String(20), default="AVAILABLE")
    current_assignment_id = Column(Integer)

class Qualification(Base):
    __tablename__ = "qualifications"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)

class PersonnelQualification(Base):
    __tablename__ = "personnel_qualifications"
    personnel_id = Column(Integer, ForeignKey("personnel.id"), primary_key=True)
    qualification_id = Column(Integer, ForeignKey("qualifications.id"), primary_key=True)
    achieved_date = Column(Date, nullable=False)

class Equipment(Base):
    __tablename__ = "equipment"
    id = Column(Integer, primary_key=True, index=True)
    designation = Column(String(20), unique=True, nullable=False)
    type = Column(String(50), nullable=False)
    unit_id = Column(Integer, ForeignKey("units.id"), nullable=False)
    status = Column(String(20), default="AVAILABLE")
    current_assignment_id = Column(Integer)

# FastAPI app
app = FastAPI(title="Mission Optimization Engine", version="1.0.0")

# CORS middleware
from fastapi.middleware.cors import CORSMiddleware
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
    return {"status": "healthy", "service": "optimization-engine"}

class OptimizationResult(BaseModel):
    mission_id: int
    mission_name: str
    readiness_percentage: int
    constraints_satisfied: int
    total_constraints: int
    personnel_assignments: List[Dict]
    equipment_assignments: List[Dict]
    unmet_requirements: List[str]
    recommendations: List[str]

@app.post("/optimize/{mission_id}")
async def optimize_mission(mission_id: int, db: Session = Depends(get_db)):
    """
    Generate optimal assignment for a mission based on requirements and available resources.
    This is where the actual optimization logic happens.
    """
    # Get mission details
    mission = db.query(Mission).filter(Mission.id == mission_id).first()
    if not mission:
        raise HTTPException(status_code=404, detail="Mission not found")
    
    # Get mission requirements
    requirements = db.query(MissionRequirement).filter(MissionRequirement.mission_id == mission_id).all()
    
    # Initialize result
    result = {
        "mission_id": mission_id,
        "mission_name": mission.name,
        "readiness_percentage": 0,
        "constraints_satisfied": 0,
        "total_constraints": len(requirements),
        "personnel_assignments": [],
        "equipment_assignments": [],
        "unmet_requirements": [],
        "recommendations": []
    }
    
    # Track assigned resources to avoid double-assignment
    assigned_personnel = set()
    assigned_equipment = set()
    
    # Process each requirement
    for req in requirements:
        if req.requirement_type == "PERSONNEL":
            # Get available personnel
            available = db.query(Personnel).filter(
                Personnel.unit_id == mission.unit_id,
                Personnel.status == "AVAILABLE",
                Personnel.id.notin_(assigned_personnel) if assigned_personnel else True
            ).limit(req.required_quantity).all()
            
            if len(available) >= req.required_quantity:
                # Assign personnel
                for person in available:
                    result["personnel_assignments"].append({
                        "id": person.id,
                        "name": f"{person.first_name} {person.last_name}",
                        "rank": person.rank,
                        "role": "Team Member"
                    })
                    assigned_personnel.add(person.id)
                result["constraints_satisfied"] += 1
            else:
                result["unmet_requirements"].append(
                    f"Personnel: {len(available)} available, {req.required_quantity} required"
                )
                result["recommendations"].append(
                    f"Request {req.required_quantity - len(available)} additional personnel from battalion reserve"
                )
                
        elif req.requirement_type == "QUALIFICATION":
            # Get personnel with specific qualification
            qualified = db.query(Personnel).join(PersonnelQualification).join(Qualification).filter(
                Personnel.unit_id == mission.unit_id,
                Personnel.status == "AVAILABLE",
                Qualification.name == req.required_value,
                Personnel.id.notin_(assigned_personnel) if assigned_personnel else True
            ).limit(req.required_quantity).all()
            
            if len(qualified) >= req.required_quantity:
                # Assign qualified personnel
                for person in qualified:
                    result["personnel_assignments"].append({
                        "id": person.id,
                        "name": f"{person.first_name} {person.last_name}",
                        "rank": person.rank,
                        "role": req.required_value
                    })
                    assigned_personnel.add(person.id)
                result["constraints_satisfied"] += 1
            else:
                result["unmet_requirements"].append(
                    f"{req.required_value} qualified: {len(qualified)} available, {req.required_quantity} required"
                )
                result["recommendations"].append(
                    f"Request {req.required_value} qualified personnel from adjacent units"
                )
                
        elif req.requirement_type == "EQUIPMENT":
            # Get available equipment of required type
            available = db.query(Equipment).filter(
                Equipment.unit_id == mission.unit_id,
                Equipment.status == "AVAILABLE",
                Equipment.type == req.required_value,
                Equipment.id.notin_(assigned_equipment) if assigned_equipment else True
            ).limit(req.required_quantity).all()
            
            if len(available) >= req.required_quantity:
                # Assign equipment
                for equip in available:
                    result["equipment_assignments"].append({
                        "id": equip.id,
                        "designation": equip.designation,
                        "type": equip.type,
                        "role": "Mission Asset"
                    })
                    assigned_equipment.add(equip.id)
                result["constraints_satisfied"] += 1
            else:
                result["unmet_requirements"].append(
                    f"{req.required_value}: {len(available)} available, {req.required_quantity} required"
                )
                # Check if equipment is available in other units
                other_unit_available = db.query(Equipment).filter(
                    Equipment.unit_id != mission.unit_id,
                    Equipment.status == "AVAILABLE",
                    Equipment.type == req.required_value
                ).first()
                
                if other_unit_available:
                    result["recommendations"].append(
                        f"Reassign {other_unit_available.designation} from {other_unit_available.unit_id} to {mission.unit_id}"
                    )
                else:
                    result["recommendations"].append(
                        f"Request {req.required_value} from battalion maintenance pool"
                    )
    
    # Calculate readiness percentage
    if result["total_constraints"] > 0:
        result["readiness_percentage"] = int(
            (result["constraints_satisfied"] / result["total_constraints"]) * 100
        )
    
    # Generate additional recommendations if readiness is low
    if result["readiness_percentage"] < 100:
        if result["readiness_percentage"] >= 75:
            result["recommendations"].append(
                "Mission is mission-capable with minor risks. Consider proceeding with current resources."
            )
        elif result["readiness_percentage"] >= 50:
            result["recommendations"].append(
                "Mission requires additional resources. Recommend re-prioritizing or requesting reinforcements."
            )
        else:
            result["recommendations"].append(
                "Mission not feasible with current resources. Recommend postponing or significant reinforcement."
            )
    
    return result

@app.post("/optimize/{mission_id}/apply")
async def apply_optimization(mission_id: int, db: Session = Depends(get_db)):
    """
    Apply the optimization by creating actual mission assignments
    """
    # First get the optimization result
    optimization = await optimize_mission(mission_id, db)
    
    try:
        # Apply assignments via operations API
        async with httpx.AsyncClient() as client:
            assignment_data = {
                "mission_id": mission_id,
                "personnel_assignments": [{"id": p["id"], "role": p["role"]} for p in optimization["personnel_assignments"]],
                "equipment_assignments": [{"id": e["id"], "role": e["role"]} for e in optimization["equipment_assignments"]]
            }
            
            response = await client.post(
                f"http://operations-api:8000/missions/{mission_id}/assignments",
                json=assignment_data,
                timeout=30.0
            )
            
            if response.status_code == 200:
                return {
                    "message": "Optimization applied successfully",
                    "optimization_result": optimization
                }
            else:
                raise HTTPException(status_code=500, detail="Failed to apply assignments")
                
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to apply optimization: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
