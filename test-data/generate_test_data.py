#!/usr/bin/env python3
"""
Generate sample test data for SIM Analytics Platform
Creates realistic test data that exercises all business rules and edge cases
"""

import pandas as pd
import random
import string
from datetime import datetime, timedelta
import os

# Set random seed for reproducible results
random.seed(42)

def generate_sim_number(with_prefix=True):
    """Generate a realistic SIM number"""
    if with_prefix and random.random() < 0.7:  # 70% chance of 8927 prefix
        prefix = "8927"
        remaining_digits = 16  # Total 20 digits
    else:
        prefix = ""
        remaining_digits = 20
    
    return prefix + ''.join([str(random.randint(0, 9)) for _ in range(remaining_digits)])

def generate_cell_number(with_prefix=True):
    """Generate a realistic cell number"""
    if with_prefix and random.random() < 0.6:  # 60% chance of 27 prefix
        prefix = "27"
        remaining_digits = 9  # Total 11 digits (27 + 9)
    else:
        prefix = "0"
        remaining_digits = 9  # Total 10 digits (0 + 9)
    
    return prefix + ''.join([str(random.randint(0, 9)) for _ in range(remaining_digits)])

def generate_mtn_tnet_data():
    """Generate MTN TNET Excel file with variations in column names"""
    print("Generating MTN TNET data...")
    
    # Different possible column name variations
    sim_col_variations = ["SIM Number", "Sim Number", "SIM_Number", "SimNumber", "SIM"]
    cell_col_variations = ["Cell Number", "Cell_Number", "CellNumber", "Cell", "MSISDN"]
    
    # Choose random column names for this file
    sim_col = random.choice(sim_col_variations)
    cell_col = random.choice(cell_col_variations)
    
    data = []
    for _ in range(1000):
        sim_num = generate_sim_number(with_prefix=True)
        cell_num = generate_cell_number(with_prefix=True)
        data.append({
            sim_col: str(sim_num),  # Ensure string format
            cell_col: str(cell_num)  # Ensure string format
        })
    
    df = pd.DataFrame(data)
    
    # Add some additional columns that might be present
    df['Date'] = datetime.now().strftime('%Y-%m-%d')
    df['Status'] = random.choices(['Active', 'Inactive'], weights=[0.9, 0.1], k=1000)
    
    return df, sim_col, cell_col

def generate_vodacom_sdr_data():
    """Generate Vodacom SDR Excel file with different column variations"""
    print("Generating Vodacom SDR data...")
    
    # Different possible column name variations for Vodacom
    sim_col_variations = ["Sim Number", "SIM_NUM", "ICC_ID", "SIM Card Number", "ICCID"]
    cell_col_variations = ["Cell Number", "Mobile Number", "MSISDN", "Phone_Number", "Number"]
    
    # Choose random column names for this file
    sim_col = random.choice(sim_col_variations)
    cell_col = random.choice(cell_col_variations)
    
    data = []
    for _ in range(1000):
        sim_num = generate_sim_number(with_prefix=True)
        cell_num = generate_cell_number(with_prefix=True)
        data.append({
            sim_col: str(sim_num),  # Ensure string format
            cell_col: str(cell_num)  # Ensure string format
        })
    
    df = pd.DataFrame(data)
    
    # Add some Vodacom-specific columns
    df['Account_Type'] = random.choices(['Prepaid', 'Contract'], weights=[0.7, 0.3], k=1000)
    df['Region'] = random.choices(['Gauteng', 'Western Cape', 'KwaZulu-Natal', 'Eastern Cape'], k=1000)
    
    return df, sim_col, cell_col

def generate_techtool_data(mtn_sims, vodacom_sims):
    """Generate TechTool CSV with realistic business scenarios"""
    print("Generating TechTool data...")
    
    data = []
    
    # Get some SIMs from provider data for overlap scenarios
    provider_sims = list(mtn_sims) + list(vodacom_sims)
    
    # Status distribution as specified
    statuses = ['Active', 'Provisioned', 'Canceled', 'Suspended']
    status_weights = [0.6, 0.1, 0.25, 0.05]  # 60%, 10%, 25%, 5%
    
    for i in range(1500):
        status = random.choices(statuses, weights=status_weights)[0]
        
        # Use some SIMs from provider data, some unique
        if i < 1200 and provider_sims:  # 80% overlap with provider data
            sim_num = random.choice(provider_sims)
        else:
            sim_num = generate_sim_number(with_prefix=True)
        
        cell_num = generate_cell_number(with_prefix=True)
        
        # Generate customer info (some SIMs without customers as specified)
        has_customer = random.random() > 0.15  # 85% have customers
        
        if has_customer:
            customer_id = f"CUST_{i+1:06d}"
            customer_name = f"Customer {i+1}"
        else:
            customer_id = None
            customer_name = None
        
        # Date handling
        date_activated = datetime.now() - timedelta(days=random.randint(1, 365))
        
        # DateRemoved only for cancelled SIMs
        if status == 'Canceled':
            date_removed = date_activated + timedelta(days=random.randint(30, 300))
        else:
            date_removed = None
        
        # Asset details
        asset_id = f"AST_{i+1:06d}"
        site_name = f"Site_{random.randint(1, 100):03d}"
        device_type = random.choice(['Camera', 'Access Control', 'Sensor', 'Gateway'])
        
        data.append({
            'SIM_Number': str(sim_num),  # Ensure string format
            'Cell_Number': str(cell_num),  # Ensure string format
            'Status': status,
            'Customer_ID': customer_id,
            'Customer_Name': customer_name,
            'Asset_ID': asset_id,
            'Site_Name': site_name,
            'Device_Type': device_type,
            'Date_Activated': date_activated.strftime('%Y-%m-%d'),
            'Date_Removed': date_removed.strftime('%Y-%m-%d') if date_removed else None,
            'Monthly_Cost': round(random.uniform(10.0, 150.0), 2),
            'Data_Usage_MB': random.randint(0, 5000),
            'Provider': random.choice(['MTN', 'Vodacom', 'Cell C', 'Telkom'])
        })
    
    return pd.DataFrame(data)

def create_analysis_scenarios(mtn_df, vodacom_df, techtool_df):
    """Ensure the data creates the expected analysis scenarios"""
    print("Creating specific business rule scenarios...")
    
    # Get the actual column names used
    mtn_sim_col = [col for col in mtn_df.columns if 'sim' in col.lower()][0]
    mtn_cell_col = [col for col in mtn_df.columns if 'cell' in col.lower() or 'msisdn' in col.lower()][0]
    
    vodacom_sim_col = [col for col in vodacom_df.columns if 'sim' in col.lower() or 'icc' in col.lower()][0]
    vodacom_cell_col = [col for col in vodacom_df.columns if 'cell' in col.lower() or 'msisdn' in col.lower() or 'number' in col.lower()][-1]
    
    # Scenario 1: ~250 cancelled SIMs still in provider data
    cancelled_sims = techtool_df[techtool_df['Status'] == 'Canceled']['SIM_Number'].tolist()[:250]
    
    # Add these cancelled SIMs to provider data
    for i, sim in enumerate(cancelled_sims):
        if i < 125:  # Split between MTN and Vodacom
            mtn_df.loc[len(mtn_df)] = {
                mtn_sim_col: str(sim),  # Ensure string format
                mtn_cell_col: str(generate_cell_number()),  # Ensure string format
                'Date': datetime.now().strftime('%Y-%m-%d'),
                'Status': 'Active'
            }
        else:
            vodacom_df.loc[vodacom_df.shape[0]] = {
                vodacom_sim_col: str(sim),  # Ensure string format
                vodacom_cell_col: str(generate_cell_number()),  # Ensure string format
                'Account_Type': 'Prepaid',
                'Region': 'Gauteng'
            }
    
    # Scenario 2: ~100 active SIMs not linked to customers
    active_no_customer = techtool_df[
        (techtool_df['Status'] == 'Active') & 
        (techtool_df['Customer_ID'].isna())
    ]['SIM_Number'].tolist()[:100]
    
    # Scenario 3: ~50 SIMs in TechTool but not in provider data
    # These are already created by having some unique SIMs in TechTool
    
    print(f"Created scenarios:")
    print(f"- Cancelled SIMs in provider data: {len(cancelled_sims)}")
    print(f"- Active SIMs without customers: {len(active_no_customer)}")
    print(f"- SIMs in TechTool only: ~50 (generated as unique SIMs)")
    
    return mtn_df, vodacom_df, techtool_df

def main():
    """Generate all test data files"""
    print("Starting test data generation...")
    
    # Create output directory
    output_dir = "."
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate provider data
    mtn_df, mtn_sim_col, mtn_cell_col = generate_mtn_tnet_data()
    vodacom_df, vodacom_sim_col, vodacom_cell_col = generate_vodacom_sdr_data()
    
    # Get SIM numbers for overlap scenarios
    mtn_sims = mtn_df[mtn_sim_col].tolist()
    vodacom_sims = vodacom_df[vodacom_sim_col].tolist()
    
    # Generate TechTool data
    techtool_df = generate_techtool_data(mtn_sims, vodacom_sims)
    
    # Create specific business scenarios
    mtn_df, vodacom_df, techtool_df = create_analysis_scenarios(mtn_df, vodacom_df, techtool_df)
    
    # Save files
    print("Saving files...")
    
    # MTN TNET Excel file
    mtn_df.to_excel(f"{output_dir}/mtn_tnet_sample.xlsx", index=False)
    print(f"✓ Created MTN TNET file: mtn_tnet_sample.xlsx ({len(mtn_df)} rows)")
    print(f"  - SIM column: '{mtn_sim_col}'")
    print(f"  - Cell column: '{mtn_cell_col}'")
    
    # Vodacom SDR Excel file
    vodacom_df.to_excel(f"{output_dir}/vodacom_sdr_sample.xlsx", index=False)
    print(f"✓ Created Vodacom SDR file: vodacom_sdr_sample.xlsx ({len(vodacom_df)} rows)")
    print(f"  - SIM column: '{vodacom_sim_col}'")
    print(f"  - Cell column: '{vodacom_cell_col}'")
    
    # TechTool CSV file
    techtool_df.to_csv(f"{output_dir}/techtool_sample.csv", index=False)
    print(f"✓ Created TechTool file: techtool_sample.csv ({len(techtool_df)} rows)")
    
    # Generate summary statistics
    print("\n=== DATA SUMMARY ===")
    print(f"MTN TNET: {len(mtn_df)} records")
    print(f"Vodacom SDR: {len(vodacom_df)} records")
    print(f"TechTool: {len(techtool_df)} records")
    
    print("\nTechTool Status Distribution:")
    status_counts = techtool_df['Status'].value_counts()
    for status, count in status_counts.items():
        percentage = (count / len(techtool_df)) * 100
        print(f"  {status}: {count} ({percentage:.1f}%)")
    
    print(f"\nTechTool records without customers: {techtool_df['Customer_ID'].isna().sum()}")
    print(f"TechTool cancelled records with DateRemoved: {techtool_df['Date_Removed'].notna().sum()}")
    
    # Create a summary file
    summary = {
        'generation_date': datetime.now().isoformat(),
        'files_created': [
            'mtn_tnet_sample.xlsx',
            'vodacom_sdr_sample.xlsx', 
            'techtool_sample.csv'
        ],
        'mtn_tnet': {
            'records': len(mtn_df),
            'sim_column': mtn_sim_col,
            'cell_column': mtn_cell_col
        },
        'vodacom_sdr': {
            'records': len(vodacom_df),
            'sim_column': vodacom_sim_col,
            'cell_column': vodacom_cell_col
        },
        'techtool': {
            'records': len(techtool_df),
            'status_distribution': status_counts.to_dict(),
            'records_without_customers': int(techtool_df['Customer_ID'].isna().sum()),
            'cancelled_with_date_removed': int(techtool_df['Date_Removed'].notna().sum())
        },
        'expected_analysis_results': {
            'cancelled_sims_in_provider_data': "~250",
            'active_sims_without_customers': "~100", 
            'sims_in_techtool_only': "~50"
        }
    }
    
    import json
    with open(f"{output_dir}/data_summary.json", 'w') as f:
        json.dump(summary, f, indent=2)
    
    print(f"\n✓ Created summary file: data_summary.json")
    print("\nTest data generation complete!")

if __name__ == "__main__":
    main()
