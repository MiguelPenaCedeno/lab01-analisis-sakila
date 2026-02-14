from sqlalchemy import func, and_, or_
from sqlalchemy.orm import Session
from model import Category, Film, FilmCategory, Inventory, Rental, Customer, Payment

# Pregunta 1: Películas con más alquileres por categoría
def top_films_per_category(session: Session):
    """
    Retorna las películas más alquiladas de cada categoría.
    """
    # Subconsulta: total de rentas por película y categoría
    subq = (
        session.query(
            Category.name.label('category'),
            Film.title.label('title'),
            func.count(Rental.rental_id).label('num_rentals')
        )
        .join(FilmCategory, Category.category_id == FilmCategory.category_id)
        .join(Film, FilmCategory.film_id == Film.film_id)
        .join(Inventory, Film.film_id == Inventory.film_id)
        .join(Rental, Inventory.inventory_id == Rental.inventory_id)
        .group_by(Category.name, Film.title)
        .subquery()
    )
    
    # Subconsulta: máximo de rentas por categoría
    max_rentals = (
        session.query(
            subq.c.category,
            func.max(subq.c.num_rentals).label('max_rentals')
        )
        .group_by(subq.c.category)
        .subquery()
    )
    
    # Query final: películas con máximo de rentas por categoría
    results = (
        session.query(subq.c.category, subq.c.title, subq.c.num_rentals)
        .join(max_rentals, 
              and_(
                  subq.c.category == max_rentals.c.category,
                  subq.c.num_rentals == max_rentals.c.max_rentals
              ))
        .order_by(subq.c.category, subq.c.num_rentals.desc())
        .all()
    )
    
    return results

# Pregunta 2: Clientes con gasto > promedio
def customers_above_avg_spending(session: Session):
    """
    Retorna clientes cuyo gasto total es mayor al promedio.
    """
    # Subconsulta: gasto total por cliente
    customer_totals = (
        session.query(
            Customer.customer_id,
            Customer.first_name,
            Customer.last_name,
            func.sum(Payment.amount).label('total_spent')
        )
        .join(Payment, Customer.customer_id == Payment.customer_id)
        .group_by(Customer.customer_id, Customer.first_name, Customer.last_name)
        .subquery()
    )
    
    # Promedio de gasto
    avg_spent = session.query(func.avg(customer_totals.c.total_spent)).scalar()
    
    # Clientes por encima del promedio
    results = (
        session.query(customer_totals)
        .filter(customer_totals.c.total_spent > avg_spent)
        .order_by(customer_totals.c.total_spent.desc())
        .all()
    )
    
    return results, avg_spent

# Pregunta 3: Películas más alquiladas que el promedio de su categoría
def films_above_category_avg(session: Session):
    """
    Retorna películas con rentas mayores al promedio de su categoría.
    """
    # Subconsulta: rentas por película y categoría
    film_rentals = (
        session.query(
            Film.film_id,
            Film.title,
            Category.category_id,
            Category.name.label('category'),
            func.count(Rental.rental_id).label('num_rentals')
        )
        .join(FilmCategory, Film.film_id == FilmCategory.film_id)
        .join(Category, FilmCategory.category_id == Category.category_id)
        .join(Inventory, Film.film_id == Inventory.film_id)
        .join(Rental, Inventory.inventory_id == Rental.inventory_id)
        .group_by(Film.film_id, Film.title, Category.category_id, Category.name)
        .subquery()
    )
    
    # Promedio por categoría
    category_avg = (
        session.query(
            film_rentals.c.category_id,
            func.avg(film_rentals.c.num_rentals).label('avg_rentals')
        )
        .group_by(film_rentals.c.category_id)
        .subquery()
    )
    
    # Películas por encima del promedio
    results = (
        session.query(
            film_rentals.c.category,
            film_rentals.c.title,
            film_rentals.c.num_rentals
        )
        .join(category_avg, film_rentals.c.category_id == category_avg.c.category_id)
        .filter(film_rentals.c.num_rentals > category_avg.c.avg_rentals)
        .order_by(film_rentals.c.category, film_rentals.c.num_rentals.desc())
        .all()
    )
    
    return results

# Pregunta 4: Clientes Q3 2005 pero no Q1 2006 (ajustado a gap de datos)
def customers_q1_not_q2(session: Session):
    """
    Clientes que alquilaron en Q3 2005 (Jul-Sep) pero no en Q1 2006 (Ene-Feb).
    Nota: Sakila tiene un gap de datos entre Oct-Dic 2005.
    """
    from datetime import date
    
    # Clientes Q3 2005 (Julio-Sep)
    q1_customers = (
        session.query(Rental.customer_id.distinct())
        .filter(
            Rental.rental_date >= date(2005, 7, 1),
            Rental.rental_date < date(2005, 10, 1)
        )
        .subquery()
    )
    
    # Clientes Q1 2006 (Enero-Feb)
    q2_customers = (
        session.query(Rental.customer_id.distinct())
        .filter(
            Rental.rental_date >= date(2006, 1, 1),
            Rental.rental_date < date(2006, 3, 1)
        )
        .subquery()
    )
    
    # Clientes en Q3 2005 pero no en Q1 2006
    results = (
        session.query(
            Customer.customer_id,
            Customer.first_name,
            Customer.last_name
        )
        .filter(Customer.customer_id.in_(q1_customers))
        .filter(~Customer.customer_id.in_(q2_customers))
        .order_by(Customer.customer_id)
        .all()
    )
    
    return results
