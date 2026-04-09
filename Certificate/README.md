# CertChain - Blockchain Certificate Verification System

A Django-based application that issues and verifies academic certificates using the Ethereum blockchain (Ganache).

## 🚀 Features

- **Institution Controlled**: Institutions manage student records and issue certificates.
- **Blockchain Verification**: Certificate hashes are stored on Ethereum (Ganache) for immutable proof.
- **No User Wallets**: Students and verifiers do not need cryptocurrency wallets; the institution handles gas fees.
- **Public Verification**: Anyone can verify a certificate using its ID.
- **Revocation**: Institutions can revoke certificates instantly on-chain.

## 🛠️ Tech Stack

- **Backend**: Django, Django REST Framework
- **Blockchain**: Ethereum (Ganache), Web3.py, Solidity
- **Database**: SQLite (Development)
- **Frontend**: Django Templates + Tailwind CSS

## 📋 Prerequisites

1.  **Python 3.8+**
2.  **Ganache** (GUI or CLI) running on `http://127.0.0.1:7545` (Chain ID: 1337)

## ⚡ Quick Start

### 1. Setup Environment

```bash
# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Blockchain

Ensure Ganache is running.

```bash
# Compile the Smart Contract
python blockchain/compile_contract.py

# Deploy the Contract to Ganache
python manage.py deploy_contract
```

This will update `blockchain/config.py` with the new contract address.

### 3. Initialize Database

```bash
python manage.py migrate
```

### 4. Create Demo Data

Run this command to create a superuser (`admin`), an institution, and a student:

```bash
python manage.py setup_demo
```

**IMPORTANT**: The demo setup uses a placeholder private key. You must update the Institution's private key in the Admin Panel (`http://127.0.0.1:8000/admin/`) to match the wallet address from Ganache, otherwise issuance will fail.

### 5. Run Server

```bash
python manage.py runserver
```

## 🖥️ Usage Guide

### Institution Admin
1.  Login at `/login/` (Default: `demo_admin` / `password123`).
2.  Go to **Dashboard**.
3.  Click **Issue Certificate**.
4.  Select a student and upload a PDF.
5.  The certificate hash is written to the blockchain.

### Verifier (Public)
1.  Go to the homepage `/`.
2.  Enter the **Certificate ID** (UUID) found on the issued certificate record.
3.  View the validation result (Valid, Revoked, or Invalid).

## 📂 Project Structure

- `blockchain/`: Smart contracts and Web3 integration.
- `certificates/`: Certificate models and issuance logic.
- `institutions/`: Institution management.
- `verification/`: Public verification views.
- `templates/`: HTML templates with Tailwind CSS.

## ⚠️ Notes

- This is a **Custodial System**: The private key is stored in the database. In a production environment, use a secure vault or HSM.
- **Ganache Only**: Designed for local development. Do not use mainnet private keys.
