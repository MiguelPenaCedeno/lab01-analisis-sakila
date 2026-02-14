# Lab 01: Análisis Sakila DVD Rental

**Estudiante:** Miguel Angel Peña Cedeño  
**Curso:** Analítica de Datos 2610  
**Fecha:** 13 feb 2026

---

## Esquema de BD

15 tablas en 4 grupos: geografía (country, city, address), negocio (store, staff, customer), películas (language, film, category, film_category, actor, film_actor), operaciones (inventory, rental, payment).

![Diagrama](./sakila_schema.png)

---

## Preguntas de Negocio

### 1. Películas con más alquileres por categoría

**Resultado:** 21 películas líderes en 21 categorías diferentes.

Ejemplos destacados:
- **Action:** SUSPECTS QUILLS (30 alquileres)
- **Animation:** JUGGLER HARDLY (32 alquileres)
- **Children:** ROBBERS JOON (31 alquileres)
- **Foreign:** ROCKETEER MOTHER (33 alquileres)
- **Travel:** BUCKET BROTHERHOOD (34 alquileres - la más alta)

**Análisis:** Estas películas tienen la mayor rotación en su categoría. Mantener stock alto y buscar títulos similares para compra.

---

### 2. Clientes con gasto superior al promedio

**Resultado:** 285 clientes gastan más que el promedio.

**Análisis:** Casi la mitad de la base de clientes. Son los que generan más ingresos. Implementar programa de fidelización: descuentos exclusivos, puntos, atención prioritaria.

---

### 3. Películas sobre promedio de su categoría

**Resultado:** Películas que destacan dentro de su género.

Top performers:
- SUSPECTS QUILLS (Action)
- JUGGLER HARDLY (Animation)
- ROBBERS JOON (Children)
- TIMBERLAND SKY (Classics)
- ZORRO ARK (Comedy)

**Análisis:** No solo populares en general, sobresalen vs otras de su tipo. Aumentar copias y usar en campañas de marketing.

---

### 4. Clientes mayo 2005 pero NO junio 2005

**Resultado:** 8 clientes (1.3% de 599 activos en mayo).

**Análisis:** Señal de abandono temprano. Contactar inmediatamente con ofertas personalizadas. Investigar causas para prevenir más pérdidas.

*Nota: Análisis mes a mes porque datos inician 24 mayo 2005.*

---

## Implementación

PostgreSQL 18 + Flask + Podman. Web en `localhost:8000`.

Usé Perplexity y Claude Sonnet 4.5 para optimizar queries SQL y ademas ayudarme a desplegar toda la base de datos ya que no he visto la materia.
