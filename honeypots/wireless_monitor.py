"""
Wireless monitoring for TP-Link Archer T2U Plus
"""

import subprocess
import threading
import time
from datetime import datetime
from scapy.all import *

class WirelessMonitor:
    def __init__(self, interface='wlan0'):
        self.interface = interface
        self.monitor_interface = f"{interface}mon"
        self.running = False
        self.thread = None
        
    def setup_monitor_mode(self):
        """Setup monitor mode on wireless interface"""
        try:
            subprocess.run(['airmon-ng', 'check', 'kill'], 
                         capture_output=True)
            
            result = subprocess.run(
                ['airmon-ng', 'start', self.interface],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                result = subprocess.run(
                    ['iwconfig', self.monitor_interface],
                    capture_output=True,
                    text=True
                )
                
                if 'Mode:Monitor' in result.stdout:
                    return True, f"Monitor mode enabled on {self.monitor_interface}"
                else:
                    return False, "Failed to enable monitor mode"
            else:
                return False, f"Error: {result.stderr}"
                
        except Exception as e:
            return False, f"Exception: {str(e)}"
    
    def stop_monitor_mode(self):
        """Stop monitor mode"""
        try:
            subprocess.run(
                ['airmon-ng', 'stop', self.monitor_interface],
                capture_output=True
            )
            return True, "Monitor mode stopped"
        except Exception as e:
            return False, f"Error stopping monitor mode: {str(e)}"
    
    def start(self):
        """Start wireless monitoring"""
        if self.running:
            return True, "Wireless monitor already running"
        
        success, message = self.setup_monitor_mode()
        if not success:
            return False, message
        
        self.running = True
        self.thread = threading.Thread(target=self._monitor_wireless, daemon=True)
        self.thread.start()
        
        return True, "Wireless monitoring started"
    
    def stop(self):
        """Stop wireless monitoring"""
        self.running = False
        
        if self.thread:
            self.thread.join(timeout=5)
        
        self.stop_monitor_mode()
        
        return True, "Wireless monitoring stopped"
    
    def _monitor_wireless(self):
        """Monitor wireless traffic"""
        try:
            print(f"Sniffing on {self.monitor_interface}...")
            
            sniff(
                iface=self.monitor_interface,
                prn=self._packet_handler,
                store=0,
                stop_filter=lambda x: not self.running
            )
            
        except Exception as e:
            print(f"Error in wireless monitoring: {e}")
            self.running = False
    
    def _packet_handler(self, packet):
        """Handle captured wireless packets"""
        try:
            if packet.haslayer(Dot11Deauth):
                self._log_deauth(packet)
            
            elif packet.haslayer(Dot11ProbeReq):
                self._log_probe_request(packet)
            
            elif packet.haslayer(Dot11Beacon):
                self._log_beacon(packet)
                
        except Exception as e:
            pass
    
    def _log_deauth(self, packet):
        """Log deauthentication attack"""
        try:
            src = packet[Dot11].addr2
            dst = packet[Dot11].addr1
            
            print(f"[DEAUTH] {src} -> {dst}")
            
            from app import db
            from app.models import Attack
            
            attack = Attack(
                source_ip=src,
                destination_port=0,
                honeypot_type='wireless',
                attack_type='deauth',
                protocol='802.11',
                timestamp=datetime.utcnow()
            )
            
            db.session.add(attack)
            db.session.commit()
            
        except Exception as e:
            print(f"Error logging deauth: {e}")
    
    def _log_probe_request(self, packet):
        """Log probe request"""
        try:
            src = packet[Dot11].addr2
            ssid = packet[Dot11Elt].info.decode('utf-8', 'ignore')
            
            if ssid:
                print(f"[PROBE] {src} looking for '{ssid}'")
                
        except Exception:
            pass
    
    def _log_beacon(self, packet):
        """Log beacon frame"""
        try:
            bssid = packet[Dot11].addr2
            ssid = packet[Dot11Elt].info.decode('utf-8', 'ignore')
            
            try:
                signal = packet.dBm_AntSignal
            except:
                signal = None
            
        except Exception:
            pass

def setup_monitor_mode(interface='wlan0'):
    """Standalone function to setup monitor mode"""
    monitor = WirelessMonitor(interface)
    return monitor.setup_monitor_mode()
