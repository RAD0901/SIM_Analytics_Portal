# Provider Invoice Month-on-Month Analysis - Implementation Plan

## 📋 Feature Overview

Add a new module to analyze provider invoices (Vodacom PDF and MTN CSV) against actual SIM counts from SDR/TNET data to identify billing discrepancies and track month-on-month invoice trends.

## 🎯 Core Requirements

### 1. Account Management
- **Admin-only CSV upload** for provider account numbers
- Separate tables for Vodacom and MTN accounts
- Similar to existing standard rate management

### 2. Invoice Data Import
- **Vodacom**: PDF parsing (first page only) for:
  - Account number
  - Invoice number
  - Invoice date
  - Invoice total
  - Support batch/multiple file uploads
- **MTN**: CSV import for:
  - Account number
  - Amount
  - Reference number (invoice date)

### 3. Analysis Features
- Calculate actual SIM count per account from SDR/TNET data
- Calculate average fee per SIM (Invoice Total ÷ SIM Count)
- Compare against standard rates
- Identify discrepancies
- Month-on-month trending

### 4. Dashboard Integration
- Add invoice analysis alongside existing cancellation analysis
- Show key metrics and trends
- Maintain current functionality

### 5. Export Reports
- Generate formatted Excel reports matching example files
- Include account-level analysis
- Highlight discrepancies and trends

## 🏗️ Technical Implementation Plan

### Phase 1: Database Schema Updates

```sql
-- New tables for account management
CREATE TABLE provider_accounts (
    id SERIAL PRIMARY KEY,
    account_number VARCHAR(50) UNIQUE NOT NULL,
    provider VARCHAR(20) NOT NULL CHECK (provider IN ('MTN', 'Vodacom')),
    account_name VARCHAR(255),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by INTEGER REFERENCES users(id),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Invoice data storage
CREATE TABLE provider_invoices (
    id SERIAL PRIMARY KEY,
    account_id INTEGER REFERENCES provider_accounts(id),
    invoice_number VARCHAR(100),
    invoice_date DATE NOT NULL,
    invoice_total DECIMAL(12, 2) NOT NULL,
    currency VARCHAR(10) DEFAULT 'ZAR',
    sim_count INTEGER, -- Calculated from SDR/TNET
    average_fee_per_sim DECIMAL(10, 2), -- Calculated
    standard_rate DECIMAL(10, 2), -- From provider_rates table
    variance_amount DECIMAL(12, 2), -- Difference from expected
    variance_percentage DECIMAL(5, 2),
    import_batch_id INTEGER REFERENCES import_batches(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Invoice analysis results
CREATE TABLE invoice_analysis_results (
    id SERIAL PRIMARY KEY,
    invoice_id INTEGER REFERENCES provider_invoices(id),
    account_id INTEGER REFERENCES provider_accounts(id),
    analysis_date DATE NOT NULL,
    total_sims_in_sdr_tnet INTEGER NOT NULL,
    invoiced_amount DECIMAL(12, 2) NOT NULL,
    expected_amount DECIMAL(12, 2) NOT NULL,
    discrepancy_amount DECIMAL(12, 2),
    discrepancy_percentage DECIMAL(5, 2),
    discrepancy_reasons JSONB, -- Store detailed reasons
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_provider_invoices_account_date ON provider_invoices(account_id, invoice_date);
CREATE INDEX idx_provider_invoices_import_batch ON provider_invoices(import_batch_id);
CREATE INDEX idx_invoice_analysis_account_date ON invoice_analysis_results(account_id, analysis_date);
```

### Phase 2: Backend API Implementation

#### New API Endpoints

```python
# Account Management
POST   /api/v1/accounts/import          # Import account numbers via CSV
GET    /api/v1/accounts                 # List all provider accounts
PUT    /api/v1/accounts/{id}           # Update account details
DELETE /api/v1/accounts/{id}           # Deactivate account

# Invoice Import
POST   /api/v1/invoices/vodacom/import  # Import Vodacom PDF invoices
POST   /api/v1/invoices/mtn/import      # Import MTN CSV invoices
GET    /api/v1/invoices                 # List invoices with filters
GET    /api/v1/invoices/{id}           # Get invoice details

# Invoice Analysis
POST   /api/v1/analysis/invoices/run    # Run invoice analysis
GET    /api/v1/analysis/invoices/results # Get analysis results
GET    /api/v1/analysis/invoices/trends # Month-on-month trends
GET    /api/v1/analysis/invoices/discrepancies # List discrepancies

# Reports
POST   /api/v1/reports/invoices/generate # Generate invoice analysis report
```

#### Key Backend Services

1. **PDF Parser Service** (`backend/app/services/pdf_parser.py`)
```python
import PyPDF2
import re
from typing import Dict, List

class VodacomInvoiceParser:
    def parse_first_page(self, pdf_file) -> Dict:
        """Extract invoice data from first page of Vodacom PDF"""
        # Extract: Account number, Invoice number, Invoice date, Total
        pass
    
    def extract_account_number(self, text: str) -> str:
        """Extract account number using regex"""
        pattern = r'Account\s*number[:\s]*(\d{10})'
        pass
    
    def extract_invoice_total(self, text: str) -> float:
        """Extract invoice total amount"""
        pattern = r'Invoice\s*total[:\s]*R?\s*([\d,]+\.?\d*)'
        pass
```

2. **Invoice Analysis Service** (`backend/app/services/invoice_analysis.py`)
```python
class InvoiceAnalysisService:
    def calculate_sim_count_for_account(self, account_number: str, month: date) -> int:
        """Get total SIM count from SDR/TNET data for account"""
        pass
    
    def analyze_invoice(self, invoice_id: int) -> Dict:
        """Analyze invoice against actual SIM data"""
        # 1. Get invoice details
        # 2. Get SIM count from SDR/TNET
        # 3. Calculate average fee per SIM
        # 4. Compare with standard rate
        # 5. Identify discrepancies
        pass
    
    def generate_month_trends(self, provider: str, months: int = 12) -> List[Dict]:
        """Generate month-on-month trend data"""
        pass
```

### Phase 3: Frontend Implementation

#### New Components

1. **Account Management** (`frontend/src/pages/admin/AccountManagement.tsx`)
   - CSV upload for account numbers
   - Account list with CRUD operations
   - Provider filtering

2. **Invoice Import** (`frontend/src/pages/InvoiceImport.tsx`)
   - Separate tabs for Vodacom (PDF) and MTN (CSV)
   - Batch upload support with progress tracking
   - Import history and status

3. **Invoice Analysis Dashboard** (`frontend/src/components/dashboard/InvoiceAnalysis.tsx`)
   - Summary metrics (Total invoiced, SIM count, Variance)
   - Month-on-month trend charts
   - Discrepancy alerts
   - Account-level breakdown

4. **Invoice Reports** (`frontend/src/pages/reports/InvoiceReports.tsx`)
   - Report generation interface
   - Export options matching example formats
   - Historical report access

#### Redux Store Updates

```typescript
// New slice for invoice management
interface InvoiceState {
  accounts: ProviderAccount[];
  invoices: Invoice[];
  analysisResults: InvoiceAnalysis[];
  trends: MonthlyTrend[];
  loading: boolean;
  error: string | null;
}

// Actions
- fetchAccounts
- importAccounts
- importInvoices
- runInvoiceAnalysis
- fetchInvoiceTrends
- generateInvoiceReport
```

### Phase 4: Integration Points

#### Dashboard Integration
- Add new widget to existing dashboard
- Maintain current layout and functionality
- Add navigation menu item for invoice analysis

#### Report Generation Updates
- Extend existing report service
- Add new Excel templates for invoice reports
- Include charts and formatting from examples

## 📊 Data Processing Flow

```
1. Account Setup (Admin)
   └─> Import CSV with account numbers
   └─> Store in provider_accounts table

2. Invoice Import
   ├─> Vodacom: Parse PDF (first page only)
   │   └─> Extract: Account, Invoice #, Date, Total
   └─> MTN: Parse CSV
       └─> Map: Account, Amount, Reference (date)

3. Analysis Process
   ├─> Match invoice to account
   ├─> Query SDR/TNET for SIM count
   ├─> Calculate average fee per SIM
   ├─> Compare with standard rate
   └─> Identify discrepancies

4. Results & Reporting
   ├─> Update dashboard metrics
   ├─> Generate trend charts
   └─> Export formatted Excel reports
```

## 🔒 Security & Permissions

- Account management: Admin only
- Invoice import: Admin and Analyst roles
- Invoice analysis viewing: All authenticated users
- Report generation: Based on existing permissions

## 📈 Example Report Structure

### Vodacom Export Format
```
Sheet 1: Summary
- Account breakdown with totals
- Variance analysis
- Month-on-month comparison

Sheet 2: Detail
- Account Number | Invoice Date | SIM Count | Invoice Total | Avg Fee | Standard Rate | Variance

Sheet 3: Trends
- Monthly trend charts
- YoY comparison
```

### MTN Export Format
```
Similar structure with MTN-specific formatting
```

## 🧪 Testing Strategy

1. **Unit Tests**
   - PDF parsing accuracy
   - Invoice calculation logic
   - Account matching algorithms

2. **Integration Tests**
   - File upload workflows
   - Analysis pipeline
   - Report generation

3. **Performance Tests**
   - Batch PDF processing
   - Large account analysis
   - Report generation speed

## 📝 Migration Steps

1. Run database migrations to create new tables
2. Deploy backend with new endpoints
3. Update frontend with new components
4. Test with sample data
5. Train users on new features
6. Monitor for issues

## ⚠️ Important Considerations

1. **PDF Processing**
   - Only parse first page to avoid performance issues
   - Handle various PDF formats/versions
   - Implement error handling for corrupted files

2. **Data Consistency**
   - Ensure account numbers match between systems
   - Handle missing SDR/TNET data gracefully
   - Validate date formats across providers

3. **Performance**
   - Implement pagination for large datasets
   - Use background tasks for heavy processing
   - Cache analysis results where appropriate

4. **User Experience**
   - Clear progress indicators during imports
   - Informative error messages
   - Intuitive navigation between features

## 🚀 Deployment Checklist

- [ ] Database migrations tested and ready
- [ ] Backend API endpoints implemented
- [ ] Frontend components developed
- [ ] PDF parser tested with real files
- [ ] Integration with existing dashboard
- [ ] Report templates match examples
- [ ] Performance optimization complete
- [ ] Documentation updated
- [ ] User training materials prepared
- [ ] Rollback plan in place