"""
API endpoints
"""

from flask import Blueprint, jsonify, request
from flask_login import login_required
from datetime import datetime, timedelta
from app.models import Attack, HoneypotStatus

api_bp = Blueprint('api', __name__)

@api_bp.route('/stats')
@login_required
def get_stats():
    """Get overall statistics"""
    total_attacks = Attack.query.count()
    
    last_24h = datetime.utcnow() - timedelta(hours=24)
    attacks_24h = Attack.query.filter(Attack.timestamp >= last_24h).count()
    
    last_hour = datetime.utcnow() - timedelta(hours=1)
    attacks_hour = Attack.query.filter(Attack.timestamp >= last_hour).count()
    
    return jsonify({
        'total_attacks': total_attacks,
        'attacks_24h': attacks_24h,
        'attacks_hour': attacks_hour,
        'timestamp': datetime.utcnow().isoformat()
    })

@api_bp.route('/attacks')
@login_required
def get_attacks():
    """Get attack list"""
    limit = request.args.get('limit', 50, type=int)
    offset = request.args.get('offset', 0, type=int)
    
    attacks = Attack.query.order_by(Attack.timestamp.desc())\
        .limit(limit).offset(offset).all()
    
    return jsonify({
        'attacks': [attack.to_dict() for attack in attacks],
        'total': Attack.query.count()
    })

@api_bp.route('/honeypots/status')
@login_required
def get_honeypot_status():
    """Get status of all honeypots"""
    honeypots = HoneypotStatus.query.all()
    
    return jsonify({
        'honeypots': [{
            'name': h.name,
            'status': h.status,
            'last_updated': h.last_updated.isoformat(),
            'total_connections': h.total_connections,
            'uptime': h.uptime
        } for h in honeypots]
    })
