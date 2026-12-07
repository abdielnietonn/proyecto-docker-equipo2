import os
import time

import pymysql
from flask import Flask, redirect, render_template_string, request, url_for

app = Flask(__name__)

DB_HOST = os.environ["DB_HOST"]
DB_PORT = int(os.environ.get("DB_PORT", "3306"))
DB_USER = os.environ["DB_USER"]
DB_PASSWORD = os.environ["DB_PASSWORD"]
DB_NAME = os.environ["DB_NAME"]


def get_conn():
    return pymysql.connect(
        host=DB_HOST, port=DB_PORT, user=DB_USER, password=DB_PASSWORD,
        database=DB_NAME, charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )


def init_db(intentos=15):
    for i in range(1, intentos + 1):
        try:
            conn = get_conn()
            with conn.cursor() as cur:
                cur.execute(
                    """CREATE TABLE IF NOT EXISTS productos (
                         sku       VARCHAR(30)  PRIMARY KEY,
                         nombre    VARCHAR(100) NOT NULL,
                         categoria VARCHAR(60)  NOT NULL,
                         cantidad  INT          NOT NULL DEFAULT 0
                       )"""
                )
            conn.commit()
            conn.close()
            print("Base de datos lista.", flush=True)
            return
        except pymysql.MySQLError as e:
            print(f"[intento {i}/{intentos}] BD no disponible: {e}", flush=True)
            time.sleep(2)
    raise SystemExit("No se pudo conectar a la base de datos.")


PAGINA = """
<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Inventario</title></head>
<body style="font-family:sans-serif;max-width:800px;margin:2rem auto">
<h1>Inventario de productos</h1>
{% if error %}<p style="color:#b00020">{{ error }}</p>{% endif %}
<form method="post" action="{{ url_for('crear') }}">
  <input name="sku" placeholder="Código SKU" required>
  <input name="nombre" placeholder="Nombre del artículo" required>
  <input name="categoria" placeholder="Categoría" required>
  <input name="cantidad" type="number" min="0" placeholder="Cantidad" required>
  <button type="submit">Registrar</button>
</form>
<h2>Productos registrados ({{ productos|length }})</h2>
<table border="1" cellpadding="6" style="border-collapse:collapse;width:100%">
 <tr><th>SKU</th><th>Nombre</th><th>Categoría</th><th>Cantidad</th></tr>
 {% for p in productos %}
 <tr><td>{{ p.sku }}</td><td>{{ p.nombre }}</td><td>{{ p.categoria }}</td><td>{{ p.cantidad }}</td></tr>
 {% else %}
 <tr><td colspan="4">Sin registros todavía.</td></tr>
 {% endfor %}
</table>
</body></html>
"""


@app.get("/")
def index():
    error = request.args.get("error")
    try:
        conn = get_conn()
        with conn.cursor() as cur:
            cur.execute("SELECT sku, nombre, categoria, cantidad FROM productos ORDER BY sku")
            productos = cur.fetchall()
        conn.close()
    except pymysql.MySQLError as e:
        return render_template_string(PAGINA, productos=[], error=f"Sin conexión con la BD: {e}"), 503
    return render_template_string(PAGINA, productos=productos, error=error)


@app.post("/crear")
def crear():
    sku = request.form["sku"].strip()
    try:
        conn = get_conn()
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO productos (sku, nombre, categoria, cantidad) VALUES (%s, %s, %s, %s)",
                (sku, request.form["nombre"].strip(), request.form["categoria"].strip(),
                 int(request.form["cantidad"])),
            )
        conn.commit()
        conn.close()
    except pymysql.err.IntegrityError:
        return redirect(url_for("index", error=f"El SKU {sku} ya existe."))
    except (ValueError, pymysql.MySQLError) as e:
        return redirect(url_for("index", error=f"No se pudo registrar: {e}"))
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)

