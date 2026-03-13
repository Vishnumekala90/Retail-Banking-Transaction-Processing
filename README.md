# Retail Banking Transaction Processing System

A full‑stack data engineering project that ingests retail banking transaction JSON files, normalizes them into a PostgreSQL database, and provides business summaries via a FastAPI backend and a simple web UI.

## Features

- Parse complex hierarchical JSON files containing customers, accounts, merchants, categories, and transactions.
- Automatically create and normalize database tables (1NF–3NF) with proper primary/foreign key constraints.
- Upload multiple JSON batch files through a REST API or the web interface.
- Track processed files to avoid duplicates.
- Generate file‑wise and overall transaction summaries (total amount, average amount, unique customers/merchants, top categories).
- Interactive frontend to upload files and view summaries.

## Technologies

- **Backend**: FastAPI, SQLAlchemy, Pydantic
- **Database**: PostgreSQL
- **Frontend**: HTML, JavaScript (vanilla), CSS
- **Language**: Python 3.10+

## Prerequisites

- Python 3.10 or higher
- PostgreSQL (version 18 or compatible)
- pgAdmin 4 (optional, for database management)
- Git (optional)

## Installation

### 1. Clone the repository (or download the source)

```bash
git clone https://github.com/yourusername/retail-banking-transaction.git
cd retail-banking-transaction
