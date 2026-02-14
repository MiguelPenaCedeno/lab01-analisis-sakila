import os
from flask import Flask, request, render_template_string
from sqlalchemy import create_engine, text

DATABASE_URL = os.environ.get("DATABASE_URL", 
"postgresql+psycopg2://postgres:1234@db:5432/sakila")

engine = create_engine(DATABASE_URL, pool_pre_ping=True, future=True)

app = Flask(__name__)

HTML = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8"/>
  <title>Sakila DVD Rental - Lab01</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 24px; background: #f5f5f5; }
    h1 { color: #333; }
    .box { 
      border: 1px solid #ddd; 
      padding: 16px; 
      margin-bottom: 16px; 
      border-radius: 8px; 
      background: white;
    }
    button { 
      padding: 8px 16px; 
      background: #007bff; 
      color: white; 
      border: none; 
      border-radius: 4px; 
      cursor: pointer;
      margin-right: 8px;
    }
    button:hover { background: #0056b3; }
    table { 
      border-collapse: collapse; 
      width: 100%; 
      margin-top: 10px; 
      font-size: 14px;
    }
    th, td { 
      border: 1px solid #ddd; 
      padding: 8px; 
      text-align: left; 
    }
    th { background: #007bff; color: white; }
    tr:nth-child(even) { background: #f9f9f9; }
    .muted { color: #666; font-size: 14px; }
    .count { color: #007bff; font-weight: bold; }
  </style>
</head>
<body>
  <h1>🎬 Sakila DVD Rental Store - Laboratorio 1</h1>
  <p class="muted">Consultas de negocio sobre la base de datos Sakila</p>
  
  <div class="box">
    <h2>Consultas de Negocio</h2>
    <form method="get" action="/">
      <button type="submit" name="query" value="q1">Query 1: Películas más alquiladas por categoría</button>
      <button type="submit" name="query" value="q2">Query 2: Clientes con gasto superior al promedio</button>
      <button type="submit" name="query" value="q3">Query 3: Películas sobre promedio de categoría</button>
      <button type="submit" name="query" value="q4">Query 4: Clientes Mayo pero no Junio 2005</button>
    </form>
    
    {% if query == "q1" %}
      <h3>📊 Películas con más alquileres por categoría</h3>
      <p class="muted">Muestra la película más alquilada de cada categoría</p>
      <table>
        <tr>
          <th>Film ID</th>
          <th>Título</th>
          <th>Categoría</th>
          <th>Total Alquileres</th>
        </tr>
        {% for r in results %}
          <tr>
            <td>{{ r.film_id }}</td>
            <td>{{ r.title }}</td>
            <td>{{ r.category }}</td>
            <td class="count">{{ r.rental_count }}</td>
          </tr>
        {% endfor %}
      </table>
      <p class="muted">Total de categorías: {{ results|length }}</p>
    {% endif %}
    
    {% if query == "q2" %}
      <h3>💰 Clientes con gasto superior al promedio</h3>
      <p class="muted">Clientes cuyo gasto total supera el promedio general</p>
      <table>
        <tr>
          <th>Customer ID</th>
          <th>Nombre</th>
          <th>Apellido</th>
          <th>Email</th>
          <th>Total Gastado ($)</th>
        </tr>
        {% for r in results %}
          <tr>
            <td>{{ r.customer_id }}</td>
            <td>{{ r.first_name }}</td>
            <td>{{ r.last_name }}</td>
            <td>{{ r.email }}</td>
            <td class="count">${{ "%.2f"|format(r.total_spent) }}</td>
          </tr>
        {% endfor %}
      </table>
      <p class="muted">Total de clientes: {{ results|length }}</p>
    {% endif %}
    
    {% if query == "q3" %}
      <h3>🎯 Películas más alquiladas que el promedio de su categoría</h3>
      <p class="muted">Películas con alquileres superiores al promedio de su categoría</p>
      <table>
        <tr>
          <th>Film ID</th>
          <th>Título</th>
          <th>Categoría</th>
          <th>Alquileres</th>
          <th>Promedio Categoría</th>
        </tr>
        {% for r in results %}
          <tr>
            <td>{{ r.film_id }}</td>
            <td>{{ r.title }}</td>
            <td>{{ r.category }}</td>
            <td class="count">{{ r.rental_count }}</td>
            <td>{{ "%.2f"|format(r.avg_rentals) }}</td>
          </tr>
        {% endfor %}
      </table>
      <p class="muted">Total de películas: {{ results|length }}</p>
    {% endif %}
    
    {% if query == "q4" %}
  <h3>📅 Clientes Mayo 2005 pero NO Junio 2005</h3>
  <p class="muted">Clientes que alquilaron en mayo pero no en junio de 2005</p>

      <table>
        <tr>
          <th>Customer ID</th>
          <th>Nombre</th>
          <th>Apellido</th>
          <th>Email</th>
        </tr>
        {% for r in results %}
          <tr>
            <td>{{ r.customer_id }}</td>
            <td>{{ r.first_name }}</td>
            <td>{{ r.last_name }}</td>
            <td>{{ r.email }}</td>
          </tr>
        {% endfor %}
      </table>
      <p class="muted">Total de clientes: {{ results|length }}</p>
    {% endif %}
    
    {% if not query %}
      <p class="muted">Selecciona una consulta arriba para ver los resultados.</p>
    {% endif %}
  </div>

</body>
</html>
"""

# Queries SQL
QUERIES = {
    "q1": """
        WITH rental_counts AS (
            SELECT 
                f.film_id,
                f.title,
                c.name AS category,
                COUNT(r.rental_id) AS rental_count,
                RANK() OVER (PARTITION BY c.name ORDER BY COUNT(r.rental_id) DESC) AS rank_in_category
            FROM film f
            INNER JOIN film_category fc ON f.film_id = fc.film_id
            INNER JOIN category c ON fc.category_id = c.category_id
            INNER JOIN inventory i ON f.film_id = i.film_id
            INNER JOIN rental r ON i.inventory_id = r.inventory_id
            GROUP BY f.film_id, f.title, c.name
        )
        SELECT film_id, title, category, rental_count
        FROM rental_counts
        WHERE rank_in_category = 1
        ORDER BY category;
    """,
    "q2": """
        WITH customer_spending AS (
            SELECT 
                c.customer_id,
                c.first_name,
                c.last_name,
                c.email,
                SUM(p.amount) AS total_spent
            FROM customer c
            INNER JOIN payment p ON c.customer_id = p.customer_id
            GROUP BY c.customer_id, c.first_name, c.last_name, c.email
        )
        SELECT 
            customer_id,
            first_name,
            last_name,
            email,
            total_spent
        FROM customer_spending
        WHERE total_spent > (SELECT AVG(total_spent) FROM customer_spending)
        ORDER BY total_spent DESC;
    """,
    "q3": """
        WITH category_averages AS (
            SELECT 
                c.category_id,
                c.name AS category,
                AVG(rental_count) AS avg_rentals
            FROM (
                SELECT 
                    fc.category_id,
                    f.film_id,
                    COUNT(r.rental_id) AS rental_count
                FROM film f
                INNER JOIN film_category fc ON f.film_id = fc.film_id
                INNER JOIN inventory i ON f.film_id = i.film_id
                INNER JOIN rental r ON i.inventory_id = r.inventory_id
                GROUP BY fc.category_id, f.film_id
            ) film_rentals
            INNER JOIN category c ON film_rentals.category_id = c.category_id
            GROUP BY c.category_id, c.name
        ),
        film_rental_counts AS (
            SELECT 
                f.film_id,
                f.title,
                c.name AS category,
                COUNT(r.rental_id) AS rental_count
            FROM film f
            INNER JOIN film_category fc ON f.film_id = fc.film_id
            INNER JOIN category c ON fc.category_id = c.category_id
            INNER JOIN inventory i ON f.film_id = i.film_id
            INNER JOIN rental r ON i.inventory_id = r.inventory_id
            GROUP BY f.film_id, f.title, c.name
        )
        SELECT 
            frc.film_id,
            frc.title,
            frc.category,
            frc.rental_count,
            ca.avg_rentals
        FROM film_rental_counts frc
        INNER JOIN category_averages ca ON frc.category = ca.category
        WHERE frc.rental_count > ca.avg_rentals
        ORDER BY frc.category, frc.rental_count DESC;
    """,
            "q4": """
        WITH mayo_customers AS (
            SELECT DISTINCT customer_id
            FROM rental
            WHERE rental_date >= '2005-05-01' AND rental_date < '2005-06-01'
        ),
        junio_customers AS (
            SELECT DISTINCT customer_id
            FROM rental
            WHERE rental_date >= '2005-06-01' AND rental_date < '2005-07-01'
        )
        SELECT 
            c.customer_id,
            c.first_name,
            c.last_name,
            c.email
        FROM customer c
        INNER JOIN mayo_customers m ON c.customer_id = m.customer_id
        LEFT JOIN junio_customers j ON c.customer_id = j.customer_id
        WHERE j.customer_id IS NULL
        ORDER BY c.customer_id;
    """


}

@app.get("/")
def index():
    query = request.args.get("query", "")
    results = []
    
    if query in QUERIES:
        with engine.connect() as conn:
            results = conn.execute(text(QUERIES[query])).mappings().all()
    
    return render_template_string(HTML, query=query, results=results)

@app.get("/health")
def health():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "ok"}
    except Exception as e:
        return {"status": "error", "detail": str(e)}, 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
