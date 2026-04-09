from solcx import install_solc, compile_source
import json
import os

def compile_contract():
    print("Installing solc...")
    try:
        install_solc('0.8.0')
    except Exception as e:
        print(f"Warning: Could not install solc: {e}. Trying to proceed if already installed.")

    print("Compiling contract...")
    file_path = os.path.join(os.path.dirname(__file__), 'CertificateRegistry.sol')
    with open(file_path, 'r') as f:
        source = f.read()

    compiled_sol = compile_source(source, output_values=['abi', 'bin'], solc_version='0.8.0')
    contract_id, contract_interface = next(iter(compiled_sol.items()))
    
    abi = contract_interface['abi']
    bytecode = contract_interface['bin']

    output_path = os.path.join(os.path.dirname(__file__), 'abi.py')
    with open(output_path, 'w') as f:
        # Use repr() to generate valid Python syntax (True/False instead of true/false)
        f.write(f"ABI = {repr(abi)}\n")
        f.write(f"BYTECODE = '{bytecode}'\n")

    print("Contract compiled and abi.py generated.")

if __name__ == "__main__":
    compile_contract()
