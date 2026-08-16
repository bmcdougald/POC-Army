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

// Export for ES6 modules
if (typeof module !== "undefined" && module.exports) {
  module.exports = Header;
}
