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

if (typeof module !== "undefined" && module.exports) {
  module.exports = OperationalActions;
}
