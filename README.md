# README - SIM Analytics Platform

## Project Overview

The SIM Analytics Platform is a web-based application designed for Sabre Radio Networks (a division of Amecor) to analyze and reconcile SIM card data between network providers (MTN/Vodacom) and their internal TechTool system. The primary goal is to identify billing discrepancies, particularly SIM cards that have been cancelled internally but are still being billed by network providers.

## Core Business Logic

### Data Sources

1. **Provider Data** (MTN TNET / Vodacom SDR)
   - Excel files (.xlsx) containing SIM Number and Cell Number
   - Column mapping is flexible (auto-detects variations like "sim number", "sim no", "iccid", etc.)

2. **TechTool Data** (Internal System)
   - CSV files containing: SimNumber, CellNumber, Status, Customer, DateAdded, DateRemoved
   - Status values: Active, Provisioned, Canceled, Suspended

### Key Analysis Categories

1. **Cancelled SIMs**: SIMs marked as "Canceled" in TechTool but still in provider billing
2. **Active Not Linked**: Active SIMs with no customer assignment
3. **Provider-Only SIMs**: SIMs in provider data but not in TechTool
4. **TechTool-Only SIMs**: Active/Provisioned SIMs in TechTool but not in provider data

### Data Processing Rules

#### Provider-Specific Processing

**MTN:**
- Remove quotes and "8927" prefix from SIM numbers
- Strip leading zeros and "27" from cell numbers
- Pad both to 20 digits with leading zeros

**Vodacom:**
- Remove quotes from SIM numbers
- Strip leading zeros and "27" from cell numbers
- Pad both to 20 digits with leading zeros

#### Merge Options

1. **SIM + Cell Number**: Exact matching using both SIM and Cell numbers for complete accuracy

## Technical Architecture

### Frontend
- **Framework**: React 18 with TypeScript
- **UI Library**: Tailwind CSS + shadcn/ui components
- **State Management**: Redux Toolkit
- **Charts**: Recharts
- **File Upload**: react-dropzone
- **Tables**: Tanstack Table

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL 15
- **ORM**: SQLAlchemy
- **Background Tasks**: Celery with Redis
- **File Processing**: Pandas

### Core Features
1. **User Authentication**: Role-based access (Admin, Analyst, Viewer)
2. **File Import**: Drag-and-drop Excel/CSV upload with validation
3. **Data Analysis**: Automated SIM matching and discrepancy detection
4. **Reporting**: Excel reports with charts and month-on-month comparisons
5. **Dashboard**: Real-time metrics and visualizations
6. **Automation**: Scheduled imports from Amecor Analytics (disabled by default)

## Database Schema

### Core Tables
- `users`: User accounts and authentication
- `roles`: Role definitions (Admin, Analyst, Viewer)
- `permissions`: Granular permissions
- `provider_data`: Imported provider SIM data
- `techtool_data`: Imported TechTool SIM data
- `analysis_results`: Computed analysis results
- `import_batches`: Import history and metadata
- `report_history`: Generated reports tracking

### Key Relationships
- Users have roles, roles have permissions
- Import batches contain provider and techtool data
- Analysis results reference both data sources

## API Endpoints

### Authentication
- `POST /api/auth/login`
- `POST /api/auth/register`
- `POST /api/auth/logout`
- `POST /api/auth/refresh`

### Data Import
- `POST /api/import/provider` - Upload provider Excel file
- `POST /api/import/techtool` - Upload TechTool CSV
- `POST /api/import/validate` - Validate uploaded data
- `POST /api/import/process` - Execute import with merge options

### Analysis
- `GET /api/analysis/dashboard` - Dashboard metrics
- `GET /api/analysis/cancelled-sims` - List cancelled SIMs still being billed
- `GET /api/analysis/active-not-linked` - Active SIMs without customers
- `GET /api/analysis/discrepancies` - All billing discrepancies

### Reports
- `POST /api/reports/generate` - Generate Excel report
- `GET /api/reports/download/{id}` - Download generated report
- `GET /api/reports/history` - User's report history

### Admin
- `GET /api/admin/users` - List all users
- `POST /api/admin/users` - Create user
- `PUT /api/admin/users/{id}` - Update user
- `DELETE /api/admin/users/{id}` - Delete user

## Business Rules

1. **SIM Number Format**: Always 20 digits after processing
2. **Cell Number Format**: Always 20 digits after processing
3. **Matching Logic**: Immutable (SIM+Cell)
4. **Report Generation**: Includes dashboard, detailed sheets, and charts
5. **Cost Calculation**: Based on cancelled SIMs × monthly rate
6. **Date Handling**: DateRemoved can be null for active SIMs# SIM_Analytics_Portal
