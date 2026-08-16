function MapPanel({
  mapMarkers,
  movementPath,
  currentScenario,
  selectedVehicle,
  setSelectedVehicle,
  vehiclePersonnel,
}) => {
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
        {currentScenario && (
          <div className="scenario-indicator">
            <i className="bi bi-lightning"></i> {currentScenario.name}
          </div>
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
                <div key={person.id} className="crew-member">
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
};

if (typeof module !== "undefined" && module.exports) {
  module.exports = MapPanel;
}
