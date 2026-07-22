from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'user'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    concert_request_points = db.Column(db.Integer, default=8)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}'


class Concert(db.Model):
    __tablename__ = 'concert'
    
    id = db.Column(db.Integer, primary_key=True)
    performer = db.Column(db.String(200))
    date = db.Column(db.DateTime)
    venue_id = db.Column(db.Integer, db.ForeignKey('venue.id'))
    venue = db.relationship('Venue')
    
class Venue(db.Model):
    __tablename__ = 'venue'
    
    id = db.Column(db.Integer, primary_key=True)
    capacity = db.Column(db.Integer)

class TicketRequest(db.Model):
    __tablename__ = 'ticket_request'

    id = db.Column(db.Integer, primary_key=True)
    weight = db.Column(db.Integer, nullable = False)
    ticket_qty = db.Column(db.Integer, nullable = False)
    fulfilled = db.Column(db.Boolean, default = False, nullable = False)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    user = db.relationship('User')
    concert_id = db.Column(db.Integer, db.ForeignKey('concert.id'))
    concert = db.relationship('Concert')