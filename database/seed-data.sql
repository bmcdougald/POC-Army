-- Sample Army Data for Unit Readiness Operations Center

-- Insert Units
INSERT INTO units (name, type) VALUES 
('1st Battalion', 'BATTALION'),
('1st Platoon', 'PLATOON'),
('2nd Platoon', 'PLATOON'),
('3rd Platoon', 'PLATOON');

UPDATE units SET parent_unit_id = 1 WHERE id IN (2, 3, 4);

-- Insert Qualifications
INSERT INTO qualifications (name, description) VALUES
('Driver', 'Qualified to operate military vehicles'),
('Medic', 'Combat medic certification'),
('Communications', 'Radio and communications specialist'),
('Security', 'Security and force protection'),
('Logistics', 'Supply chain and logistics management'),
('Leadership', 'Leadership and command certification');

-- Insert Personnel (1st Platoon)
INSERT INTO personnel (first_name, last_name, rank, unit_id, status) VALUES
('John', 'Smith', 'SGT', 2, 'AVAILABLE'),
('Michael', 'Jones', 'CPL', 2, 'AVAILABLE'),
('David', 'Davis', 'SGT', 2, 'AVAILABLE'),
('Robert', 'Wilson', 'SPC', 2, 'AVAILABLE'),
('James', 'Brown', 'PFC', 2, 'AVAILABLE'),
('William', 'Taylor', 'CPL', 2, 'AVAILABLE'),
('Richard', 'Anderson', 'SGT', 2, 'AVAILABLE'),
('Thomas', 'Thomas', 'SPC', 2, 'AVAILABLE'),
('Charles', 'Jackson', 'PFC', 2, 'AVAILABLE'),
('Daniel', 'White', 'CPL', 2, 'AVAILABLE'),
('Matthew', 'Harris', 'SGT', 2, 'AVAILABLE'),
('Anthony', 'Martin', 'SPC', 2, 'AVAILABLE'),
('Mark', 'Thompson', 'PFC', 2, 'AVAILABLE'),
('Paul', 'Garcia', 'CPL', 2, 'AVAILABLE'),
('Steven', 'Martinez', 'SPC', 2, 'AVAILABLE'),
('Andrew', 'Robinson', 'PFC', 2, 'AVAILABLE');

-- Insert Personnel (2nd Platoon)
INSERT INTO personnel (first_name, last_name, rank, unit_id, status) VALUES
('Kevin', 'Clark', 'SGT', 3, 'AVAILABLE'),
('Brian', 'Rodriguez', 'CPL', 3, 'AVAILABLE'),
('George', 'Lewis', 'SPC', 3, 'AVAILABLE'),
('Edward', 'Lee', 'PFC', 3, 'AVAILABLE'),
('Ronald', 'Walker', 'CPL', 3, 'AVAILABLE'),
('Timothy', 'Hall', 'SGT', 3, 'AVAILABLE'),
('Jason', 'Allen', 'SPC', 3, 'AVAILABLE'),
('Jeffrey', 'Young', 'PFC', 3, 'AVAILABLE'),
('Ryan', 'King', 'CPL', 3, 'AVAILABLE'),
('Jacob', 'Wright', 'SPC', 3, 'AVAILABLE'),
('Gary', 'Scott', 'PFC', 3, 'AVAILABLE'),
('Nicholas', 'Torres', 'CPL', 3, 'AVAILABLE'),
('Eric', 'Nguyen', 'SPC', 3, 'AVAILABLE'),
('Jonathan', 'Hill', 'PFC', 3, 'AVAILABLE'),
('Stephen', 'Flores', 'CPL', 3, 'AVAILABLE'),
('Larry', 'Green', 'SPC', 3, 'AVAILABLE');

-- Insert Personnel (3rd Platoon)
INSERT INTO personnel (first_name, last_name, rank, unit_id, status) VALUES
('Justin', 'Adams', 'SGT', 4, 'AVAILABLE'),
('Scott', 'Nelson', 'CPL', 4, 'AVAILABLE'),
('Brandon', 'Mitchell', 'SPC', 4, 'AVAILABLE'),
('Benjamin', 'Moore', 'PFC', 4, 'AVAILABLE'),
('Samuel', 'Taylor', 'CPL', 4, 'AVAILABLE'),
('Raymond', 'Anderson', 'SGT', 4, 'AVAILABLE'),
('Gregory', 'Thomas', 'SPC', 4, 'AVAILABLE'),
('Frank', 'Jackson', 'PFC', 4, 'AVAILABLE'),
('Alexander', 'White', 'CPL', 4, 'AVAILABLE'),
('Patrick', 'Harris', 'SPC', 4, 'AVAILABLE'),
('Jack', 'Martin', 'PFC', 4, 'AVAILABLE'),
('Dennis', 'Thompson', 'CPL', 4, 'AVAILABLE'),
('Jerry', 'Garcia', 'SPC', 4, 'AVAILABLE'),
('Tyler', 'Martinez', 'PFC', 4, 'AVAILABLE'),
('Aaron', 'Robinson', 'CPL', 4, 'AVAILABLE'),
('Jose', 'Clark', 'SPC', 4, 'AVAILABLE');

-- Assign qualifications to personnel
-- Driver qualifications
INSERT INTO personnel_qualifications (personnel_id, qualification_id, achieved_date) VALUES
(1, 1, '2023-01-15'), (3, 1, '2023-02-20'), (5, 1, '2023-03-10'), (7, 1, '2023-04-05'),
(17, 1, '2023-01-20'), (19, 1, '2023-02-25'), (21, 1, '2023-03-15'), (23, 1, '2023-04-10'),
(33, 1, '2023-01-25'), (35, 1, '2023-03-05'), (37, 1, '2023-04-01'), (39, 1, '2023-05-12');

-- Medic qualifications
INSERT INTO personnel_qualifications (personnel_id, qualification_id, achieved_date) VALUES
(2, 2, '2023-01-10'), (4, 2, '2023-02-15'), (6, 2, '2023-03-20'), (8, 2, '2023-04-25'),
(18, 2, '2023-01-12'), (20, 2, '2023-02-18'), (22, 2, '2023-03-22'), (24, 2, '2023-04-28'),
(34, 2, '2023-01-14'), (36, 2, '2023-03-12'), (38, 2, '2023-04-08'), (40, 2, '2023-05-15');

-- Communications qualifications
INSERT INTO personnel_qualifications (personnel_id, qualification_id, achieved_date) VALUES
(9, 3, '2023-01-20'), (10, 3, '2023-02-10'), (11, 3, '2023-03-15'), (12, 3, '2023-04-20'),
(25, 3, '2023-01-22'), (26, 3, '2023-02-12'), (27, 3, '2023-03-17'), (28, 3, '2023-04-22'),
(41, 3, '2023-01-24'), (42, 3, '2023-03-19'), (43, 3, '2023-04-14'), (44, 3, '2023-05-10');

-- Security qualifications
INSERT INTO personnel_qualifications (personnel_id, qualification_id, achieved_date) VALUES
(13, 4, '2023-01-25'), (14, 4, '2023-02-05'), (15, 4, '2023-03-10'), (16, 4, '2023-04-15'),
(29, 4, '2023-01-27'), (30, 4, '2023-02-07'), (31, 4, '2023-03-12'), (32, 4, '2023-04-17'),
(45, 4, '2023-01-29'), (46, 4, '2023-03-14'), (47, 4, '2023-04-09'), (48, 4, '2023-05-12');

-- Insert Equipment
INSERT INTO equipment (designation, type, unit_id, status) VALUES
-- 1st Platoon vehicles
('VEHICLE-101', 'JLTV', 2, 'AVAILABLE'),
('VEHICLE-102', 'JLTV', 2, 'MAINTENANCE'),
('VEHICLE-103', 'JLTV', 2, 'AVAILABLE'),
('VEHICLE-104', 'Truck', 2, 'AVAILABLE'),
('VEHICLE-105', 'JLTV', 2, 'AVAILABLE'),
-- 2nd Platoon vehicles
('VEHICLE-201', 'JLTV', 3, 'AVAILABLE'),
('VEHICLE-202', 'JLTV', 3, 'AVAILABLE'),
('VEHICLE-203', 'Truck', 3, 'MAINTENANCE'),
('VEHICLE-204', 'JLTV', 3, 'AVAILABLE'),
('VEHICLE-205', 'JLTV', 3, 'AVAILABLE'),
-- 3rd Platoon vehicles
('VEHICLE-301', 'JLTV', 4, 'AVAILABLE'),
('VEHICLE-302', 'JLTV', 4, 'AVAILABLE'),
('VEHICLE-303', 'Truck', 4, 'AVAILABLE'),
('VEHICLE-304', 'JLTV', 4, 'MAINTENANCE'),
('VEHICLE-305', 'JLTV', 4, 'AVAILABLE');

-- Insert sample missions
INSERT INTO missions (name, unit_id, mission_date, status) VALUES
('Convoy Support', 2, '2026-08-18', 'PLANNED'),
('Security Detail', 3, '2026-08-19', 'PLANNED'),
('Logistics Run', 2, '2026-08-20', 'PLANNED'),
('Training Exercise', 4, '2026-08-21', 'PLANNED'),
('Reconnaissance Mission', 3, '2026-08-22', 'PLANNED');

-- Insert mission requirements
-- Convoy Support requirements
INSERT INTO mission_requirements (mission_id, requirement_type, required_value, required_quantity, description) VALUES
(1, 'PERSONNEL', 'PERSONNEL', 8, 'Total personnel required'),
(1, 'QUALIFICATION', 'Driver', 2, 'Qualified drivers required'),
(1, 'QUALIFICATION', 'Medic', 1, 'Medic required'),
(1, 'EQUIPMENT', 'JLTV', 3, 'JLTV vehicles required');

-- Security Detail requirements
INSERT INTO mission_requirements (mission_id, requirement_type, required_value, required_quantity, description) VALUES
(2, 'PERSONNEL', 'PERSONNEL', 6, 'Total personnel required'),
(2, 'QUALIFICATION', 'Security', 3, 'Security qualified personnel required'),
(2, 'QUALIFICATION', 'Communications', 1, 'Communications specialist required'),
(2, 'EQUIPMENT', 'JLTV', 2, 'JLTV vehicles required');

-- Logistics Run requirements
INSERT INTO mission_requirements (mission_id, requirement_type, required_value, required_quantity, description) VALUES
(3, 'PERSONNEL', 'PERSONNEL', 8, 'Total personnel required'),
(3, 'QUALIFICATION', 'Driver', 2, 'Qualified drivers required'),
(3, 'QUALIFICATION', 'Logistics', 1, 'Logistics specialist required'),
(3, 'EQUIPMENT', 'Truck', 2, 'Truck vehicles required'),
(3, 'EQUIPMENT', 'JLTV', 1, 'JLTV escort vehicle required');

-- Training Exercise requirements
INSERT INTO mission_requirements (mission_id, requirement_type, required_value, required_quantity, description) VALUES
(4, 'PERSONNEL', 'PERSONNEL', 12, 'Total personnel required'),
(4, 'QUALIFICATION', 'Leadership', 2, 'Leadership qualified personnel required'),
(4, 'EQUIPMENT', 'JLTV', 4, 'JLTV vehicles required');

-- Reconnaissance Mission requirements
INSERT INTO mission_requirements (mission_id, requirement_type, required_value, required_quantity, description) VALUES
(5, 'PERSONNEL', 'PERSONNEL', 4, 'Total personnel required'),
(5, 'QUALIFICATION', 'Driver', 2, 'Qualified drivers required'),
(5, 'QUALIFICATION', 'Communications', 1, 'Communications specialist required'),
(5, 'EQUIPMENT', 'JLTV', 2, 'JLTV vehicles required');
