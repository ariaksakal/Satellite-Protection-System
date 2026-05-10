import time
import random
import csv
import os
from blockchain import Blockchain
from zta import ZeroTrustEngine
from encryption import AESCipher

# --- configuration
SATELLITE_NAME = "TURKSAT-6A_SECURE"
SIMULATION_DELAY = 1.0  # Saniye
LOG_FILE = "satcom_logs.csv"

class SatelliteSystem:
    def __init__(self):
        print(f"\nInitializing {SATELLITE_NAME} Ground Control System...")
        self.blockchain = Blockchain()
        self.zta = ZeroTrustEngine()
        self.cipher = AESCipher()
        self.init_logger()
        print("System Ready. Waiting for commands...\n")

    def init_logger(self):
        if not os.path.exists(LOG_FILE):
            with open(LOG_FILE, mode='w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(["Timestamp", "User_ID", "Command", "ZTA_Decision", "Blockchain_Hash", "Status", "Latency(ms)"])

    def log_to_csv(self, user, command, decision, block_hash, status, latency):
        with open(LOG_FILE, mode='a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), user, command, decision, block_hash, status, f"{latency:.2f}"])

    def simulate_network_delay(self):
        time.sleep(SIMULATION_DELAY)

    
    def simulate_cosmic_radiation(self, data_bytes):
        """
        Veri uzayda giderken %30 ihtimalle bir bit bozulur (Bit Flip).
        """
        if random.random() < 0.3:  
            print("   [WARNING]  COSMIC RADIATION HIT! Data packet corrupted in transit...")
            # Rastgele bir byte'ı değiştir
            byte_list = bytearray(data_bytes)
            idx = random.randint(0, len(byte_list) - 1)
            byte_list[idx] ^= 0xFF # Bitleri ters çevir
            return bytes(byte_list)
        return data_bytes

    def process_command(self, request, scenario_type="NORMAL"):
        start_time = time.time()
        print("="*60)
        print(f"INCOMING REQUEST: User '{request['user_id']}' -> Command: '{request['command']}'")
        
        # zta verification
        print("\n--- STEP 1: ZTA VERIFICATION ---")
        decision = self.zta.pdp_evaluate(request)
        
        if decision == "DENY":
            self.zta.pep_enforce(decision)
            print("[RESULT] Request Dropped by Firewall/ZTA.")
            self.log_to_csv(request['user_id'], request['command'], "DENY", "N/A", "BLOCKED_BY_ZTA", 0)
            return

        self.zta.pep_enforce(decision)

        # encryption
        print("\n--- STEP 2: ENCRYPTION & TRANSMISSION ---")
        iv, encrypted_data, tag = self.cipher.encrypt(request['command'])
        
        # network sim
        self.simulate_network_delay()
        
        # radiation senaryosu backup
        if scenario_type == "RADIATION" or random.random() < 0.1:
             encrypted_data = self.simulate_cosmic_radiation(encrypted_data)

        # 4. satelite proces
        print("\n--- STEP 3: SATELLITE PROCESSING ---")
        # Şifre çözme denemesi
        decrypted_command = self.cipher.decrypt(iv, encrypted_data, tag)
        
        if decrypted_command:
            original_cmd = decrypted_command.decode()
            print(f"   [SATELLITE] Decryption Successful. Integrity Verified.")
            
            # blockchain log
            print("\n--- STEP 4: BLOCKCHAIN LOGGING ---")
            new_block = self.blockchain.add_block({
                "user": request['user_id'],
                "command": original_cmd,
                "timestamp": time.time(),
                "status": "EXECUTED"
            })
            
            end_time = time.time()
            total_latency = (end_time - start_time) * 1000
            
            print(f"   [LEDGER] Transaction recorded. Hash: {new_block.hash[:15]}...")
            print("\n[SUCCESS] OPERATION COMPLETED SUCCESSFULLY.")
            self.log_to_csv(request['user_id'], original_cmd, "PERMIT", new_block.hash, "SUCCESS", total_latency)
        else:
            # Burası veri bozulduğunda çalışacak
            print("[CRITICAL FAILURE] Integrity Check Failed! Data was modified in transit.")
            print("   [ACTION] Packet Dropped to prevent malfunction.")
            self.log_to_csv(request['user_id'], "CORRUPTED_DATA", "PERMIT", "N/A", "INTEGRITY_FAIL", 0)

# senaryolar
if __name__ == "__main__":
    system = SatelliteSystem()

    # yetkili erişimi
    input("Press Enter to run SCENARIO 1 (Authorized Access)...")
    valid_request = {
        "user_id": "admin_01",
        "source_ip": "192.168.1.10",
        "device_id": "DEV-HQ-01",
        "command": "ACTIVATE_PAYLOAD_X1",
        "command_criticality": "MEDIUM",
        "device_health": {"os_patched": True, "malware_detected": False}
    }
    system.process_command(valid_request)

    # hacker
    input("\nPress Enter to run SCENARIO 2 (Identity Spoofing Attack)...")
    hacker_request = {
        "user_id": "admin_01", 
        "source_ip": "10.10.10.66",
        "device_id": "UNKNOWN_LAPTOP",
        "command": "SHUTDOWN_MAIN_ENGINE",
        "command_criticality": "HIGH",
        "device_health": {"os_patched": True, "malware_detected": False}
    }
    system.process_command(hacker_request)
    
    # veri bozulması var mı yok mu
    input("\nPress Enter to run SCENARIO 3 (Cosmic Radiation / Data Corruption)...")
    radiation_request = {
        "user_id": "admin_01",
        "source_ip": "192.168.1.10",
        "device_id": "DEV-HQ-01",
        "command": "UPDATE_ORBIT_PARAMETERS",
        "command_criticality": "HIGH",
        "device_health": {"os_patched": True, "malware_detected": False}
    }
   
    system.process_command(radiation_request, scenario_type="RADIATION")

    print(f"\n--- RESULTS HAS BEEN SAVED '{LOG_FILE}'")