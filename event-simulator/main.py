from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey, Text, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime, timedelta
from typing import Optional
from pydantic import BaseModel
import random
import httpx
import os
import time
import threading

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

class Personnel(Base):
    __tablename__ = "personnel"
    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    rank = Column(String(20), nullable=False)
    unit_id = Column(Integer, ForeignKey("units.id"), nullable=False)
    status = Column(String(20), default="AVAILABLE")

class Equipment(Base):
    __tablename__ = "equipment"
    id = Column(Integer, primary_key=True, index=True)
    designation = Column(String(20), unique=True, nullable=False)
    type = Column(String(50), nullable=False)
    unit_id = Column(Integer, ForeignKey("units.id"), nullable=False)
    status = Column(String(20), default="AVAILABLE")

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

# FastAPI app
app = FastAPI(title="Event Simulator", version="1.0.0")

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
    return {"status": "healthy", "service": "event-simulator"}

# Event types and their probabilities
EVENT_TYPES = [
    {
        "type": "VEHICLE_FAILURE",
        "entity_type": "EQUIPMENT",
        "probability": 0.3,
        "status_change": {"from": "AVAILABLE", "to": "MAINTENANCE"},
        "description_template": "Vehicle {designation} reported mechanical failure"
    },
    {
        "type": "VEHICLE_REPAIRED",
        "entity_type": "EQUIPMENT",
        "probability": 0.2,
        "status_change": {"from": "MAINTENANCE", "to": "AVAILABLE"},
        "description_template": "Vehicle {designation} repaired and returned to service"
    },
    {
        "type": "PERSONNEL_UNAVAILABLE",
        "entity_type": "PERSONNEL",
        "probability": 0.25,
        "status_change": {"from": "AVAILABLE", "to": "UNAVAILABLE"},
        "description_template": "{rank} {last_name} reported unavailable due to illness"
    },
    {
        "type": "PERSONNEL_AVAILABLE",
        "entity_type": "PERSONNEL",
        "probability": 0.15,
        "status_change": {"from": "UNAVAILABLE", "to": "AVAILABLE"},
        "description_template": "{rank} {last_name} returned to duty"
    },
    {
        "type": "EQUIPMENT_INSPECTION",
        "entity_type": "EQUIPMENT",
        "probability": 0.1,
        "status_change": None,
        "description_template": "Vehicle {designation} completed scheduled inspection"
    }
]

def generate_random_event(db: Session):
    """Generate a random operational event"""
    # Select event type based on probability
    event_config = random.choices(EVENT_TYPES, weights=[e["probability"] for e in EVENT_TYPES])[0]
    
    # Get random entity based on type
    if event_config["entity_type"] == "EQUIPMENT":
        # Try to find entity with required status first, fall back to any entity if not found
        if event_config["status_change"]:
            entity = db.query(Equipment).filter(
                Equipment.status == event_config["status_change"]["from"]
            ).first()
            if not entity:
                # Fall back to any equipment if no match found
                entity = db.query(Equipment).order_by(Equipment.id).offset(
                    random.randint(0, max(0, db.query(Equipment).count() - 1))
                ).first()
        else:
            entity = db.query(Equipment).order_by(Equipment.id).offset(
                random.randint(0, max(0, db.query(Equipment).count() - 1))
            ).first()
        
        if not entity:
            return None
            
        entity_name = entity.designation
        description = event_config["description_template"].format(designation=entity.designation)
        
    elif event_config["entity_type"] == "PERSONNEL":
        # Try to find entity with required status first, fall back to any entity if not found
        if event_config["status_change"]:
            entity = db.query(Personnel).filter(
                Personnel.status == event_config["status_change"]["from"]
            ).first()
            if not entity:
                # Fall back to any personnel if no match found
                entity = db.query(Personnel).order_by(Personnel.id).offset(
                    random.randint(0, max(0, db.query(Personnel).count() - 1))
                ).first()
        else:
            entity = db.query(Personnel).order_by(Personnel.id).offset(
                random.randint(0, max(0, db.query(Personnel).count() - 1))
            ).first()
        
        if not entity:
            return None
            
        entity_name = f"{entity.rank} {entity.last_name}"
        description = event_config["description_template"].format(rank=entity.rank, last_name=entity.last_name)
    
    # Create event
    previous_status = entity.status
    new_status = event_config["status_change"]["to"] if event_config["status_change"] else entity.status
    
    event = Event(
        event_type=event_config["type"],
        entity_type=event_config["entity_type"],
        entity_id=entity.id,
        previous_status=previous_status,
        new_status=new_status,
        description=description
    )
    db.add(event)
    
    # Update entity status if applicable
    if event_config["status_change"]:
        entity.status = event_config["status_change"]["to"]
    
    db.commit()
    db.refresh(event)
    
    return event

def notify_operations_api(event: dict):
    """Notify operations API about the event"""
    try:
        # Update entity status via operations API
        if event["entity_type"] == "EQUIPMENT":
            httpx.post(
                f"http://operations-api:8000/equipment/{event['entity_id']}/status",
                params={"status": event["new_status"]},
                timeout=5.0
            )
        elif event["entity_type"] == "PERSONNEL":
            httpx.post(
                f"http://operations-api:8000/personnel/{event['entity_id']}/status",
                params={"status": event["new_status"]},
                timeout=5.0
            )
    except Exception as e:
        print(f"Failed to notify operations API: {e}")

@app.post("/events/generate")
def generate_event(db: Session = Depends(get_db)):
    """Manually generate a single random event"""
    event = generate_random_event(db)
    if not event:
        raise HTTPException(status_code=400, detail="Could not generate event - no eligible entities")
    
    # Notify operations API
    notify_operations_api({
        "entity_type": event.entity_type,
        "entity_id": event.entity_id,
        "new_status": event.new_status
    })
    
    return {
        "message": "Event generated and processed",
        "event": {
            "id": event.id,
            "type": event.event_type,
            "entity_type": event.entity_type,
            "entity_id": event.entity_id,
            "description": event.description,
            "previous_status": event.previous_status,
            "new_status": event.new_status
        }
    }

@app.post("/events/simulate/{event_type}")
def simulate_specific_event(event_type: str, entity_id: int, db: Session = Depends(get_db)):
    """Simulate a specific event type on a specific entity"""
    # Map event types to status changes
    event_mapping = {
        "VEHICLE_FAILURE": {"entity_type": "EQUIPMENT", "from": "AVAILABLE", "to": "MAINTENANCE"},
        "VEHICLE_REPAIRED": {"entity_type": "EQUIPMENT", "from": "MAINTENANCE", "to": "AVAILABLE"},
        "PERSONNEL_UNAVAILABLE": {"entity_type": "PERSONNEL", "from": "AVAILABLE", "to": "UNAVAILABLE"},
        "PERSONNEL_AVAILABLE": {"entity_type": "PERSONNEL", "from": "UNAVAILABLE", "to": "AVAILABLE"}
    }
    
    if event_type not in event_mapping:
        raise HTTPException(status_code=400, detail="Invalid event type")
    
    mapping = event_mapping[event_type]
    
    # Get entity
    if mapping["entity_type"] == "EQUIPMENT":
        entity = db.query(Equipment).filter(Equipment.id == entity_id).first()
        if not entity:
            raise HTTPException(status_code=404, detail="Equipment not found")
        entity_name = entity.designation
        description = f"Vehicle {entity.designation} status changed to {mapping['to']}"
        
    elif mapping["entity_type"] == "PERSONNEL":
        entity = db.query(Personnel).filter(Personnel.id == entity_id).first()
        if not entity:
            raise HTTPException(status_code=404, detail="Personnel not found")
        entity_name = f"{entity.rank} {entity.last_name}"
        description = f"{entity.rank} {entity.last_name} status changed to {mapping['to']}"
    
    # Create event
    event = Event(
        event_type=event_type,
        entity_type=mapping["entity_type"],
        entity_id=entity_id,
        previous_status=entity.status,
        new_status=mapping["to"],
        description=description
    )
    db.add(event)
    
    # Update entity status
    entity.status = mapping["to"]
    db.commit()
    db.refresh(event)
    
    # Notify operations API
    notify_operations_api({
        "entity_type": event.entity_type,
        "entity_id": event.entity_id,
        "new_status": event.new_status
    })
    
    return {
        "message": f"Event {event_type} simulated successfully",
        "event": {
            "id": event.id,
            "type": event.event_type,
            "entity_type": event.entity_type,
            "entity_id": event.entity_id,
            "description": event.description,
            "previous_status": event.previous_status,
            "new_status": event.new_status
        }
    }

@app.post("/simulation/start")
def start_simulation(interval_minutes: int = 5, db: Session = Depends(get_db)):
    """Start automatic event generation simulation"""
    # This would typically run as a background process
    # For simplicity, we'll just return success
    return {
        "message": f"Simulation started with {interval_minutes} minute intervals",
        "note": "In production, this would run as a background scheduler"
    }

@app.get("/simulation/status")
def get_simulation_status():
    """Get current simulation status"""
    return {
        "status": "manual",
        "auto_simulation": False,
        "message": "Use /events/generate for manual event generation"
    }

# Background event generator (for demonstration)
def background_event_generator():
    """Continuously generate events in the background"""
    while True:
        try:
            db = SessionLocal()
            event = generate_random_event(db)
            if event:
                notify_operations_api({
                    "entity_type": event.entity_type,
                    "entity_id": event.entity_id,
                    "new_status": event.new_status
                })
                print(f"Generated event: {event.event_type} - {event.description}")
            db.close()
            time.sleep(30)  # Generate event every 30 seconds
        except Exception as e:
            print(f"Error in background generator: {e}")
            time.sleep(60)

# Start background thread
def start_background_thread():
    thread = threading.Thread(target=background_event_generator, daemon=True)
    thread.start()

# Uncomment to enable automatic background event generation
# start_background_thread()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
