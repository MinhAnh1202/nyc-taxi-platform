# NYC Taxi Analytics Platform

## Quick Start

1. **Clone & setup**
```bash
   git clone <repo> && cd nyc-taxi-platform
   cp .env.example .env
   pip install -r requirements.txt
```

2. **Ingest data**
```bash
   python ingestion/ingest.py
```

3. **Run pipeline**
```bash
   python run_pipeline.py
```

4. **Run dashboard**
```bash
   cd serving && streamlit run app.py
```

5. **Full stack với Docker**
```bash
   docker compose up
   # Airflow:   http://localhost:8080  (admin/admin)
   # Dashboard: http://localhost:8501
```