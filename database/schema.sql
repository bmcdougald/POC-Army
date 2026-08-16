-- Unit Readiness Operations Center Database Schema

-- Units table
CREATE TABLE units (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    type VARCHAR(50) NOT NULL, -- platoon, company, battalion
    parent_unit_id INTEGER REFERENCES units(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Personnel table
CREATE TABLE personnel (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    rank VARCHAR(20) NOT NULL,
    unit_id INTEGER NOT NULL REFERENCES units(id),
    status VARCHAR(20) DEFAULT 'AVAILABLE', -- AVAILABLE, UNAVAILABLE, DEPLOYED
    current_assignment_id INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Qualifications table
CREATE TABLE qualifications (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE,
    description TEXT
);

-- Personnel qualifications junction table
CREATE TABLE personnel_qualifications (
    personnel_id INTEGER NOT NULL REFERENCES personnel(id),
    qualification_id INTEGER NOT NULL REFERENCES qualifications(id),
    achieved_date DATE NOT NULL,
    expiry_date DATE,
    PRIMARY KEY (personnel_id, qualification_id)
);

-- Equipment table
CREATE TABLE equipment (
    id SERIAL PRIMARY KEY,
    designation VARCHAR(20) NOT NULL UNIQUE, -- e.g., VEHICLE-101
    type VARCHAR(50) NOT NULL, -- JLTV, Truck, Weapon System
    unit_id INTEGER NOT NULL REFERENCES units(id),
    status VARCHAR(20) DEFAULT 'AVAILABLE', -- AVAILABLE, MAINTENANCE, DEPLOYED, UNAVAILABLE
    current_assignment_id INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Missions table
CREATE TABLE missions (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    unit_id INTEGER NOT NULL REFERENCES units(id),
    mission_date DATE NOT NULL,
    status VARCHAR(20) DEFAULT 'PLANNED', -- PLANNED, READY, NOT_READY, IN_PROGRESS, COMPLETED
    readiness_score INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Mission requirements table
CREATE TABLE mission_requirements (
    id SERIAL PRIMARY KEY,
    mission_id INTEGER NOT NULL REFERENCES missions(id),
    requirement_type VARCHAR(20) NOT NULL, -- PERSONNEL, EQUIPMENT, QUALIFICATION
    required_value VARCHAR(100) NOT NULL,
    required_quantity INTEGER NOT NULL,
    description TEXT
);

-- Mission assignments table
CREATE TABLE mission_assignments (
    id SERIAL PRIMARY KEY,
    mission_id INTEGER NOT NULL REFERENCES missions(id),
    assignable_type VARCHAR(20) NOT NULL, -- PERSONNEL, EQUIPMENT
    assignable_id INTEGER NOT NULL,
    role VARCHAR(50),
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'ASSIGNED' -- ASSIGNED, REASSIGNED, RELEASED
);

-- Events table (for event simulator)
CREATE TABLE events (
    id SERIAL PRIMARY KEY,
    event_type VARCHAR(50) NOT NULL, -- VEHICLE_FAILURE, PERSONNEL_UNAVAILABLE, etc.
    entity_type VARCHAR(20) NOT NULL, -- PERSONNEL, EQUIPMENT, MISSION
    entity_id INTEGER NOT NULL,
    previous_status VARCHAR(20),
    new_status VARCHAR(20),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_personnel_unit ON personnel(unit_id);
CREATE INDEX idx_personnel_status ON personnel(status);
CREATE INDEX idx_equipment_unit ON equipment(unit_id);
CREATE INDEX idx_equipment_status ON equipment(status);
CREATE INDEX idx_missions_unit ON missions(unit_id);
CREATE INDEX idx_missions_status ON missions(status);
CREATE INDEX idx_missions_date ON missions(mission_date);
CREATE INDEX idx_events_entity ON events(entity_type, entity_id);
CREATE INDEX idx_events_created ON events(created_at);
