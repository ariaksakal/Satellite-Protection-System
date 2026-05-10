import hashlib
import json
import time

class Block:
    def __init__(self, index, timestamp, data, previous_hash):
        """
        Constructor for the Block class.
        :param index: Position of the block in the chain.
        :param timestamp: Time of creation.
        :param data: The payload (SatCom Command + ZTA Decision).
        :param previous_hash: Hash of the previous block for linking.
        """
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.nonce = 0
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        """
        Creates a SHA-256 hash of the block content.
        This ensures data integrity.
        """
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }, sort_keys=True).encode()
        
        return hashlib.sha256(block_string).hexdigest()

class Blockchain:
    def __init__(self):
        """
        Initializes the blockchain with a Genesis Block.
        """
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        """
        Manually creates the first block in the chain.
        """
        return Block(0, time.time(), "Genesis Block - SATCOM System Initialized", "0")

    def get_latest_block(self):
        """
        Returns the last block in the chain.
        """
        return self.chain[-1]

    def add_block(self, new_data):
        """
        Adds a new block to the chain after linking it to the previous one.
        :param new_data: Dictionary containing command and ZTA info.
        """
        previous_block = self.get_latest_block()
        new_block = Block(
            index=previous_block.index + 1,
            timestamp=time.time(),
            data=new_data,
            previous_hash=previous_block.hash
        )
        self.chain.append(new_block)
        return new_block

    def is_chain_valid(self):
        """
        Iterates through the chain to check for tampering.
        Returns True if valid, False if compromised.
        """
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]

            
            if current_block.hash != current_block.calculate_hash():
                print(f"[ALERT] Data Corruption detected at Block #{i}")
                return False

            if current_block.previous_hash != previous_block.hash:
                print(f"[ALERT] Broken Chain detected at Block #{i}")
                return False

        return True

# test seneryo
if __name__ == "__main__":
    
    sat_chain = Blockchain()
    
    print("\n--- SYSTEM START: SATELLITE COMMUNICATION LOG ---")
    
   
    print("[INFO] Adding Block 1: Orbit Adjustment...")
    sat_chain.add_block({
        "sender": "Ground_Station_Alpha",
        "command": "ADJUST_ORBIT_5_DEG",
        "zta_decision": "PERMIT",
        "timestamp": time.time()
    })

    
    print("[INFO] Adding Block 2: Firmware Update...")
    sat_chain.add_block({
        "sender": "Admin_Operator",
        "command": "UPDATE_FIRMWARE_V2",
        "zta_decision": "PERMIT",
        "timestamp": time.time()
    })

    # chaini onaylama işi
    print("\n[INFO] Verifying Blockchain Integrity...")
    print("Is Blockchain Valid?", sat_chain.is_chain_valid())

    # hacker attack sim
    print("\n--- ATTACK SIMULATION STARTED ---")
    print("[ATTACK] Hacker is attempting to modify Block #1 data...")
    
    # man in the middle olayı
    sat_chain.chain[1].data["command"] = "DESTROY_SATELLITE" 
    
    # tekrar verifyliyoz
    print("[INFO] Re-verifying Blockchain Integrity...")
    is_valid = sat_chain.is_chain_valid()
    print("Is Blockchain Valid?", is_valid)
    
    if not is_valid:
        print("[SECURITY] TAMPERING DETECTED! PACKET DROPPED.")