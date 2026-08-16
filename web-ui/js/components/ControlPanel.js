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

if (typeof module !== "undefined" && module.exports) {
  module.exports = ControlPanel;
}
