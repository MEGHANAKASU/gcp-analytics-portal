from flask import Flask, render_template, jsonify
from google.cloud import bigquery
from datetime import datetime

app = Flask(__name__)

# ── CONFIG ──────────────────────────────────────────
SCHWAB_PROJECT = "proven-signal-489915-s0"
EMPLOYEE_PROJECT = "crested-polygon-490400-s2"

schwab_client = bigquery.Client(project=SCHWAB_PROJECT)
employee_client = bigquery.Client(project=EMPLOYEE_PROJECT)

# ── HOME ─────────────────────────────────────────────
@app.route("/")
def home():
    return render_template("index.html")

# ── FRAUD ANALYTICS ──────────────────────────────────
@app.route("/fraud")
def fraud():
    return render_template("fraud.html")

@app.route("/api/fraud/kpis")
def fraud_kpis():
    query = """
        SELECT
            COUNT(*) as total_transactions,
            COUNTIF(status = 'flagged') as flagged_transactions,
            ROUND(SUM(amount), 2) as total_fraud_amount,
            COUNTIF(risk_level = 'Critical') as critical_risk
        FROM `proven-signal-489915-s0.schwab_fraud_dataset.fact_fraud_transactions`
    """
    results = schwab_client.query(query).result()
    for row in results:
        return jsonify({
            "total_transactions": row.total_transactions,
            "flagged_transactions": row.flagged_transactions,
            "total_fraud_amount": f"${row.total_fraud_amount:,.0f}",
            "critical_risk": row.critical_risk
        })

@app.route("/api/fraud/by_channel")
def fraud_by_channel():
    query = """
        SELECT channel, COUNT(*) as count, ROUND(SUM(amount), 2) as total_amount
        FROM `proven-signal-489915-s0.schwab_fraud_dataset.fact_fraud_transactions`
        WHERE status = 'flagged'
        GROUP BY channel ORDER BY total_amount DESC
    """
    results = schwab_client.query(query).result()
    data = [{"channel": row.channel, "count": row.count, "total_amount": row.total_amount} for row in results]
    return jsonify(data)

@app.route("/api/fraud/by_risk")
def fraud_by_risk():
    query = """
        SELECT risk_level, COUNT(*) as count
        FROM `proven-signal-489915-s0.schwab_fraud_dataset.fact_fraud_transactions`
        GROUP BY risk_level ORDER BY count DESC
    """
    results = schwab_client.query(query).result()
    data = [{"risk_level": row.risk_level, "count": row.count} for row in results]
    return jsonify(data)

@app.route("/api/fraud/by_pattern")
def fraud_by_pattern():
    query = """
        SELECT velocity_flag, COUNT(*) as count
        FROM `proven-signal-489915-s0.schwab_fraud_dataset.fact_fraud_transactions`
        GROUP BY velocity_flag ORDER BY count DESC
    """
    results = schwab_client.query(query).result()
    data = [{"pattern": row.velocity_flag, "count": row.count} for row in results]
    return jsonify(data)

@app.route("/api/fraud/recent")
def fraud_recent():
    query = """
        SELECT transaction_id, customer_id, amount, channel,
               fraud_score, status, risk_level, velocity_flag, transaction_date
        FROM `proven-signal-489915-s0.schwab_fraud_dataset.fact_fraud_transactions`
        WHERE status = 'flagged'
        ORDER BY fraud_score DESC LIMIT 10
    """
    results = schwab_client.query(query).result()
    data = [{
        "transaction_id": row.transaction_id,
        "customer_id": row.customer_id,
        "amount": f"${row.amount:,.2f}",
        "channel": row.channel,
        "fraud_score": row.fraud_score,
        "status": row.status,
        "risk_level": row.risk_level,
        "pattern": row.velocity_flag,
        "date": str(row.transaction_date)
    } for row in results]
    return jsonify(data)

# ── EMPLOYEE ANALYTICS ───────────────────────────────
@app.route("/employees")
def employees():
    return render_template("employees.html")

@app.route("/api/employees/kpis")
def employee_kpis():
    query = """
        SELECT
            COUNT(*) as total_employees,
            COUNTIF(employment_status = 'Active') as active_employees,
            COUNTIF(employment_status = 'Inactive') as inactive_employees,
            COUNTIF(employment_status = 'On Leave') as on_leave
        FROM `crested-polygon-490400-s2.employee_etl_dataset.masked_employees`
    """
    results = employee_client.query(query).result()
    for row in results:
        return jsonify({
            "total_employees": row.total_employees,
            "active_employees": row.active_employees,
            "inactive_employees": row.inactive_employees,
            "on_leave": row.on_leave
        })

@app.route("/api/employees/by_department")
def employees_by_department():
    query = """
        SELECT department, COUNT(*) as count
        FROM `crested-polygon-490400-s2.employee_etl_dataset.masked_employees`
        GROUP BY department ORDER BY count DESC
    """
    results = employee_client.query(query).result()
    data = [{"department": row.department, "count": row.count} for row in results]
    return jsonify(data)

@app.route("/api/employees/by_performance")
def employees_by_performance():
    query = """
        SELECT performance_rating, COUNT(*) as count
        FROM `crested-polygon-490400-s2.employee_etl_dataset.masked_employees`
        GROUP BY performance_rating ORDER BY count DESC
    """
    results = employee_client.query(query).result()
    data = [{"rating": row.performance_rating, "count": row.count} for row in results]
    return jsonify(data)

@app.route("/api/employees/recent")
def employees_recent():
    query = """
        SELECT employee_id, first_name, last_name, department,
               job_title, location, employment_status, performance_rating,
               ssn, email, phone, salary
        FROM `crested-polygon-490400-s2.employee_etl_dataset.masked_employees`
        LIMIT 10
    """
    results = employee_client.query(query).result()
    data = [{
        "employee_id": row.employee_id,
        "name": f"{row.first_name} {row.last_name}",
        "department": row.department,
        "job_title": row.job_title,
        "location": row.location,
        "status": row.employment_status,
        "performance": row.performance_rating,
        "ssn": row.ssn,
        "email": row.email,
        "phone": row.phone,
        "salary": row.salary
    } for row in results]
    return jsonify(data)

# ── PIPELINE STATUS ───────────────────────────────────
@app.route("/pipeline")
def pipeline():
    return render_template("pipeline.html")
@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/api/pipeline/status")
def pipeline_status():
    # Schwab pipeline stats
    schwab_query = """
        SELECT COUNT(*) as total, COUNTIF(status='flagged') as flagged,
               MAX(ingested_at) as last_run
        FROM `proven-signal-489915-s0.schwab_fraud_dataset.fact_fraud_transactions`
    """
    schwab_results = schwab_client.query(schwab_query).result()
    schwab_data = {}
    for row in schwab_results:
        schwab_data = {
            "total": row.total,
            "flagged": row.flagged,
            "last_run": str(row.last_run)[:19] if row.last_run else "N/A"
        }

    # Employee pipeline stats
    emp_query = """
        SELECT COUNT(*) as total,
               COUNTIF(employment_status='Active') as active
        FROM `crested-polygon-490400-s2.employee_etl_dataset.masked_employees`
    """
    emp_results = employee_client.query(emp_query).result()
    emp_data = {}
    for row in emp_results:
        emp_data = {
            "total": row.total,
            "active": row.active
        }

    return jsonify({
        "schwab": {
            "name": "Schwab Fraud Analytics Pipeline",
            "status": "✅ Healthy",
            "total_records": schwab_data.get("total", 0),
            "flagged_records": schwab_data.get("flagged", 0),
            "dlq_records": 10,
            "dq_checks": 5,
            "last_run": schwab_data.get("last_run", "N/A"),
            "tools": "Python + BigQuery + Tableau + Airflow"
        },
        "employee": {
            "name": "Employee ETL Masking Pipeline",
            "status": "✅ Healthy",
            "total_records": emp_data.get("total", 0),
            "active_employees": emp_data.get("active", 0),
            "masked_fields": 5,
            "last_run": datetime.now().strftime("%Y-%m-%d"),
            "tools": "Cloud Data Fusion + GCS + Wrangler + BigQuery + Looker Studio"
        }
    })

if __name__ == "__main__":
    app.run(debug=True, port=5000)