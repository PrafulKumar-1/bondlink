# BondLink

BondLink is a platform for trading tokenized corporate bonds on the blockchain. It combines a Vue.js frontend, a FastAPI backend, and Ethereum smart contracts to provide a seamless and secure trading experience.

## Features

- **Frontend**: A Vue.js application for user interaction, including dashboards, bond details, and trading interfaces.
- **Backend**: A FastAPI service for user authentication, bond management, order matching, and API endpoints.
- **Smart Contracts**: Ethereum-based smart contracts for tokenized bonds, ensuring transparency and immutability.
- **Matching Engine**: A custom-built order matching engine for efficient trade execution.
- **KYC Integration**: Ensures only verified users can trade bonds.
- **Dockerized Deployment**: Simplified deployment using Docker and Docker Compose.

---

## Project Structure

### Root Directory
- **`docker-compose.yml`**: Defines services for the frontend, backend, database, and blockchain node.
- **`.gitignore`**: Specifies files and directories to ignore in version control.

### Backend (`backend/`)
- **Framework**: FastAPI
- **Key Features**:
  - User authentication with JWT tokens.
  - CRUD operations for users, bonds, and orders.
  - Order matching engine for trade execution.
  - Database models for users, wallets, bonds, orders, and trades.
- **Key Files**:
  - `app/main.py`: Entry point for the FastAPI application.
  - `app/models/`: SQLAlchemy models for database tables.
  - `app/schemas/`: Pydantic schemas for request/response validation.
  - `app/crud/`: CRUD operations for database models.
  - `app/core/`: Core utilities like security, database configuration, and matching engine.
  - `app/api/`: API endpoints for authentication, user management, trading, and bonds.
- **Dependencies**: Listed in `requirements.txt`.

### Frontend (`frontend/`)
- **Framework**: Vue.js 3 with Vite
- **Key Features**:
  - User dashboard with portfolio summary and market news.
  - Bond details and trading interface.
  - Login and authentication flow.
- **Key Files**:
  - `src/main.js`: Entry point for the Vue.js application.
  - `src/views/`: Contains pages like `DashboardView.vue` and `LoginView.vue`.
  - `src/components/`: Reusable components like `NavBar.vue`, `BondList.vue`, and `TradeTicket.vue`.
  - `src/stores/`: Pinia stores for state management (e.g., `auth.js`, `bonds.js`).
  - `src/services/api.js`: Axios instance for API communication.
  - `vite.config.js`: Configuration for Vite.
- **Dependencies**: Listed in `package.json`.

### Smart Contracts (`smart-contracts/`)
- **Framework**: Hardhat
- **Key Features**:
  - ERC-20-based token contract for bonds with KYC checks.
  - Implements a simplified ERC-1400-like interface for permissioned transfers.
- **Key Files**:
  - `contracts/BondToken.sol`: Smart contract for tokenized bonds.
  - `scripts/deploy.js`: Script to deploy the smart contract.
  - `hardhat.config.js`: Configuration for Hardhat.
- **Dependencies**: Listed in `package.json`.

---

## Installation and Setup

### Prerequisites
- Docker and Docker Compose
- Node.js (for local development)
- Python 3.11 (for backend development)

### Steps
1. Clone the repository:
   ```bash
   git clone https://github.com/your-repo/bondlink.git
   cd bondlink




   backend
   cd backend
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload



   frontend
   cd frontend
   npm run dev


   blockchain
   cd smart coontract
   npx hardhat node 


   for pool and admin
   cd smartcontract
   npx hardhat run scripts/deploy-amm.js --network localhost