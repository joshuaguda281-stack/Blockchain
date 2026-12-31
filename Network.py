
import hashlib
import json
import time
import copy


# ==========================================
# BLOCK CLASS
# ==========================================

class Block:

    def __init__(self, index, data, previous_hash):
        self.index = index
        self.timestamp = time.time()
        self.data = data
        self.previous_hash = previous_hash
        self.nonce = 0
        self.hash = ""

    def calculate_hash(self):

        contents = {
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }

        encoded = json.dumps(
            contents,
            sort_keys=True
        ).encode()

        return hashlib.sha256(encoded).hexdigest()

    def mine(self, difficulty):

        target = "0" * difficulty

        while True:
            self.hash = self.calculate_hash()

            if self.hash.startswith(target):
                return

            self.nonce += 1


# ==========================================
# BLOCKCHAIN CLASS
# ==========================================

class Blockchain:

    def __init__(self, difficulty=3):

        self.difficulty = difficulty

        genesis = Block(
            0,
            "Genesis Block",
            "0"
        )

        genesis.mine(self.difficulty)

        self.chain = [genesis]

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, data):

        previous = self.get_latest_block()

        new_block = Block(
            len(self.chain),
            data,
            previous.hash
        )

        new_block.mine(self.difficulty)

        self.chain.append(new_block)

        return new_block

    def is_valid(self):

        target = "0" * self.difficulty

        for i, current in enumerate(self.chain):

            if current.hash != current.calculate_hash():
                return False

            if not current.hash.startswith(target):
                return False

            if i == 0:

                if current.previous_hash != "0":
                    return False

            else:

                previous = self.chain[i - 1]

                if current.previous_hash != previous.hash:
                    return False

                if current.index != previous.index + 1:
                    return False

        return True


# ==========================================
# NODE CLASS
# ==========================================

class Node:

    def __init__(self, name):

        self.name = name
        self.blockchain = Blockchain()

        print(f"[{self.name}] Node started.")

    def create_block(self, transaction):

        print(f"\n[{self.name}] Mining new block...")

        block = self.blockchain.add_block(transaction)

        print(f"[{self.name}] Block mined!")
        print(f"[{self.name}] Hash: {block.hash}")

    def receive_chain(self, incoming_chain):

        print(f"\n[{self.name}] Receiving blockchain...")

        candidate = copy.deepcopy(incoming_chain)

        # Create a temporary blockchain for validation
        validator = Blockchain.__new__(Blockchain)
        validator.difficulty = self.blockchain.difficulty
        validator.chain = candidate

        if not validator.is_valid():

            print(f"[{self.name}] Rejected invalid blockchain.")
            return

        if len(candidate) > len(self.blockchain.chain):

            self.blockchain.chain = candidate

            print(f"[{self.name}] Accepted new blockchain.")

        else:

            print(f"[{self.name}] Existing chain retained.")

    def show_status(self):

        print(f"\n========== {self.name} ==========")
        print("Blocks:", len(self.blockchain.chain))
        print("Valid:", self.blockchain.is_valid())

        for block in self.blockchain.chain:

            print(
                f"Block {block.index}: {block.data}"
            )


# ==========================================
# CREATE THE NETWORK
# ==========================================

node_a = Node("NODE A")
node_b = Node("NODE B")
node_c = Node("NODE C")


# ==========================================
# NODE A CREATES A TRANSACTION
# ==========================================

node_a.create_block(
    "Joshua sends 10 tokens to John"
)


# ==========================================
# BROADCAST BLOCKCHAIN TO OTHER NODES
# ==========================================

print("\n========== NETWORK BROADCAST ==========")

node_b.receive_chain(node_a.blockchain.chain)

node_c.receive_chain(node_a.blockchain.chain)


# ==========================================
# DISPLAY NETWORK STATUS
# ==========================================

node_a.show_status()
node_b.show_status()
node_c.show_status()


# ==========================================
# CONSENSUS CHECK
# ==========================================

print("\n========== CONSENSUS CHECK ==========")

chains_match = (
    node_a.blockchain.chain[-1].hash
    == node_b.blockchain.chain[-1].hash
    == node_c.blockchain.chain[-1].hash
)

print("All nodes agree:", chains_match)

# ==========================================
# SIMULATE A MALICIOUS NODE
# ==========================================

print("\n========== SECURITY TEST ==========")

malicious_chain = copy.deepcopy(
    node_a.blockchain.chain
)

# Alter an existing transaction
malicious_chain[1].data = (
    "Joshua sends 1000 tokens to John"
)

# Attempt to broadcast the modified chain
node_b.receive_chain(malicious_chain)