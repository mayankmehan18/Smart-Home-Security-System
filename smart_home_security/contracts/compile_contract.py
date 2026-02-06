from solcx import compile_standard, install_solc
import json
import os

# Step 1: Install Solidity Compiler (if not installed)
install_solc("0.8.0")

# Step 2: Read the Solidity contract file
contract_path = "contracts/SmartHomeSecurity.sol"

if not os.path.exists(contract_path):
    raise FileNotFoundError(f"The contract file {contract_path} does not exist!")

with open(contract_path, "r") as file:
    contract_source_code = file.read()

# Step 3: Compile the Solidity contract
compiled_contract = compile_standard(
    {
        "language": "Solidity",
        "sources": {"SmartHomeSecurity.sol": {"content": contract_source_code}},
        "settings": {"outputSelection": {"*": {"*": ["abi", "metadata", "evm.bytecode"]}}},
    },
    solc_version="0.8.0",
)

# Step 4: Save the compiled contract to a JSON file
with open("compiled_contract.json", "w") as file:
    json.dump(compiled_contract, file, indent=4)

print("✅ Smart contract compiled successfully!")
