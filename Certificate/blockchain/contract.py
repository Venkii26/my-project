from web3 import Web3
from .config import RPC_URL, CHAIN_ID
from .abi import ABI, BYTECODE

class BlockchainService:
    def __init__(self):
        self.w3 = Web3(Web3.HTTPProvider(RPC_URL))
        
    def is_connected(self):
        return self.w3.is_connected()

    def fund_account_if_needed(self, target_address, min_balance_ether=0.5, top_up_ether=2.0):
        """
        Checks if the target address has less than min_balance_ether.
        If so, sends top_up_ether from the first Ganache account (accounts[0]).
        ONLY works in dev/Ganache where accounts[0] is unlocked.
        """
        try:
            # Ensure address checksum
            target_address = self.w3.to_checksum_address(target_address)
            
            balance_wei = self.w3.eth.get_balance(target_address)
            balance_ether = self.w3.from_wei(balance_wei, 'ether')
            
            if balance_ether < min_balance_ether:
                # Fund from account 0 (Ganache default unlocked account)
                # Check if we have accounts available
                if len(self.w3.eth.accounts) > 0:
                    funder = self.w3.eth.accounts[0]
                    
                    # Simple transfer
                    tx_hash = self.w3.eth.send_transaction({
                        'from': funder,
                        'to': target_address,
                        'value': self.w3.to_wei(top_up_ether, 'ether')
                    })
                    self.w3.eth.wait_for_transaction_receipt(tx_hash)
                    return True
        except Exception as e:
            print(f"Auto-funding failed: {e}")
        return False

    def deploy_contract(self, account_address, private_key):
        """
        Deploys the contract and returns the address.
        """
        contract = self.w3.eth.contract(abi=ABI, bytecode=BYTECODE)
        nonce = self.w3.eth.get_transaction_count(account_address)
        
        # Build transaction
        tx = contract.constructor().build_transaction({
            'chainId': CHAIN_ID,
            'gasPrice': self.w3.eth.gas_price,
            'from': account_address,
            'nonce': nonce,
        })
        
        # Sign transaction
        signed_tx = self.w3.eth.account.sign_transaction(tx, private_key)
        
        # Send transaction
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        
        # Wait for receipt
        tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        
        return tx_receipt.contractAddress

    def get_contract(self, address):
        return self.w3.eth.contract(address=address, abi=ABI)

    def issue_certificate(self, contract_address, issuer_address, private_key, cert_id_str, cert_hash):
        contract = self.get_contract(contract_address)
        nonce = self.w3.eth.get_transaction_count(issuer_address)
        
        tx = contract.functions.issueCertificate(cert_id_str, cert_hash).build_transaction({
            'chainId': CHAIN_ID,
            'gasPrice': self.w3.eth.gas_price,
            'from': issuer_address,
            'nonce': nonce,
        })
        
        signed_tx = self.w3.eth.account.sign_transaction(tx, private_key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        return self.w3.to_hex(tx_hash)

    def revoke_certificate(self, contract_address, issuer_address, private_key, cert_id_str):
        contract = self.get_contract(contract_address)
        nonce = self.w3.eth.get_transaction_count(issuer_address)
        
        tx = contract.functions.revokeCertificate(cert_id_str).build_transaction({
            'chainId': CHAIN_ID,
            'gasPrice': self.w3.eth.gas_price,
            'from': issuer_address,
            'nonce': nonce,
        })
        
        signed_tx = self.w3.eth.account.sign_transaction(tx, private_key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        return self.w3.to_hex(tx_hash)

    def verify_certificate(self, contract_address, cert_id_str):
        contract = self.get_contract(contract_address)
        try:
            # call() doesn't need gas or signing
            result = contract.functions.verifyCertificate(cert_id_str).call()
            # returns (certHash, revoked)
            return {
                'cert_hash': result[0],
                'is_revoked': result[1],
                'valid': True
            }
        except Exception as e:
            # Likely certificate does not exist or error
            # If the error is revert, it means cert doesn't exist
            return {'valid': False, 'error': str(e)}
