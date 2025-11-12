"""
Network monitoring honeypot
"""

import socket
import threading
import time
from datetime import datetime
from app import db
from app.models import Attack

class NetworkMonitor:
    def __init__(self, ports=[21, 23, 25, 80, 443, 3306, 8080]):
        self.ports = ports
        self.running = False
        self.sockets = []
        self.threads = []
        
    def start(self):
        """Start network monitoring"""
        if self.running:
            return True, "Network monitor already running"
        
        self.running = True
        
        for port in self.ports:
            try:
                thread = threading.Thread(
                    target=self._monitor_port,
                    args=(port,),
                    daemon=True
                )
                thread.start()
                self.threads.append(thread)
            except Exception as e:
                print(f"Error starting monitor on port {port}: {e}")
        
        return True, f"Monitoring {len(self.ports)} ports"
    
    def stop(self):
        """Stop network monitoring"""
        self.running = False
        
        for sock in self.sockets:
            try:
                sock.close()
            except:
                pass
        
        self.sockets = []
        return True, "Network monitor stopped"
    
    def _monitor_port(self, port):
        """Monitor a specific port"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind(('0.0.0.0', port))
            sock.listen(5)
            sock.settimeout(1.0)
            
            self.sockets.append(sock)
            
            print(f"Monitoring port {port}")
            
            while self.running:
                try:
                    conn, addr = sock.accept()
                    
                    # Log the connection attempt
                    self._log_connection(addr[0], addr[1], port)
                    
                    # Close immediately (low interaction)
                    conn.close()
                    
                except socket.timeout:
                    continue
                except Exception as e:
                    if self.running:
                        print(f"Error on port {port}: {e}")
                    break
            
            sock.close()
            
        except Exception as e:
            print(f"Failed to monitor port {port}: {e}")
    
    def _log_connection(self, src_ip, src_port, dst_port):
        """Log connection attempt to database"""
        try:
            attack = Attack(
                source_ip=src_ip,
                source_port=src_port,
                destination_port=dst_port,
                honeypot_type='network_monitor',
                attack_type='port_scan',
                protocol='tcp',
                timestamp=datetime.utcnow()
            )
            
            db.session.add(attack)
            db.session.commit()
            
            print(f"[{datetime.utcnow()}] Connection: {src_ip}:{src_port} -> port {dst_port}")
            
        except Exception as e:
            print(f"Error logging connection: {e}")
            db.session.rollback()
