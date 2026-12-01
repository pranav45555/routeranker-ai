# RouteRanker AI — Production Deployment Recommendations
## Operational Strategy, Infrastructure Sizing, and Deployment Guidelines
**Production Deployment Guide — Week 8 Deliverable**

---

## 1. Hosting Environment Evaluation

To deploy the RouteRanker AI Streamlit application for production use by transit planners and municipal authorities, four hosting tiers were evaluated:

| Deployment Platform | Infrastructure Tier | Monthly Cost (Est.) | Pros | Cons | Recommendation |
|---|---|:---:|---|---|:---:|
| **Streamlit Community Cloud** | Managed PaaS | $0 (Free) | Direct GitHub integration, automatic CI/CD, zero setup | 1 GB RAM ceiling; memory restarts on large uploads | **Best for Academic Demo / Showcase** |
| **Railway.app** | Container PaaS | ~$5–$15 / mo | Auto Docker build, 8 GB RAM scaling, persistent volumes | Requires card on file; ephemeral storage | **Recommended for Transit Agency Pilot** |
| **Render.com** | Managed Web Service | ~$7–$25 / mo | Native Python/Docker runtime, automatic SSL, health checks | Free tier sleeps on idle; build time limits | **Viable Alternative** |
| **Google Cloud Run** | Serverless Container | Pay-per-use | Auto-scales to zero, up to 32 GB RAM, high security | Cold starts if scaled to 0; needs GCR setup | **Best for Large Municipal Enterprise** |

---

## 2. Infrastructure Sizing & Resource Requirements

- **Python Runtime:** Python 3.10 or 3.11 (64-bit).
- **Minimum Compute:** 1 vCPU (2 vCPUs recommended for concurrent multi-user Plotly rendering).
- **Minimum RAM:**
  - **Baseline App & Models:** 1.2 GB RAM (accommodates cached DataFrames and Random Forest model).
  - **With Live GTFS Uploads:** 2.5 GB RAM (accommodates unzipping and in-memory audit of 100MB+ `stop_times.txt`).
- **Disk Storage:** Minimum 1.0 GB free SSD storage for repository, model artifacts, and temporary upload extraction.

---

## 3. Dependency Specification (`requirements.txt`)

The application requires standard, actively maintained scientific Python dependencies:
```text
streamlit>=1.30.0
pandas>=2.0.0
numpy>=1.24.0
scikit-learn>=1.3.0
xgboost>=2.0.0
plotly>=5.18.0
joblib>=1.3.0
pytest>=8.0.0
```

---

## 4. Artifact & Dataset Storage Strategy

1. **Model & Scaler Artifacts (`results/*.pkl`):**
   - The Random Forest model (`random_forest_model.pkl`, 16.6 MB) and encoders (`classification_encoder.pkl`, `clustering_scaler.pkl`) are serialized via `joblib`.
   - Store directly in the repository or fetch from an S3/GCS bucket during container initialization using a pre-run hook.
2. **Processed CSV Data (`results/*.csv`):**
   - Packaged directly with the application source code for sub-second, zero-network-latency startup.
3. **Large Raw GTFS Feeds (`bus/`):**
   - In production, large raw text feeds (such as `stop_times.txt`, 142 MB) should be mounted via persistent volume storage or queried via a SQLite / DuckDB backend rather than loaded entirely into volatile RAM.

---

## 5. Security & Governance Safeguards

- **No Remote Code Execution:** Disable Python code evaluation within the UI.
- **Upload Restrictions:**
  - Restrict file upload extensions strictly to `.zip`.
  - Enforce a maximum file size cap (e.g. 200 MB via `server.maxUploadSize = 200` in `.streamlit/config.toml`).
  - Scan archive entries against Zip-Bomb attacks (enforce maximum uncompressed size).
- **HTTPS & SSL Enforcement:** Terminate TLS at the reverse proxy (Cloudflare, Nginx, or cloud provider load balancer).
- **Access Control:** Integrate OAuth2 or reverse proxy authentication (e.g. Cloudflare Access, Google Identity-Aware Proxy) when deploying to transit agency internal networks.

---

## 6. Step-by-Step Deployment Procedures

### Method A: Local & Internal Server Deployment
```bash
# 1. Clone repository
git clone https://github.com/organization/routeranker-ai.git
cd routeranker-ai

# 2. Create isolated Python virtual environment
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# 3. Install production dependencies
pip install -r requirements.txt

# 4. Launch production Streamlit server
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

### Method B: Containerized Docker Deployment
Create a `Dockerfile` in the root workspace:
```dockerfile
FROM python:3.10-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

Build and run the container:
```bash
docker build -t routeranker-ai:latest .
docker run -d -p 8501:8501 --name routeranker routeranker-ai:latest
```

---

## 7. Monitoring & Operational Maintenance

- **Health Endpoint:** Monitor `http://<host>:8501/_stcore/health` for uptime ping checks.
- **Memory Profiling:** Monitor container RSS memory usage. If memory exceeds 80% during heavy ZIP extraction, configure container auto-restart policies.
- **Feed Expiry Alarms:** Set a cron schedule to alert operators 30 days prior to the `end_date` listed in `calendar.txt` to trigger scheduled GTFS feed ingestion.
