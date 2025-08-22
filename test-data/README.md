# SIM Analytics Platform - Test Data

This directory contains scripts and sample data for testing the SIM Analytics Platform. The test data is designed to exercise all business rules and edge cases identified in the platform requirements.

## Generated Test Files

### 1. MTN TNET Sample (`mtn_tnet_sample.xlsx`)
- **Records**: 1000 rows
- **Column Variations**: Random selection from common naming patterns
  - SIM Number columns: "SIM Number", "Sim Number", "SIM_Number", "SimNumber", "SIM"
  - Cell Number columns: "Cell Number", "Cell_Number", "CellNumber", "Cell", "MSISDN"
- **Data Characteristics**:
  - 70% of SIMs have 8927 prefix (20-digit format)
  - 60% of cell numbers have 27 country code prefix
  - Additional columns: Date, Status

### 2. Vodacom SDR Sample (`vodacom_sdr_sample.xlsx`)
- **Records**: 1000 rows
- **Column Variations**: Different naming patterns from MTN
  - SIM Number columns: "Sim Number", "SIM_NUM", "ICC_ID", "SIM Card Number", "ICCID"
  - Cell Number columns: "Cell Number", "Mobile Number", "MSISDN", "Phone_Number", "Number"
- **Data Characteristics**:
  - Mix of SIM number formats
  - Various cell number formats
  - Additional columns: Account_Type, Region

### 3. TechTool Sample (`techtool_sample.csv`)
- **Records**: 1500 rows
- **Status Distribution**:
  - Active: 60% (900 records)
  - Provisioned: 10% (150 records)
  - Canceled: 25% (375 records)
  - Suspended: 5% (75 records)
- **Data Characteristics**:
  - DateRemoved populated only for cancelled SIMs
  - ~15% of active SIMs without customer assignments
  - 80% overlap with provider data, 20% unique SIMs
  - Comprehensive asset and customer information

## Expected Analysis Results

The test data is specifically designed to create these business scenarios:

### 1. Cancelled SIMs Still in Provider Data (~250 records)
- SIMs marked as "Canceled" in TechTool but still appearing as "Active" in MTN/Vodacom data
- Indicates potential cost savings from deactivating unused SIMs

### 2. Active SIMs Without Customer Assignment (~100 records)
- SIMs with "Active" status in TechTool but no Customer_ID or Customer_Name
- Suggests orphaned assets or data quality issues

### 3. SIMs in TechTool But Not in Provider Data (~50 records)
- SIMs present in TechTool but missing from both MTN and Vodacom files
- Could indicate data synchronization issues or SIMs from other providers

### 4. Data Quality Issues
- Various column name formats to test flexible parsing
- Mixed SIM number formats (with/without prefixes)
- Mixed cell number formats (local/international)
- Missing customer data scenarios

## Usage Instructions

### 1. Generate Test Data
```bash
# Install dependencies
pip install -r requirements.txt

# Generate test data files
python generate_test_data.py
```

### 2. Files Created
After running the generator, you'll have:
- `mtn_tnet_sample.xlsx` - MTN provider data
- `vodacom_sdr_sample.xlsx` - Vodacom provider data  
- `techtool_sample.csv` - TechTool asset management data
- `data_summary.json` - Summary of generated data characteristics

### 3. Using with the Platform
1. Copy the generated files to your platform's upload directory
2. Use the platform's file upload feature to import each file
3. Run the analysis to see the expected discrepancies and insights

## Data Generation Logic

### SIM Number Generation
- 70% chance of 8927 prefix (international format)
- 20 digits total for prefixed numbers
- 20 digits total for non-prefixed numbers
- Realistic random digit generation

### Cell Number Generation  
- 60% chance of 27 country code prefix (South African format)
- 10-11 digits total depending on format
- Mix of local (0) and international (27) prefixes

### Overlap Scenarios
- Strategic overlap between provider data and TechTool to create realistic business scenarios
- Cancelled SIMs deliberately included in provider data
- Some TechTool SIMs not in provider data
- Various data quality issues represented

## Business Rules Tested

1. **Cost Optimization**: Identify cancelled SIMs still incurring provider costs
2. **Asset Management**: Find active SIMs without customer assignment
3. **Data Synchronization**: Detect SIMs missing from provider data
4. **Data Quality**: Handle various column naming conventions and formats
5. **Status Tracking**: Validate SIM lifecycle management
6. **Customer Association**: Ensure proper SIM-to-customer linking

## Customization

To modify the test data characteristics:

1. Edit the distribution weights in `generate_test_data.py`:
   - Status distribution: `status_weights`
   - Prefix probabilities: `with_prefix` conditions
   - Customer assignment rate: `has_customer` logic

2. Add new column variations:
   - Update `sim_col_variations` and `cell_col_variations` lists
   - Add provider-specific column patterns

3. Adjust scenario quantities:
   - Modify the slice indices for cancelled SIMs scenarios
   - Change overlap percentages between datasets

## Data Privacy

All generated data is completely synthetic and does not contain any real:
- SIM card numbers
- Phone numbers  
- Customer information
- Asset details

The data is safe for development, testing, and demonstration purposes.
