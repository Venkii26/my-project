from django.core.management.base import BaseCommand
from blockchain.contract import BlockchainService
from blockchain import config, abi
import os

class Command(BaseCommand):
    help = 'Deploy CertificateRegistry smart contract'

    def handle(self, *args, **options):
        self.stdout.write("Deploying contract...")
        
        # Use the first account from Ganache as the deployer
        bs = BlockchainService()
        if not bs.is_connected():
            self.stdout.write(self.style.ERROR("Could not connect to Ganache at " + config.RPC_URL))
            return

        accounts = bs.w3.eth.accounts
        deployer = accounts[0]
        
        try:
             # Deploy using the first account (assuming it's unlocked in Ganache)
             contract = bs.w3.eth.contract(abi=abi.ABI, bytecode=abi.BYTECODE)
             
             tx_hash = contract.constructor().transact({'from': deployer})
             tx_receipt = bs.w3.eth.wait_for_transaction_receipt(tx_hash)
             
             address = tx_receipt.contractAddress
             self.stdout.write(self.style.SUCCESS(f"Contract deployed at: {address}"))
             
             # Save to config.py
             self.update_config_file(address)
             
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Deployment failed: {e}"))

    def update_config_file(self, address):
        config_path = os.path.join(settings.BASE_DIR, 'blockchain', 'config.py')
        # This is a bit hacky, but effectively updates the running config for the user
        with open(config_path, 'r') as f:
            content = f.read()
            
        if "CONTRACT_ADDRESS = " in content:
            # simple replace
            import re
            content = re.sub(r'CONTRACT_ADDRESS = .*', f"CONTRACT_ADDRESS = '{address}'", content)
        else:
            content += f"\nCONTRACT_ADDRESS = '{address}'\n"
            
        with open(config_path, 'w') as f:
            f.write(content)
            
        self.stdout.write(f"Updated blockchain/config.py with address {address}")

from django.conf import settings
from blockchain import config
