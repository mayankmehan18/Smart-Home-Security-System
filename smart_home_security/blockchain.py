# blockchain.py
import hashlib
import json
from datetime import datetime

class Block:
    def __init__(self, index, timestamp, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = f"{self.index}{self.timestamp}{json.dumps(self.data)}{self.previous_hash}"
        return hashlib.sha256(block_string.encode()).hexdigest()

class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        return Block(0, str(datetime.now()), {"message": "Genesis Block"}, "0")

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, data):
        prev_block = self.get_latest_block()
        new_block = Block(
            index=prev_block.index + 1,
            timestamp=str(datetime.now()),
            data=data,
            previous_hash=prev_block.hash
        )
        self.chain.append(new_block)

    def to_dict(self):
        return [block.__dict__ for block in self.chain]

    def save_to_file(self, filename="blockchain.json"):
        with open(filename, "w") as f:
            json.dump(self.to_dict(), f, indent=4)

    def load_from_file(self, filename="blockchain.json"):
        try:
            with open(filename, "r") as f:
                loaded = json.load(f)
                self.chain = []
                for b in loaded:
                    self.chain.append(Block(
                        b['index'], b['timestamp'], b['data'], b['previous_hash']
                    ))
        except FileNotFoundError:
            pass  # Start fresh if no file exists
