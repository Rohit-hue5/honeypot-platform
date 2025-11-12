"""
Configuration settings for the Honeypot Platform
"""

import os
from datetime import timedelta

class Config:
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///honeypot.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Session settings
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)
    SESSION_COOKIE_SECURE = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Honeypot settings
    COWRIE_ENABLED = True
    COWRIE_PATH = '/home/cowrie/cowrie'
    COWRIE_LOG_PATH = '/home/cowrie/cowrie/var/log/cowrie'
    COWRIE_SSH_PORT = 2222
    COWRIE_TELNET_PORT = 2223
    
    # Network honeypot settings
    NETWORK_HONEYPOT_ENABLED = True
    MONITORED_PORTS = [21, 23, 25, 80, 443, 3306, 5432, 8080]
    
    # Wireless settings
    WIRELESS_ENABLED = True
    WIRELESS_INTERFACE = 'wlan0'
    MONITOR_MODE_INTERFACE = 'wlan0mon'
    FAKE_AP_ENABLED = False
    
    # Logging
    LOG_DIR = 'logs'
    LOG_FILE = os.path.join(LOG_DIR, 'honeypot.log')
    MAX_LOG_SIZE = 10 * 1024 * 1024
    
    # API settings
    API_ENABLED = True
    API_RATE_LIMIT = '100 per hour'
