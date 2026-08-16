function ResourceShuffling({ resourceShuffling, vehiclePersonnel }) {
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

      {resourceShuffling.length > 0 && (
        <div className="crew-details-panel">
          <h3>
            <i className="bi bi-arrow-left-right"></i> Crew Reassignment
          </h3>
          <div className="crew-grid">
            {resourceShuffling.map((resource) => (
              <div
                key={resource.id}
                className={`crew-card ${resource.status === "Failed" ? "affected" : resource.status === "Moving" ? "replacement" : ""}`}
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
                  {resource.name}
                  <span
                    style={{
                      marginLeft: "auto",
                      fontSize: "0.875rem",
                      opacity: 0.8,
                    }}
                  >
                    {resource.status}
                  </span>
                </h4>
                {vehiclePersonnel[resource.id] &&
                  vehiclePersonnel[resource.id].map((person) => (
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
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = ResourceShuffling;
}
