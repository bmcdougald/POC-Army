# Unit Readiness Operations Center

A proof-of-concept containerized application that demonstrates operational decision-making capabilities beyond traditional dashboard/analytics platforms like Palantir Foundry.

## Overview

This application simulates an Army unit's operational workflow for managing personnel, equipment, and mission readiness. Unlike dashboard applications that simply display data, this system:

- **Makes decisions**: Evaluates mission requirements and determines readiness status
- **Performs actions**: Generates and executes personnel/equipment assignments
- **Manages workflows**: Handles mission creation, optimization, and approval processes
- **Responds to events**: Dynamically recalculates readiness when operational conditions change

## Architecture

The system consists of 4 containerized services:

```
┌───────────────────────┐
│       Web UI          │
│   React / Nginx       │
└───────────┬───────────┘
            │
            ▼
┌───────────────────────┐
│    Operations API     │
│       FastAPI         │
└───────┬────────┬──────┘
        │        │
 ┌──────┘        └──────┐
 ▼                      ▼
┌───────────────┐  ┌───────────────┐
│ Mission      │  │ Event         │
│ Optimizer    │  │ Simulator     │
└───────┬───────┘  └───────┬───────┘
        │                  │
        └────────┬─────────┘
                 ▼
        ┌─────────────────┐
        │ PostgreSQL      │
        │ Operational DB  │
        └─────────────────┘
```

### Components

1. **Operations API** (Python/FastAPI)
   - Business logic layer
   - Manages units, personnel, equipment, missions
   - Calculates mission readiness
   - Handles CRUD operations
   - Exposes RESTful API

2. **Optimization Engine** (Python/FastAPI)
   - Assignment optimization logic
   - Evaluates constraints and requirements
   - Generates optimal mission packages
   - Provides recommendations for resource allocation

3. **Event Simulator** (Python/FastAPI)
   - Generates operational events
   - Simulates equipment failures, personnel changes
   - Triggers automatic readiness recalculations
   - Demonstrates event-driven architecture

4. **Web UI** (HTML/React/Nginx)
   - Army-style operational interface
   - Real-time mission status
   - Action-oriented controls (Generate Assignment, Approve, etc.)
   - Event simulation controls

5. **PostgreSQL Database**
   - Persistent operational data
   - Relational schema for units, personnel, equipment, missions
   - Event logging

## Quick Start

### Prerequisites

- Docker and Docker Compose
- (Optional) Kubernetes cluster with Helm for production deployment

### Local Development with Docker Compose

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd POC-Army
   ```

2. **Build and start all services**

   ```bash
   docker-compose up --build
   ```

3. **Access the application**
   - Open browser to `http://localhost`
   - The web UI will load with sample Army data

4. **Test the functionality**
   - Click on missions to view readiness status
   - Use "Generate Assignment" to create optimized mission packages
   - Use "Simulate Vehicle Failure" to test event-driven recalculations
   - Watch how the system dynamically responds to operational changes

### Production Deployment with Helm

1. **Build container images** (push to your registry)

   ```bash
   docker build -t your-registry/army-readiness-operations-api:latest ./operations-api
   docker build -t your-registry/army-readiness-optimization-engine:latest ./optimization-engine
   docker build -t your-registry/army-readiness-event-simulator:latest ./event-simulator
   docker build -t your-registry/army-readiness-web-ui:latest ./web-ui
   docker build -t your-registry/army-readiness-database:latest ./database

   docker push your-registry/army-readiness-operations-api:latest
   # ... push other images
   ```

2. **Update Helm values**

   ```bash
   cd helm/army-readiness
   # Edit values.yaml with your registry and configuration
   ```

3. **Install the chart**

   ```bash
   helm install army-readiness . --namespace army-readiness --create-namespace
   ```

4. **Access the application**
   ```bash
   # Get the service URL
   kubectl get svc army-readiness-ui -n army-readiness
   ```

## Key Features Demonstrated

### 1. Decision-Making vs. Visualization

**Dashboard approach**: "Vehicle 101 is in maintenance"
**This application**: "Vehicle 101 is in maintenance. Mission Logistics Run is now NOT READY. Recommend reassigning Vehicle 208 from Training Support. Impact: Logistics Run → READY, Training Support → WARNING. Do you want to execute this reassignment?"

### 2. Operational Workflow

- Mission creation with requirements
- Automatic readiness calculation
- Constraint-based optimization
- Human-in-the-loop approval
- Assignment execution
- Status updates

### 3. Event-Driven Architecture

- Equipment failures trigger automatic readiness recalculations
- Personnel availability changes affect mission planning
- System proposes alternative assignments
- Real-time impact analysis

### 4. Container Orchestration Benefits

- **Scalability**: Each component can scale independently
- **Resilience**: Container isolation prevents cascading failures
- **Portability**: Consistent behavior across environments
- **Maintainability**: Clear component boundaries and interfaces

## API Endpoints

### Operations API (Port 8000)

- `GET /health` - Health check
- `GET /units` - List all units
- `GET /personnel` - List personnel (with filters)
- `GET /equipment` - List equipment (with filters)
- `GET /missions` - List missions (with filters)
- `GET /missions/{id}/readiness` - Calculate mission readiness
- `POST /missions/{id}/optimize` - Trigger optimization
- `POST /missions/{id}/assignments` - Create mission assignments
- `GET /events` - List recent events

### Optimization Engine (Port 8001)

- `GET /health` - Health check
- `POST /optimize/{mission_id}` - Generate optimal assignment
- `POST /optimize/{mission_id}/apply` - Apply optimization

### Event Simulator (Port 8002)

- `GET /health` - Health check
- `POST /events/generate` - Generate random event
- `POST /events/simulate/{event_type}` - Simulate specific event

## Sample Data

The application includes pre-populated Army data:

- **3 Platoons** (1st, 2nd, 3rd) under 1st Battalion
- **48 Personnel** with various ranks and qualifications
- **15 Vehicles** (JLTVs, Trucks) with different statuses
- **5 Sample Missions** with specific requirements
- **6 Qualification types** (Driver, Medic, Communications, etc.)

## Configuration

### Environment Variables

- `DATABASE_URL` - PostgreSQL connection string
- Service-to-service communication uses internal DNS names

### Docker Compose

- Edit `docker-compose.yml` to adjust ports, volumes, or resource limits
- All services use health checks for proper startup ordering

### Helm Chart

- Edit `helm/army-readiness/values.yaml` for deployment configuration
- Supports various service types (ClusterIP, NodePort, LoadBalancer)
- Configurable resource limits and requests
- Optional ingress configuration

## Development

### Local Development

1. **Run services individually**:

   ```bash
   cd operations-api
   pip install -r requirements.txt
   python main.py
   ```

2. **Database setup**:
   ```bash
   cd database
   docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres postgres:15-alpine
   # Then import schema.sql and seed-data.sql
   ```

## IDE Setup & Configuration

This project includes a Vite-based frontend development workflow so the UI can be edited live in VS Code while keeping the production Docker stack intact.

### Why Vite is used

The production frontend is served by NGINX inside Docker, but that setup is optimized for packaged static output rather than iterative frontend development. Vite gives you:

- Hot module reload while editing React code
- Immediate browser updates without rebuilding the container
- A local dev server for UI iteration in the IDE
- A clean production build path via the same frontend source

### Frontend dev command

From the project root, start the Vite app from the actual frontend folder:

```bash
cd /Users/b0239874/git/POC-Army/web-ui
npm run dev -- --host 0.0.0.0 --port 5173
```

Then open:

```text
http://localhost:5173/
```

### VS Code task setup

A project task is included so VS Code can launch the frontend from the correct directory without needing to remember the full path each time.

The task runs:

```bash
cd /Users/b0239874/git/POC-Army/web-ui && npm run dev -- --host 0.0.0.0 --port 5173
```

To use it in VS Code:

1. Open the Command Palette
2. Run `Tasks: Run Task`
3. Select the Vite frontend task
4. The terminal will start the dev server in the proper folder

#### Task configuration file

The task is defined in [.vscode/tasks.json](.vscode/tasks.json). The configuration looks like:

```json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "Vite: Start Frontend",
      "type": "shell",
      "command": "cd /Users/b0239874/git/POC-Army/web-ui && npm run dev -- --host 0.0.0.0 --port 5173",
      "options": {
        "cwd": "/Users/b0239874/git/POC-Army/web-ui"
      },
      "isBackground": true,
      "problemMatcher": [],
      "group": {
        "kind": "build",
        "isDefault": true
      }
    }
  ]
}
```

This ensures the dev server starts from the correct directory (`web-ui`) and binds to `localhost:5173`.

### Browser preview in VS Code

Use either of these options:

- Open the terminal and browse directly to `http://localhost:5173/`
- Use VS Code's Simple Browser or external browser to open the same URL
- If prompted to share a browser page, open the local Vite URL in the browser tab you want to inspect

### Project conventions

- Keep `package.json`, `package-lock.json`, and `vite.config.js` tracked in source control
- Ignore generated folders such as `node_modules` and `dist`
- Keep Docker production configuration unchanged while using Vite only for local IDE development

### Testing

1. **Manual testing**:
   - Use the web UI to test the complete workflow
   - Generate events and observe system behavior
   - Test optimization and assignment approval

2. **API testing**:
   ```bash
   curl http://localhost:8000/health
   curl http://localhost:8000/missions
   curl http://localhost:8000/missions/1/readiness
   ```

## Why This Matters

This POC demonstrates a fundamentally different application category than dashboard/analytics platforms:

### Dashboard/Foundry-style capabilities:

- Data integration
- Ontology management
- Analytics and visualization
- Search and reporting
- Data-driven applications

### This containerized operational system:

- **Maintains operational state**
- **Accepts commands**
- **Executes business rules**
- **Performs optimization**
- **Creates assignments**
- **Detects conflicts**
- **Responds to events**
- **Changes state**
- **Provides workflow**
- **Produces recommendations**
- **Requires user approval**
- **Executes resulting actions**

### Complementary Architecture

Rather than competing with platforms like Foundry, this demonstrates how containerized applications can complement them:

```
DATA / ANALYTICS LAYER        OPERATIONAL APPLICATION LAYER
┌──────────────┐              ┌─────────────────────┐
│   Foundry    │─────────────▶│ Containerized Army  │
│              │  API/Export  │ Operational App    │
│ - Data       │              │                     │
│ - Analytics  │              │ - Rules             │
│ - Dashboards │              │ - Decisions         │
│ - Reports    │              │ - Optimization      │
└──────────────┘              │ - Workflow          │
                               │ - Actions           │
                               └─────────────────────┘
```

## License

This is a proof-of-concept project for demonstration purposes.

## Support

For questions or issues, please refer to the project documentation or contact the development team.
