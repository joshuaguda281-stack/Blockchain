
import hashlib
import json
import time


class Block:
    def __init__(self, index, timestamp, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.nonce = 0
        self.hash = ""

    def calculate_hash(self):
        block_contents = {
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }

        encoded_data = json.dumps(
            block_contents,
            sort_keys=True
        ).encode()

        return hashlib.sha256(encoded_data).hexdigest()

    def mine_block(self, difficulty):
        target = "0" * difficulty
        attempts = 0
        start_time = time.time()

        while True:
            self.hash = self.calculate_hash()
            attempts += 1

            if self.hash.startswith(target):
                break

            self.nonce += 1

        elapsed = time.time() - start_time

        print("\nBlock successfully mined!")
        print("Block:", self.index)
        print("Nonce:", self.nonce)
        print("Hash:", self.hash)
        print("Attempts:", attempts)
        print("Time:", round(elapsed, 4), "seconds")


class Blockchain:
    def __init__(self, difficulty=4):
        self.chain = []
        self.difficulty = difficulty

        genesis = Block(
            0,
            time.time(),
            "Genesis Block",
            "0"
        )

        genesis.mine_block(self.difficulty)
        self.chain.append(genesis)

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, data):
        previous_block = self.get_latest_block()

        new_block = Block(
            len(self.chain),
            time.time(),
            data,
            previous_block.hash
        )

        new_block.mine_block(self.difficulty)
        self.chain.append(new_block)

    def is_chain_valid(self):
        target = "0" * self.difficulty

        for i in range(len(self.chain)):
            current = self.chain[i]

            # Check the block's stored hash
            if current.hash != current.calculate_hash():
                return False

            # Check Proof of Work
            if not current.hash.startswith(target):
                return False

            # Check connection to previous block
            if i > 0:
                previous = self.chain[i - 1]

                if current.previous_hash != previous.hash:
                    return False

        return True


# CREATE OUR BLOCKCHAIN
print("STARTING BLOCKCHAIN MINING")

my_blockchain = Blockchain(difficulty=10)

# ADD TRANSACTIONS
my_blockchain.add_block(
    "Joshua sends 10 tokens to John"
)

my_blockchain.add_block(
    "John sends 5 tokens to Mary"
)

my_blockchain.add_block(
    "Mary sends 2 tokens to Peter"
)

# VALIDATE BLOCKCHAIN
print("\n========== BLOCKCHAIN REPORT ==========")

print("Total blocks:", len(my_blockchain.chain))
print("Difficulty:", my_blockchain.difficulty)
print("Blockchain valid:", my_blockchain.is_chain_valid())
