"""
Log parsing utilities
"""

import json
from datetime import datetime
from app import db
from app.models import Attack

class LogParser:
    @staticmethod
    def parse_cowrie_log(log_entry):
        """Parse a Cowrie log entry and create Attack record"""
        try:
            event_id = log_entry.get('eventid', '')
            
            if event_id in ['cowrie.session.connect', 'cowrie.login.failed', 
                           'cowrie.login.success', 'cowrie.command.input']:
                
                attack = Attack(
                    source_ip=log_entry.get('src_ip', 'unknown'),
                    source_port=log_entry.get('src_port', 0),
                    destination_port=log_entry.get('dst_port', 2222),
                    honeypot_type='cowrie',
                    attack_type=event_id.replace('cowrie.', ''),
                    protocol='ssh',
                    username_attempted=log_entry.get('username', ''),
                    password_attempted=log_entry.get('password', ''),
                    commands_executed=log_entry.get('input', ''),
                    timestamp=datetime.fromisoformat(log_entry.get('timestamp', ''))
                )
                
                db.session.add(attack)
                db.session.commit()
                
                return True
                
        except Exception as e:
            print(f"Error parsing log: {e}")
            db.session.rollback()
            
        return False
    
    @staticmethod
    def import_cowrie_logs(log_file_path):
        """Import Cowrie logs from JSON file"""
        count = 0
        
        try:
            with open(log_file_path, 'r') as f:
                for line in f:
                    try:
                        log_entry = json.loads(line)
                        if LogParser.parse_cowrie_log(log_entry):
                            count += 1
                    except json.JSONDecodeError:
                        continue
        except Exception as e:
            print(f"Error importing logs: {e}")
        
        return count

