"""
Dashboard routes
"""

from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required
from datetime import datetime, timedelta
from sqlalchemy import func
from app import db
from app.models import Attack, HoneypotStatus

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@login_required
def index():
    # Get statistics
    total_attacks = Attack.query.count()
    unique_ips = db.session.query(func.count(func.distinct(Attack.source_ip))).scalar()
    
    # Get attacks from last 24 hours
    last_24h = datetime.utcnow() - timedelta(hours=24)
    recent_attacks = Attack.query.filter(Attack.timestamp >= last_24h).count()
    
    # Get top attackers
    top_attackers = db.session.query(
        Attack.source_ip,
        func.count(Attack.id).label('count')
    ).group_by(Attack.source_ip).order_by(func.count(Attack.id).desc()).limit(10).all()
    
    # Get top targeted ports
    top_ports = db.session.query(
        Attack.destination_port,
        func.count(Attack.id).label('count')
    ).group_by(Attack.destination_port).order_by(func.count(Attack.id).desc()).limit(10).all()
    
    # Get honeypot statuses
    honeypots = HoneypotStatus.query.all()
    
    return render_template('dashboard.html',
                         total_attacks=total_attacks,
                         unique_ips=unique_ips,
                         recent_attacks=recent_attacks,
                         top_attackers=top_attackers,
                         top_ports=top_ports,
                         honeypots=honeypots)

@dashboard_bp.route('/attacks/recent')
@login_required
def recent_attacks():
    limit = request.args.get('limit', 50, type=int)
    attacks = Attack.query.order_by(Attack.timestamp.desc()).limit(limit).all()
    return jsonify([attack.to_dict() for attack in attacks])
