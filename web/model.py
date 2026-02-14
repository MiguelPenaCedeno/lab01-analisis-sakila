from sqlalchemy import Column, Integer, SmallInteger, String, Numeric, Date, DateTime, Text, ForeignKey, Table
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()

# Tablas principales para las consultas
class Category(Base):
    __tablename__ = 'category'
    category_id = Column(SmallInteger, primary_key=True)
    name = Column(String(25), nullable=False)
    last_update = Column(DateTime)

class Film(Base):
    __tablename__ = 'film'
    film_id = Column(SmallInteger, primary_key=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    release_year = Column(Integer)
    language_id = Column(SmallInteger, nullable=False)
    rental_duration = Column(SmallInteger, default=3)
    rental_rate = Column(Numeric(4, 2), default=4.99)
    length = Column(SmallInteger)
    replacement_cost = Column(Numeric(5, 2), default=19.99)
    rating = Column(String(10))
    last_update = Column(DateTime)

class FilmCategory(Base):
    __tablename__ = 'film_category'
    film_id = Column(SmallInteger, ForeignKey('film.film_id'), primary_key=True)
    category_id = Column(SmallInteger, ForeignKey('category.category_id'), primary_key=True)
    last_update = Column(DateTime)

class Inventory(Base):
    __tablename__ = 'inventory'
    inventory_id = Column(Integer, primary_key=True)
    film_id = Column(SmallInteger, ForeignKey('film.film_id'), nullable=False)
    store_id = Column(SmallInteger, nullable=False)
    last_update = Column(DateTime)

class Rental(Base):
    __tablename__ = 'rental'
    rental_id = Column(Integer, primary_key=True)
    rental_date = Column(DateTime, nullable=False)
    inventory_id = Column(Integer, ForeignKey('inventory.inventory_id'), nullable=False)
    customer_id = Column(SmallInteger, ForeignKey('customer.customer_id'), nullable=False)
    return_date = Column(DateTime)
    staff_id = Column(SmallInteger, nullable=False)
    last_update = Column(DateTime)

class Customer(Base):
    __tablename__ = 'customer'
    customer_id = Column(SmallInteger, primary_key=True)
    store_id = Column(SmallInteger, nullable=False)
    first_name = Column(String(45), nullable=False)
    last_name = Column(String(45), nullable=False)
    email = Column(String(50))
    address_id = Column(SmallInteger, nullable=False)
    active = Column(SmallInteger, default=1)
    create_date = Column(Date, nullable=False)
    last_update = Column(DateTime)

class Payment(Base):
    __tablename__ = 'payment'
    payment_id = Column(SmallInteger, primary_key=True)
    customer_id = Column(SmallInteger, ForeignKey('customer.customer_id'), nullable=False)
    staff_id = Column(SmallInteger, nullable=False)
    rental_id = Column(Integer, ForeignKey('rental.rental_id'))
    amount = Column(Numeric(5, 2), nullable=False)
    payment_date = Column(DateTime, nullable=False)
    last_update = Column(DateTime)
