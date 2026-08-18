const { useState, useEffect } = React;

function Header() {
  return (
    <div className="header">
      <div className="header-left">
        <div className="army-logo">
          <img src="/images/Army-logo.png" alt="US Army Logo" />
        </div>
        <div className="header-branding">
          <h1>Army Operational Capability Demo</h1>
          <div className="subtitle">
            Automated decision-making system for operational readiness
          </div>
        </div>
      </div>
      <div className="header-right">
        <a href="/" className="nav-link active">
          <i className="bi bi-gear"></i> Operational Demo
        </a>
        <a href="/dashboard.html" className="nav-link">
          <i className="bi bi-graph-up"></i> Dashboard Comparison
        </a>
      </div>
    </div>
  );
}

function CurrentStepIndicator({ demoStep, demoSteps }) {
  return (
    <div className="current-step-indicator">
      <div className="step-number">{demoStep}</div>
      <div className="step-label">{demoSteps[demoStep]?.title || "Ready"}</div>
    </div>
  );
}

function OperationalActions({ operationalActions }) {
  const actionsToShow = [...operationalActions].reverse();

  return (
    <div className="operational-actions">
      {actionsToShow.length === 0 ? (
        <div
          style={{
            padding: "1rem",
            textAlign: "center",
            color: "var(--text-medium-gray)",
            fontStyle: "italic",
          }}
        >
          Waiting for event to trigger operational response...
        </div>
      ) : (
        actionsToShow.map((action) => (
          <div
            key={action.id}
            className={`operational-action ${action.status}`}
          >
            <div className="operational-action-icon">
              {action.status === "completed" ? (
                <i className="bi bi-check"></i>
              ) : (
                <i className="bi bi-gear"></i>
              )}
            </div>
            <div className="operational-action-content">
              <div className="operational-action-title">{action.title}</div>
              <div className="operational-action-detail">{action.detail}</div>
              <div className="operational-action-reason">
                <i className="bi bi-lightbulb"></i> {action.reason}
              </div>
            </div>
          </div>
        ))
      )}
    </div>
  );
}

function MapPanel({
  mapMarkers,
  movementPath,
  selectedVehicle,
  setSelectedVehicle,
  vehiclePersonnel,
}) {
  return (
    <div className="map-panel">
      <h2>
        <i className="bi bi-map"></i> Geographic View
      </h2>
      <div className="map-container">
        <div className="map-grid"></div>
        {movementPath && (
          <svg
            className="movement-path"
            style={{
              position: "absolute",
              top: 0,
              left: 0,
              width: "100%",
              height: "100%",
            }}
          >
            <defs>
              <marker
                id="arrowhead"
                markerWidth="10"
                markerHeight="7"
                refX="9"
                refY="3.5"
                orient="auto"
              >
                <polygon points="0 0, 10 3.5, 0 7" fill="#d4af37" />
              </marker>
            </defs>
            <line
              x1={`${movementPath.from.x}%`}
              y1={`${movementPath.from.y}%`}
              x2={`${movementPath.to.x}%`}
              y2={`${movementPath.to.y}%`}
              className="movement-path-line"
              markerEnd="url(#arrowhead)"
            />
          </svg>
        )}
        {mapMarkers.map((marker) => (
          <div
            key={marker.id}
            className={`map-marker ${marker.status.toLowerCase()} ${selectedVehicle === marker.id ? "selected" : ""}`}
            style={{ left: `${marker.x}%`, top: `${marker.y}%` }}
            onClick={() => setSelectedVehicle(marker.id)}
          >
            <img src="/images/humvee.png" alt="Humvee" />
            {marker.priority && (
              <div className={`map-marker-priority ${marker.priority}`}>
                {marker.priority}
              </div>
            )}
            {marker.mission && (
              <div className="map-marker-mission">{marker.mission}</div>
            )}
            <div className="map-marker-label">{marker.name}</div>
          </div>
        ))}
        <div className="map-legend">
          <div className="legend-item">
            <div className="legend-dot available"></div>
            <span>Available</span>
          </div>
          <div className="legend-item">
            <div className="legend-dot assigned"></div>
            <span>Assigned</span>
          </div>
          <div className="legend-item">
            <div className="legend-dot failed"></div>
            <span>Failed</span>
          </div>
        </div>
      </div>

      {selectedVehicle && vehiclePersonnel[selectedVehicle] && (
        <div className="crew-details-panel">
          <h3>
            <i className="bi bi-people"></i> Crew Details
          </h3>
          <div className="crew-grid">
            <div
              className={`crew-card ${mapMarkers.find((m) => m.id === selectedVehicle)?.status === "Failed" ? "affected" : ""}`}
            >
              <h4>
                <img
                  src="/images/humvee.png"
                  alt="Humvee"
                  style={{
                    width: "24px",
                    height: "24px",
                    objectFit: "contain",
                    marginRight: "0.5rem",
                  }}
                />
                {mapMarkers.find((m) => m.id === selectedVehicle)?.name}
              </h4>
              {vehiclePersonnel[selectedVehicle].map((person) => (
                <div
                  key={person.id}
                  className={`crew-member ${person.status || ""}`}
                >
                  <div className="crew-member-icon">
                    <i className="bi bi-person"></i>
                  </div>
                  <div className="crew-member-info">
                    <div className="crew-member-name">{person.name}</div>
                    <div className="crew-member-details">
                      {person.rank} • {person.qualifications}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function DemoSummary({
  demoStep,
  currentScenario,
  operationalActions,
  affectedVehicle,
  replacementVehicle,
  selectedPerson,
  affectedPersonName,
}) {
  if (demoStep < 6 || !currentScenario) return null;

  const generateCOA = () => {
    if (currentScenario.type === "vehicle_failure") {
      return `${replacementVehicle?.name || "Replacement Vehicle"} rerouted to support ${affectedVehicle?.name || "Affected Vehicle"} mission. Operational readiness restored to 100%.`;
    } else if (currentScenario.type === "personnel_unavailable") {
      return `${selectedPerson?.name || "Replacement Personnel"} reassigned to ${affectedVehicle?.name || "Affected Vehicle"} to replace ${affectedPersonName || "Affected Personnel"}. ${replacementVehicle?.name || "Replacement Vehicle"} retasked to transport ${affectedPersonName || "Affected Personnel"} to medical facility. Operational readiness restored to 100%.`;
    } else {
      return `${replacementVehicle?.name || "Replacement Vehicle"} temporarily reassigned to cover ${affectedVehicle?.name || "Affected Vehicle"} duties during maintenance. Operational readiness restored to 100%.`;
    }
  };

  return (
    <div className="demo-summary-panel">
      <h2>
        <i className="bi bi-clipboard-check"></i> Decision Summary
      </h2>
      <div className="summary-section">
        <div className="summary-label">Problem</div>
        <div className="summary-content">{currentScenario.name}</div>
      </div>
      <div className="summary-section">
        <div className="summary-label">Decision Process</div>
        <div className="summary-content">
          System analyzed operational impact, resource availability, and mission
          priorities to determine optimal response. Automated algorithms
          evaluated multiple scenarios based on readiness scores, proximity, and
          personnel qualifications.
        </div>
      </div>
      <div className="summary-section">
        <div className="summary-label">Course of Action (COA)</div>
        <div className="summary-content">{generateCOA()}</div>
      </div>
    </div>
  );
}

function ControlPanel({ triggerEvent, resetDemo, loading, demoStep }) {
  return (
    <div className="control-panel">
      <h2>
        <i className="bi bi-play-circle"></i> Demo Controls
      </h2>
      <div className="demo-controls">
        <button
          className="btn-demo"
          onClick={triggerEvent}
          disabled={loading || demoStep > 0}
        >
          <i className="bi bi-lightning"></i> Trigger Vehicle Failure
        </button>
        <button
          className="btn-demo"
          onClick={resetDemo}
          disabled={loading || demoStep === 0}
        >
          <i className="bi bi-arrow-counterclockwise"></i> Reset Demo
        </button>
      </div>
    </div>
  );
}

function ResourceShuffling({ resourceShuffling, vehiclePersonnel, resources }) {
  return (
    <div className="resource-shuffling-panel">
      <h2>
        <i className="bi bi-arrow-left-right"></i> Resource Shuffling
      </h2>
      <div className="shuffling-animation">
        {resourceShuffling.length === 0 ? (
          <div
            style={{
              padding: "1rem",
              textAlign: "center",
              color: "var(--text-medium-gray)",
              fontStyle: "italic",
            }}
          >
            Resources will be reassigned here during operational response...
          </div>
        ) : (
          resourceShuffling.map((resource, index) => (
            <div
              key={resource.id}
              className={`resource-row ${resource.status === "Moving" ? "moving" : ""} ${resource.status === "Assigned" ? "moved" : ""}`}
            >
              <div className={`resource-icon ${resource.status.toLowerCase()}`}>
                {resource.category === "vehicle" ? (
                  <img
                    src="/images/humvee.png"
                    alt="Humvee"
                    style={{
                      width: "24px",
                      height: "24px",
                      objectFit: "contain",
                    }}
                  />
                ) : (
                  <i className="bi bi-person"></i>
                )}
              </div>
              <div className="resource-info">
                <div className="resource-name">{resource.name}</div>
                <div
                  className={`resource-status ${resource.status.toLowerCase()}`}
                >
                  {resource.type} • {resource.status}
                </div>
              </div>
              {resource.status === "Moving" && (
                <div className="assignment-arrow">
                  <i className="bi bi-arrow-right"></i>
                </div>
              )}
              {resource.assignment && (
                <div className="new-assignment">{resource.assignment}</div>
              )}
            </div>
          ))
        )}
      </div>

      {resources && resources.length > 0 && (
        <div className="crew-details-panel">
          <h3>
            <i className="bi bi-arrow-left-right"></i> Vehicle Crew Rosters
          </h3>
          <div className="crew-grid">
            {resources.map((vehicle) => (
              <div
                key={vehicle.id}
                className={`crew-card ${resourceShuffling.find((r) => r.id === vehicle.id)?.status === "Failed" ? "affected" : resourceShuffling.find((r) => r.id === vehicle.id)?.status === "Moving" ? "replacement" : ""}`}
              >
                <h4>
                  <img
                    src="/images/humvee.png"
                    alt="Humvee"
                    style={{
                      width: "24px",
                      height: "24px",
                      objectFit: "contain",
                      marginRight: "0.5rem",
                    }}
                  />
                  {vehicle.name}
                  <span
                    style={{
                      marginLeft: "auto",
                      fontSize: "0.875rem",
                      opacity: 0.8,
                    }}
                  >
                    {vehicle.type}
                  </span>
                </h4>
                {vehiclePersonnel[vehicle.id] &&
                  vehiclePersonnel[vehicle.id].map((person) => (
                    <div
                      key={person.id}
                      className={`crew-member ${person.status || ""}`}
                    >
                      <div className="crew-member-icon">
                        <i className="bi bi-person"></i>
                      </div>
                      <div className="crew-member-info">
                        <div className="crew-member-name">{person.name}</div>
                        <div className="crew-member-details">
                          {person.rank} • {person.qualifications}
                        </div>
                      </div>
                    </div>
                  ))}
                {!vehiclePersonnel[vehicle.id] && (
                  <div
                    style={{
                      padding: "0.5rem",
                      color: "var(--text-medium-gray)",
                      fontStyle: "italic",
                      fontSize: "0.875rem",
                    }}
                  >
                    No crew assigned
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function App() {
  const [demoStep, setDemoStep] = useState(0);
  const [loading, setLoading] = useState(true);
  const [operationalActions, setOperationalActions] = useState([]);
  const [resourceShuffling, setResourceShuffling] = useState([]);
  const [resources, setResources] = useState([]);
  const [mapMarkers, setMapMarkers] = useState([]);
  const [vehiclePersonnel, setVehiclePersonnel] = useState({});
  const [currentScenario, setCurrentScenario] = useState(null);
  const [selectedVehicle, setSelectedVehicle] = useState(null);
  const [movementPath, setMovementPath] = useState(null);
  const [affectedVehicle, setAffectedVehicle] = useState(null);
  const [replacementVehicle, setReplacementVehicle] = useState(null);
  const [selectedPerson, setSelectedPerson] = useState(null);
  const [affectedPersonName, setAffectedPersonName] = useState(null);
  const [movingPersonnel, setMovingPersonnel] = useState([]);
  const [crewAssignments, setCrewAssignments] = useState({});

  const demoSteps = [
    { id: 1, title: "Initial State", description: "All systems operational" },
    { id: 2, title: "Event Trigger", description: "Vehicle failure occurs" },
    { id: 3, title: "Analysis", description: "Impact assessed" },
    { id: 4, title: "Solution", description: "Resource reassignment" },
    { id: 5, title: "Execution", description: "Automated response" },
    { id: 6, title: "Complete", description: "Mission restored" },
  ];

  useEffect(() => {
    const demoVehicles = [
      { id: "VEHICLE-101", designation: "VEHICLE-101", type: "JLTV" },
      { id: "VEHICLE-102", designation: "VEHICLE-102", type: "JLTV" },
      { id: "VEHICLE-103", designation: "VEHICLE-103", type: "JLTV" },
    ];

    const demoPersonnel = [
      { id: 1, first_name: "David", last_name: "Davis", rank: "SGT" },
      { id: 2, first_name: "Richard", last_name: "Anderson", rank: "SGT" },
      { id: 3, first_name: "John", last_name: "Smith", rank: "CPL" },
      { id: 4, first_name: "Michael", last_name: "Brown", rank: "SGT" },
      { id: 5, first_name: "James", last_name: "Wilson", rank: "CPL" },
      { id: 6, first_name: "Robert", last_name: "Taylor", rank: "SGT" },
    ];

    const markers = demoVehicles.map((v, i) => ({
      id: v.id,
      name: v.designation,
      type: v.type,
      x: 20 + i * 25 + Math.random() * 10,
      y: 30 + (i % 2) * 40 + Math.random() * 10,
      status: "Available",
      category: "vehicle",
      mission:
        i === 0
          ? "Convoy Support"
          : i === 1
            ? "Patrol Route Alpha"
            : "Base Security",
      priority: i === 0 ? "HIGH" : i === 1 ? "MEDIUM" : "LOW",
    }));

    const assignments = {};
    demoPersonnel.forEach((p, i) => {
      const vehicleIndex = i % demoVehicles.length;
      if (!assignments[demoVehicles[vehicleIndex].id]) {
        assignments[demoVehicles[vehicleIndex].id] = [];
      }
      const qualification = ["Driver", "Medic", "Security"][i % 3];
      assignments[demoVehicles[vehicleIndex].id].push({
        id: p.id,
        name: `${p.first_name} ${p.last_name}`,
        rank: p.rank,
        qualifications: qualification,
      });
    });

    setResources(
      demoVehicles.map((e) => ({
        id: e.id,
        name: e.designation,
        type: e.type,
        category: "vehicle",
        status: "Available",
        assignment: null,
      })),
    );

    setMapMarkers(markers);
    setVehiclePersonnel(assignments);
    setCrewAssignments(assignments);
    setLoading(false);
  }, []);

  const triggerEvent = async () => {
    setDemoStep(1);

    try {
      const scenarios = [
        { type: "vehicle_failure", name: "Vehicle Mechanical Failure" },
        { type: "personnel_unavailable", name: "Personnel Illness" },
        {
          type: "equipment_maintenance",
          name: "Equipment Maintenance Required",
        },
      ];
      const selectedScenario =
        scenarios[Math.floor(Math.random() * scenarios.length)];
      setCurrentScenario(selectedScenario);

      const affectedVehicle = resources[0];
      const replacementVehicle = resources[1];
      setAffectedVehicle(affectedVehicle);
      setReplacementVehicle(replacementVehicle);

      const affectedCrew = vehiclePersonnel[affectedVehicle.id] || [];
      const replacementCrew = vehiclePersonnel[replacementVehicle.id] || [];

      const missingQualification =
        affectedCrew.length > 0 ? affectedCrew[0].qualifications : "Driver";
      const availableQualifiedPersonnel = replacementCrew.filter(
        (p) => p.qualifications === missingQualification,
      );
      const selectedPerson =
        availableQualifiedPersonnel.length > 0
          ? availableQualifiedPersonnel[0]
          : replacementCrew[0];
      setSelectedPerson(selectedPerson);

      const affectedPersonName =
        affectedCrew.length > 0 ? affectedCrew[0].name : "Crew Member";
      setAffectedPersonName(affectedPersonName);

      const affectedMarker = mapMarkers[0];
      const replacementMarker = mapMarkers[1];

      const dx = affectedMarker.x - replacementMarker.x;
      const dy = affectedMarker.y - replacementMarker.y;
      const angle = Math.atan2(dy, dx);
      const radius = 25;

      const startX = replacementMarker.x + Math.cos(angle) * radius;
      const startY = replacementMarker.y + Math.sin(angle) * radius;
      const endX = affectedMarker.x - Math.cos(angle) * radius;
      const endY = affectedMarker.y - Math.sin(angle) * radius;

      setMovementPath({
        from: { x: startX, y: startY },
        to: { x: endX, y: endY },
      });

      await new Promise((resolve) => setTimeout(resolve, 1000));

      if (selectedScenario.type === "vehicle_failure") {
        setMapMarkers((prev) =>
          prev.map((m, i) => (i === 0 ? { ...m, status: "Failed" } : m)),
        );
        setResourceShuffling([
          {
            ...affectedVehicle,
            status: "Failed",
            assignment: "Convoy Support (NEEDS REPLACEMENT)",
          },
        ]);
        setOperationalActions([
          {
            id: 1,
            title: "Event Detected",
            detail: `Vehicle ${affectedVehicle.name} failure detected by monitoring system`,
            reason:
              "Real-time sensor data indicated mechanical failure during routine operation",
            status: "completed",
          },
        ]);
      } else if (selectedScenario.type === "personnel_unavailable") {
        setOperationalActions([
          {
            id: 1,
            title: "Event Detected",
            detail: `Personnel illness reported - ${affectedPersonName} (${missingQualification}) unavailable`,
            reason:
              "Medical emergency reported through unit health monitoring system",
            status: "completed",
          },
        ]);
      } else {
        setOperationalActions([
          {
            id: 1,
            title: "Event Detected",
            detail: `Vehicle ${affectedVehicle.name} requires maintenance`,
            reason:
              "Scheduled maintenance window accelerated due to safety concerns",
            status: "completed",
          },
        ]);
      }

      await new Promise((resolve) => setTimeout(resolve, 1500));

      setDemoStep(3);
      const analysisReasons = {
        vehicle_failure: `Convoy Support requires 3 JLTVs, now only 2 available. Mission risk assessment: HIGH. Affected vehicle (${affectedVehicle.name}) on HIGH priority mission. Replacement vehicle (${replacementVehicle.name}) on MEDIUM priority mission. Decision prioritized based on mission criticality - lower priority mission can absorb resource loss.`,
        personnel_unavailable: `Mission requires ${missingQualification} qualification. Available personnel in replacement vehicle: ${replacementCrew.map((p) => `${p.name} (${p.qualifications})`).join(", ")}. Selection based on rank and recent performance metrics. Full logistics: replacement vehicle will rendezvous with affected vehicle, transfer qualified personnel, and return wounded personnel to medical facility. Mission priority analysis: ${affectedVehicle.name} (HIGH) protected while ${replacementVehicle.name} (MEDIUM) provides support.`,
        equipment_maintenance:
          "Maintenance window conflicts with mission timeline. Alternative equipment available: VEHICLE-102 (similar capabilities). Decision based on readiness score and mission priority.",
      };

      setOperationalActions((prev) => [
        ...prev.map((a) => ({ ...a, status: "completed" })),
        {
          id: 2,
          title: "Impact Analysis",
          detail: "Mission readiness and resource availability analyzed",
          reason: analysisReasons[selectedScenario.type],
          status: "active",
        },
      ]);

      await new Promise((resolve) => setTimeout(resolve, 2000));

      setDemoStep(4);
      const solutionReasons = {
        vehicle_failure: `${replacementVehicle.name} selected based on: proximity to mission area (${Math.floor(Math.random() * 5 + 2)}km), similar operational hours, matching qualifications. Mission priority analysis: ${affectedVehicle.name} (HIGH priority) mission takes precedence over ${replacementVehicle.name} (MEDIUM priority) mission. ${replacementVehicle.name} temporarily reassigned with minimal impact to original mission.`,
        personnel_unavailable: `${selectedPerson.name} selected based on: ${missingQualification} qualification verification, rank, recent completion of required refresher training, availability status. Logistics plan: ${replacementVehicle.name} will rendezvous with ${affectedVehicle.name}, transfer ${selectedPerson.name} (${selectedPerson.qualifications}) to affected vehicle, and return ${affectedPersonName} (${missingQualification}) to medical facility. ${replacementVehicle.name} will then return to original duties. Mission priority: ${affectedVehicle.name} (HIGH) protected while ${replacementVehicle.name} (MEDIUM) provides support.`,
        equipment_maintenance: `${replacementVehicle.name} selected based on: matching capabilities, current operational status, no conflicting assignments. Minimizes mission delay.`,
      };

      setOperationalActions((prev) => [
        ...prev.map((a) => ({ ...a, status: "completed" })),
        {
          id: 3,
          title: "Solution Proposed",
          detail: `Reassign ${replacementVehicle.name} to maintain mission readiness`,
          reason: solutionReasons[selectedScenario.type],
          status: "active",
        },
      ]);

      setResourceShuffling((prev) => [
        ...prev,
        {
          ...replacementVehicle,
          status: "Moving",
          assignment: `→ Rendezvous with ${affectedVehicle.name}`,
        },
      ]);

      setMapMarkers((prev) =>
        prev.map((m, i) => (i === 1 ? { ...m, status: "Moving" } : m)),
      );

      await new Promise((resolve) => setTimeout(resolve, 1500));

      // Mark personnel as moving before transfer
      if (selectedScenario.type === "personnel_unavailable") {
        setMovingPersonnel([selectedPerson.id]);
        setCrewAssignments((prev) => ({
          ...prev,
          [replacementVehicle.id]: prev[replacementVehicle.id].map((p) =>
            p.id === selectedPerson.id ? { ...p, status: "moving" } : p,
          ),
        }));
        setVehiclePersonnel((prev) => ({
          ...prev,
          [replacementVehicle.id]: prev[replacementVehicle.id].map((p) =>
            p.id === selectedPerson.id ? { ...p, status: "moving" } : p,
          ),
        }));
      }

      await new Promise((resolve) => setTimeout(resolve, 1000));

      setResourceShuffling((prev) => [
        prev[0],
        {
          ...replacementVehicle,
          status: "Assigned",
          assignment: `Rendezvous Complete - ${selectedPerson.name} transferred to ${affectedVehicle.name}`,
        },
      ]);

      setMapMarkers((prev) =>
        prev.map((m, i) => (i === 1 ? { ...m, status: "Assigned" } : m)),
      );

      // Transfer personnel and mark as arrived
      if (selectedScenario.type === "personnel_unavailable") {
        setCrewAssignments((prev) => {
          const newAssignments = { ...prev };
          // Remove from replacement vehicle
          newAssignments[replacementVehicle.id] = newAssignments[
            replacementVehicle.id
          ].filter((p) => p.id !== selectedPerson.id);
          // Add to affected vehicle with arrived status
          newAssignments[affectedVehicle.id] = [
            ...newAssignments[affectedVehicle.id],
            { ...selectedPerson, status: "arrived" },
          ];
          // Mark affected person as moving to medical
          if (
            newAssignments[affectedVehicle.id].find(
              (p) => p.name === affectedPersonName,
            )
          ) {
            newAssignments[affectedVehicle.id] = newAssignments[
              affectedVehicle.id
            ].map((p) =>
              p.name === affectedPersonName ? { ...p, status: "moving" } : p,
            );
          }
          return newAssignments;
        });
        setVehiclePersonnel((prev) => {
          const newAssignments = { ...prev };
          newAssignments[replacementVehicle.id] = newAssignments[
            replacementVehicle.id
          ].filter((p) => p.id !== selectedPerson.id);
          newAssignments[affectedVehicle.id] = [
            ...newAssignments[affectedVehicle.id],
            { ...selectedPerson, status: "arrived" },
          ];
          return newAssignments;
        });
      }

      setTimeout(() => setMovementPath(null), 2000);

      setDemoStep(5);
      const executionReasons = {
        vehicle_failure:
          "Automated assignment executed with zero manual intervention. Mission readiness restored. Personnel notified via secure channels. Logistics updated automatically.",
        personnel_unavailable: `Personnel reassignment executed. ${replacementVehicle.name} rendezvoused with ${affectedVehicle.name}. ${selectedPerson.name} (${selectedPerson.qualifications}) transferred to ${affectedVehicle.name}. ${affectedPersonName} (${missingQualification}) evacuated to medical facility. ${replacementVehicle.name} returning to original duties. Crew composition updated in both vehicles.`,
        equipment_maintenance:
          "Equipment swap executed. Maintenance scheduled for affected vehicle. Mission timeline adjusted. Logistics coordinated with maintenance team.",
      };

      setOperationalActions((prev) => [
        ...prev.map((a) => ({ ...a, status: "completed" })),
        {
          id: 4,
          title: "Executing Solution",
          detail: `Reassigning ${replacementVehicle.name} to Convoy Support`,
          reason: executionReasons[selectedScenario.type],
          status: "active",
        },
      ]);

      await new Promise((resolve) => setTimeout(resolve, 2000));

      setDemoStep(6);
      setOperationalActions((prev) => [
        ...prev.map((a) => ({ ...a, status: "completed" })),
        {
          id: 5,
          title: "Resolution Complete",
          detail: "Mission readiness restored to 100%",
          reason:
            "Operational capability maintained despite equipment failure. No mission downtime incurred. System ready for next operational cycle.",
          status: "completed",
        },
      ]);
    } catch (err) {
      console.error("Demo error:", err);
    }
  };

  const resetDemo = () => {
    setDemoStep(0);
    setOperationalActions([]);
    setResourceShuffling([]);
    setMapMarkers([]);
    setVehiclePersonnel({});
    setCurrentScenario(null);
    setSelectedVehicle(null);
    setMovementPath(null);
    setAffectedVehicle(null);
    setReplacementVehicle(null);
    setSelectedPerson(null);
    setAffectedPersonName(null);
    setMovingPersonnel([]);
    setCrewAssignments({});
    window.location.reload();
  };

  return (
    <div className="app-container">
      <Header />

      {loading ? (
        <div
          style={{
            textAlign: "center",
            padding: "2rem",
            color: "var(--text-medium-gray)",
          }}
        >
          <i className="bi bi-hourglass-split" style={{ fontSize: "2rem" }}></i>
          <p>Loading operational data...</p>
        </div>
      ) : (
        <div className="content-grid">
          <div className="operational-panel">
            <h2>
              <i className="bi bi-gear"></i> Operational Actions
            </h2>
            <CurrentStepIndicator demoStep={demoStep} demoSteps={demoSteps} />
            <OperationalActions operationalActions={operationalActions} />
          </div>

          <div className="center-column">
            <MapPanel
              mapMarkers={mapMarkers}
              movementPath={movementPath}
              selectedVehicle={selectedVehicle}
              setSelectedVehicle={setSelectedVehicle}
              vehiclePersonnel={vehiclePersonnel}
            />
            <DemoSummary
              demoStep={demoStep}
              currentScenario={currentScenario}
              operationalActions={operationalActions}
              affectedVehicle={affectedVehicle}
              replacementVehicle={replacementVehicle}
              selectedPerson={selectedPerson}
              affectedPersonName={affectedPersonName}
            />
            <ControlPanel
              triggerEvent={triggerEvent}
              resetDemo={resetDemo}
              loading={loading}
              demoStep={demoStep}
            />
          </div>

          <ResourceShuffling
            resourceShuffling={resourceShuffling}
            vehiclePersonnel={vehiclePersonnel}
            resources={resources}
          />
        </div>
      )}
    </div>
  );
}
