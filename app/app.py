from flask import Flask, request, render_template_string
import psycopg2, os
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
metrics = PrometheusMetrics(app)

DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")

def db_conn():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )

HTML = """
<h2>Student App</h2>
<form method="post">
Name: <input name="name">
Age: <input name="age">
<button>Add</button>
</form>
<hr>
<ul>
{% for s in students %}
<li>{{ s[1] }} - {{ s[2] }}</li>
{% endfor %}
</ul>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    conn = db_conn()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS students (
      id SERIAL PRIMARY KEY,
      name TEXT,
      age INT
    )
    """)
    conn.commit()

    if request.method == "POST":
        cur.execute(
            "INSERT INTO students (name, age) VALUES (%s,%s)",
            (request.form["name"], request.form["age"])
        )
        conn.commit()

    cur.execute("SELECT * FROM students")
    students = cur.fetchall()

    cur.close()
    conn.close()
    return render_template_string(HTML, students=students)

@app.route("/health")
def health():
    return {"status": "UP"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

