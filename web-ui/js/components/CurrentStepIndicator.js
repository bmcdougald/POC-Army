function CurrentStepIndicator({ demoStep, demoSteps }) {
  return (
    <div className="current-step-indicator">
      <div className="step-number">{demoStep}</div>
      <div className="step-label">{demoSteps[demoStep]?.title || "Ready"}</div>
    </div>
  );
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = CurrentStepIndicator;
}
