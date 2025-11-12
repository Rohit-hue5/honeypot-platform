"""
Database models
"""

from datetime import datetime
from flask_login import UserMixin
from app import db

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    def __repr__(self):
        return f'<User {self.username}>'

class Attack(db.Model):
    __tablename__ = 'attacks'
    
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    source_ip = db.Column(db.String(45), nullable=False, index=True)
    source_port = db.Column(db.Integer)
    destination_port = db.Column(db.Integer, index=True)
    honeypot_type = db.Column(db.String(50), nullable=False, index=True)
    attack_type = db.Column(db.String(100))
    protocol = db.Column(db.String(20))
    payload = db.Column(db.Text)
    username_attempted = db.Column(db.String(100))
    password_attempted = db.Column(db.String(100))
    commands_executed = db.Column(db.Text)
    country = db.Column(db.String(50))
    
    def __repr__(self):
        return f'<Attack {self.source_ip} -> {self.destination_port}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'source_ip': self.source_ip,
            'source_port': self.source_port,
            'destination_port': self.destination_port,
            'honeypot_type': self.honeypot_type,
            'attack_type': self.attack_type,
            'protocol': self.protocol,
            'username': self.username_attempted,
            'country': self.country
        }

class HoneypotStatus(db.Model):
    __tablename__ = 'honeypot_status'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    status = db.Column(db.String(20), nullable=False)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow)
    total_connections = db.Column(db.Integer, default=0)
    uptime = db.Column(db.Integer, default=0)
    
    def __repr__(self):
        return f'<HoneypotStatus {self.name}: {self.status}>'
