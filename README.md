# GCP Analytics Portal

A full-stack analytics portal built with Python Flask and Google BigQuery — showcasing two end-to-end data engineering projects on Google Cloud Platform.

## Projects

### 🔍 Schwab Fraud Analytics Pipeline
- Real-time fraud detection with 3 fraud patterns — Velocity Fraud, Geographic Anomaly, Amount Anomaly
- 5 Data Quality checks with Dead Letter Queue routing
- BigQuery Star Schema — fact and dimension tables
- Airflow DAG — 5 tasks scheduled daily at 6AM
- Tableau KPI dashboard

### 👥 Employee ETL Masking Pipeline
- PII masking using Cloud Data Fusion Wrangler
- 5 fields masked — SSN, Email, Phone, Salary, Date of Birth
- Google Cloud Storage data lake
- Looker Studio dashboard

## Tech Stack
Python • Flask • BigQuery • Cloud Data Fusion • GCS • Apache Airflow • Tableau • Looker Studio • GitHub

## Features
- Live data from BigQuery
- Search and filter transactions
- Export to CSV
- Light/Dark mode
- Real-time fraud alert ticker
- Pipeline health monitoring