import time

# SIMULATED DATABASE OF AUTHORIZED PERSONNEL
# In a real scenario, this would be an encrypted SQL/NoSQL database.
AUTHORIZED_USERS = {
    "admin_01": {
        "role": "MISSION_COMMANDER",
        "clearance_level": 5,
        "mfa_token": "valid_token_123",
        "authorized_device_id": "DEV-HQ-01"
    },
    "operator_05": {
        "role": "SATELLITE_OPERATOR",
        "clearance_level": 3,
        "mfa_token": "valid_token_456",
        "authorized_device_id": "DEV-OPS-05"
    }
}

# BLACKLIST (Dynamic Honeypot Integration)
# IPs that show suspicious behavior are added here.
BLACKLISTED_IPS = set()

class ZeroTrustEngine:
    def __init__(self):
        print("[ZTA] Zero Trust Engine Initialized.")

    def check_threat_intelligence(self, source_ip):
        """
        Checks if the IP is in the blacklist.
        """
        if source_ip in BLACKLISTED_IPS:
            print(f"[ZTA-ALERT] Blocked connection attempt from Blacklisted IP: {source_ip}")
            return False
        return True

    def assess_device_health(self, device_health_status):
        """
        Verifies if the device requesting access is secure.
        (e.g., OS patched, Antivirus active, No malware detected)
        """
        if not device_health_status.get("os_patched"):
            print("[ZTA-FAIL] Device OS is not patched.")
            return False
        
        if device_health_status.get("malware_detected"):
            print("[ZTA-FAIL] Malware detected on source device.")
            return False
            
        return True

    def pdp_evaluate(self, request_context):
        """
        Policy Decision Point (PDP): The Brain.
        Evaluates the request based on Identity, Context, and Device Health.
        """
        user_id = request_context.get("user_id")
        source_ip = request_context.get("source_ip")
        device_id = request_context.get("device_id")
        device_health = request_context.get("device_health")
        
        print(f"\n[ZTA-PDP] Evaluating Request for User: {user_id}...")

        # 1. Threat Intelligence Check (IP Reputation)
        if not self.check_threat_intelligence(source_ip):
            return "DENY"

        # 2. Identity & Credential Verification
        user_profile = AUTHORIZED_USERS.get(user_id)
        if not user_profile:
            print("[ZTA-FAIL] User identity not found.")
            # Add suspicious IP to blacklist (Honeypot Logic)
            BLACKLISTED_IPS.add(source_ip)
            return "DENY"

        # 3. Device Authorization Check
        if user_profile["authorized_device_id"] != device_id:
            print(f"[ZTA-FAIL] User {user_id} is trying to login from unauthorized device: {device_id}")
            return "DENY"

        # 4. Device Health Check (Posturing)
        if not self.assess_device_health(device_health):
            return "DENY"

        # 5. Context Aware Access (e.g., Time-based or Location-based)
        # Example: Critical commands only allowed between 08:00 - 20:00 UTC
        current_hour = time.gmtime().tm_hour
        if request_context.get("command_criticality") == "HIGH":
            # Just an example logic:
            if current_hour < 6 or current_hour > 22: 
                print("[ZTA-FAIL] High-risk command attempted outside operational hours.")
                return "DENY"

        print("[ZTA-SUCCESS] All Checks Passed. Access Granted.")
        return "PERMIT"

    def pep_enforce(self, decision):
        """
        Policy Enforcement Point (PEP): The Gatekeeper.
        Executes the PDP's decision.
        """
        if decision == "PERMIT":
            print("[PEP] Opening Secure Channel... Command Forwarded.")
            return True
        else:
            print("[PEP] CONNECTION TERMINATED. Access Denied.")
            return False

# --- TEST SCENARIO ---
if __name__ == "__main__":
    zta = ZeroTrustEngine()

    # SCENARIO 1: Valid User, Healthy Device (Should PASS)
    print("--- TEST CASE 1: Valid Access ---")
    valid_request = {
        "user_id": "admin_01",
        "source_ip": "192.168.1.10",
        "device_id": "DEV-HQ-01",
        "command_criticality": "MEDIUM",
        "device_health": {"os_patched": True, "malware_detected": False}
    }
    decision = zta.pdp_evaluate(valid_request)
    zta.pep_enforce(decision)

    # SCENARIO 2: Valid User, Infected Device (Should FAIL)
    print("\n--- TEST CASE 2: Infected Device ---")
    infected_request = {
        "user_id": "operator_05",
        "source_ip": "192.168.1.20",
        "device_id": "DEV-OPS-05", # Correct Device ID
        "command_criticality": "LOW",
        "device_health": {"os_patched": True, "malware_detected": True} # Malware!
    }
    decision = zta.pdp_evaluate(infected_request)
    zta.pep_enforce(decision)

    # SCENARIO 3: Unknown User / Hacker (Should FAIL & BLACKLIST)
    print("\n--- TEST CASE 3: Hacker Attack ---")
    hacker_request = {
        "user_id": "hacker_666",
        "source_ip": "10.10.10.66",
        "device_id": "UNKNOWN_DEV",
        "command_criticality": "HIGH",
        "device_health": {"os_patched": True, "malware_detected": False}
    }
    decision = zta.pdp_evaluate(hacker_request)
    zta.pep_enforce(decision)

    # Check if Hacker is Blacklisted
    print(f"\n[INFO] Blacklisted IPs: {BLACKLISTED_IPS}")