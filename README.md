# Inventory & Order Management System

A production-ready full-stack application for managing products, customers, and orders with automated inventory tracking and transactional safety.

## Overview

This system provides a robust platform for managing business operations, from tracking product stock to processing complex multi-item orders. It features a modern React frontend and a high-performance FastAPI backend, all orchestrated using Docker.

## Features

### Backend
- **FastAPI**: High-performance asynchronous API framework.
- **SQLAlchemy 2.0**: Modern ORM for database interactions.
- **Alembic**: Robust database migration management.
- **PostgreSQL**: Reliable relational database.
- **Order Processing**: Automated calculation and validation.
- **Inventory Management**: Real-time stock tracking.
- **Transaction Rollbacks**: Ensures data integrity during order failures.

### Frontend
- **React**: Component-based UI development.
- **Vite**: Ultra-fast build tool and dev server.
- **Axios**: Centralized API communication.
- **Dashboard**: Real-time metrics and low-stock alerts.
- **Product Management**: Complete CRUD with SKU validation.
- **Customer Management**: User-friendly customer profile management.
- **Order Builder**: Dynamic multi-item order creation.

## Architecture

```text
Frontend (React)
      ↓ (HTTP/REST)
FastAPI Backend
      ↓ (SQLAlchemy)
  PostgreSQL
```

## Database Entities

- **Product**: Tracks item details, pricing, and stock levels.
- **Customer**: Manages customer contact information.
- **Order**: Records transactions and total amounts.
- **OrderItem**: Links products to specific orders with quantity and pricing at time of purchase.

## Tech Stack

### Backend
- Python 3.12
- FastAPI
- SQLAlchemy
- Alembic
- PostgreSQL

### Frontend
- React 18
- Vite
- Axios
- React Router DOM

### DevOps
- Docker
- Docker Compose
- Nginx (Production Frontend)

## Local Setup

### 1. Clone the repository
```bash
git clone <repo-url>
cd inventory-management-system
```

### 2. Configure Environment Variables
```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

### 3. Docker Setup (Recommended)
```bash
docker compose up --build
```

### 4. Database Migrations
```bash
docker compose exec backend alembic upgrade head
```

## API Documentation

Once the backend is running, access the interactive Swagger UI at:
[http://localhost:8000/docs](http://localhost:8000/docs)

## Screenshots

| Dashboard | Products | Orders |
| :---: | :---: | :---: |
| ![Dashboard](docs/screenshots/dashboard.png) | ![Products](docs/screenshots/products.png) | ![Orders](docs/screenshots/orders.png) |

## Future Improvements

- **Authentication & Authorization**: JWT-based security.
- **RBAC**: Role-Based Access Control (Admin, Manager, Staff).
- **Analytics Dashboard**: Advanced sales and inventory reporting.
- **Inventory Forecasting**: AI-driven stock level predictions.
- **Email Notifications**: Automated order confirmations and low-stock alerts.
