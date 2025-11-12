#!/usr/bin/env python3
"""
Main entry point for the Honeypot Platform
"""

import sys
import os
import argparse
from app import create_app, db
from app.models import User
from werkzeug.security import generate_password_hash

def init_database(app):
    """Initialize the database and create default admin user"""
    with app.app_context():
        db.create_all()
        
        # Check if admin user exists
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                password=generate_password_hash('HoneyP0t@2024')
            )
            db.session.add(admin)
            db.session.commit()
            print("✓ Default admin user created")
            print("  Username: admin")
            print("  Password: HoneyP0t@2024")
            print("  ⚠️  CHANGE THIS PASSWORD IMMEDIATELY!")
        else:
            print("✓ Admin user already exists")

def main():
    parser = argparse.ArgumentParser(description='Honeypot Platform')
    parser.add_argument('--init-db', action='store_true', 
                       help='Initialize database')
    parser.add_argument('--port', type=int, default=5000,
                       help='Port to run on (default: 5000)')
    parser.add_argument('--host', default='0.0.0.0',
                       help='Host to bind to (default: 0.0.0.0)')
    
    args = parser.parse_args()
    
    # Create Flask app
    app = create_app()
    
    # Initialize database if requested
    if args.init_db:
        print("Initializing database...")
        init_database(app)
        print("Database initialized successfully!")
        return 0
    
    # Check if running as root
    if os.geteuid() != 0:
        print("⚠️  WARNING: Not running as root.")
        print("   Honeypots may not work on privileged ports.")
        print("   Run with: sudo python3 run.py")
        print()
    
    # Start the application
    print("="*50)
    print("Starting Honeypot Platform")
    print("="*50)
    print(f"Dashboard: http://{args.host}:{args.port}")
    print("Press CTRL+C to stop")
    print("="*50)
    
    try:
        app.run(
            host=args.host,
            port=args.port,
            debug=False,
            threaded=True
        )
    except KeyboardInterrupt:
        print("\nShutting down...")
        return 0
    except Exception as e:
        print(f"Error: {e}")
        return 1

if __name__ == '__main__':
    sys.exit(main())
