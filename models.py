from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Customer(db.Model):

    __tablename__ = "customers"

    id = db.Column(db.Integer, primary_key=True)

    customer_id = db.Column(db.Integer)
    age = db.Column(db.Integer)
    city = db.Column(db.String(100))
    product = db.Column(db.String(100))
    price = db.Column(db.Float)
    visit_count = db.Column(db.Integer)
    purchased = db.Column(db.String(20))