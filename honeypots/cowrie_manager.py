"""
Cowrie honeypot manager
"""

import os
import subprocess
import json
from datetime import datetime
from pathlib import Path

class CowrieManager:
    def __init__(self, cowrie_path='/home/cowrie/cowrie'):
        self.cowrie_path = Path(cowrie_path)
        self.log_path = self.cowrie_path / 'var' / 'log' / 'cowrie'
        
    def is_running(self):
        """Check if Cowrie is running"""
        try:
            result = subprocess.run(
                ['pgrep', '-f', 'cowrie'],
                capture_output=True,
                text=True
            )
            return result.returncode == 0
        except Exception:
            return False
    
    def start(self):
        """Start Cowrie honeypot"""
        if self.is_running():
            return True, "Cowrie is already running"
        
        try:
            result = subprocess.run(
                ['id', 'cowrie'],
                capture_output=True
            )
            
            if result.returncode != 0:
                return False, "Cowrie user does not exist"
            
            cmd = f"sudo -u cowrie {self.cowrie_path}/bin/cowrie start"
            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                return True, "Cowrie started successfully"
            else:
                return False, f"Failed to start Cowrie: {result.stderr}"
                
        except Exception as e:
            return False, f"Error starting Cowrie: {str(e)}"
    
    def stop(self):
        """Stop Cowrie honeypot"""
        if not self.is_running():
            return True, "Cowrie is not running"
        
        try:
            cmd = f"sudo -u cowrie {self.cowrie_path}/bin/cowrie stop"
            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                return True, "Cowrie stopped successfully"
            else:
                return False, f"Failed to stop Cowrie: {result.stderr}"
                
        except Exception as e:
            return False, f"Error stopping Cowrie: {str(e)}"
    
    def get_recent_logs(self, limit=50):
        """Get recent log entries"""
        logs = []
        log_file = self.log_path / 'cowrie.json'
        
        if not log_file.exists():
            return logs
        
        try:
            with open(log_file, 'r') as f:
                lines = f.readlines()
                
            for line in lines[-limit:]:
                try:
                    log_entry = json.loads(line)
                    logs.append(log_entry)
                except json.JSONDecodeError:
                    continue
                    
        except Exception as e:
            print(f"Error reading logs: {e}")
        
        return logs
    
    def get_statistics(self):
        """Get Cowrie statistics"""
        stats = {
            'total_connections': 0,
            'total_commands': 0,
            'unique_ips': set(),
            'top_usernames': {},
            'top_passwords': {}
        }
        
        logs = self.get_recent_logs(limit=1000)
        
        for entry in logs:
            event_id = entry.get('eventid', '')
            
            if event_id == 'cowrie.session.connect':
                stats['total_connections'] += 1
                src_ip = entry.get('src_ip', '')
                if src_ip:
                    stats['unique_ips'].add(src_ip)
            
            elif event_id == 'cowrie.command.input':
                stats['total_commands'] += 1
            
            elif event_id == 'cowrie.login.failed':
                username = entry.get('username', 'unknown')
                password = entry.get('password', 'unknown')
                
                stats['top_usernames'][username] = \
                    stats['top_usernames'].get(username, 0) + 1
                stats['top_passwords'][password] = \
                    stats['top_passwords'].get(password, 0) + 1
        
        stats['unique_ips'] = len(stats['unique_ips'])
        
        return stats

