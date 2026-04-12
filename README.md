# Airflow Lab – IoT Equipment Failure Prediction

Predicts equipment failure (normal / warning / critical) from IoT sensor
readings using a Random Forest classifier, orchestrated with Apache Airflow
and Docker (CeleryExecutor).

## Project Structure

```
sixth_lab/
├── .env
├── .gitignore
├── README.md
├── docker-compose.yaml
├── logs/
│   └── .gitkeep
├── plugins/
│   └── .gitkeep
└── dags/
    ├── airflow.py
    ├── data/
    │   ├── file.csv
    │   └── test.csv
    ├── model/
    │   └── .gitkeep
    └── src/
        ├── __init__.py
        └── lab.py
```

## Pipeline

```
load_data -> data_preprocessing -> build_save_model -> evaluate_model
```

| Task | Description |
|---|---|
| load_data | Reads file.csv (50 labelled sensor readings) |
| data_preprocessing | Drops nulls, label-encodes failure_status |
| build_save_model | Trains Random Forest, prints classification report, saves model.sav |
| evaluate_model | Runs model against test.csv, logs per-record predictions + confidence |

## Features

| Feature | Description |
|---|---|
| temperature | Sensor temperature in C |
| vibration | Vibration level in g |
| pressure | Pressure in hPa |
| humidity | Humidity in % |
| rpm | Motor speed in RPM |

## Target Classes

| Class | Meaning |
|---|---|
| normal | Routine operation |
| warning | Elevated stress, maintenance advised |
| critical | Imminent failure |

## Quick Start

### Prerequisites
- Docker Desktop with >= 4 GB RAM allocated (8 GB recommended)
- Docker Compose v2+

### 1. Clone the repo
```bash
git clone <repo-url>
cd sixth_lab
```

### 2. Set your Airflow UID (Linux/macOS only)
```bash
echo -e "AIRFLOW_UID=$(id -u)" >> .env
```

### 3. Initialise the database
```bash
docker compose up airflow-init
```

### 4. Start all services
```bash
docker compose up
```

Wait until you see:
```
airflow-webserver-1 | 127.0.0.1 - - [...] "GET /health HTTP/1.1" 200
```

### 5. Open the UI
Navigate to http://localhost:8080 and log in with:
- Username: airflow2
- Password: airflow2

### 6. Trigger the DAG
In the UI find iot_failure_prediction and click Trigger DAG, or use the CLI:
```bash
docker compose run --rm airflow-cli dags trigger iot_failure_prediction
```

## Architecture (CeleryExecutor)

| Service | Role |
|---|---|
| airflow-webserver | Hosts the UI and REST API |
| airflow-scheduler | Parses DAGs, schedules tasks |
| airflow-worker | Executes tasks from the Celery queue |
| airflow-triggerer | Manages deferrable operators |
| postgres | Metadata database |
| redis | Celery message broker |
| flower (optional) | Celery monitoring UI at port 5555 |

Start Flower with:
```bash
docker compose --profile flower up
```

## Stop

```bash
docker compose down
```

To also remove the database volume:
```bash
docker compose down --volumes
```

## Dependencies

Installed automatically via `_PIP_ADDITIONAL_REQUIREMENTS` in `.env`:
- pandas
- scikit-learn

## Notes
- `model.sav` is generated at runtime and is not committed to the repo
- `logs/` are generated at runtime and are not committed to the repo
- To enable email notifications, add SMTP credentials to `airflow.cfg`
