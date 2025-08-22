#!/usr/bin/env python3
"""
Validate and inspect the generated test data
"""

import pandas as pd
import json

def validate_mtn_data():
    """Validate MTN TNET data structure and content"""
    print("=== MTN TNET Data Validation ===")
    df = pd.read_excel("mtn_tnet_sample.xlsx")
    
    print(f"Records: {len(df)}")
    print(f"Columns: {list(df.columns)}")
    
    # Find SIM and Cell columns
    sim_col = [col for col in df.columns if 'sim' in col.lower()][0]
    cell_col = [col for col in df.columns if 'cell' in col.lower() or 'msisdn' in col.lower()][0]
    
    print(f"SIM Column: '{sim_col}'")
    print(f"Cell Column: '{cell_col}'")
    
    # Check data patterns (convert to string first)
    df[sim_col] = df[sim_col].astype(str)
    df[cell_col] = df[cell_col].astype(str)
    sims_with_8927 = df[sim_col].str.startswith('8927').sum()
    cells_with_27 = df[cell_col].str.startswith('27').sum()
    
    print(f"SIMs with 8927 prefix: {sims_with_8927} ({sims_with_8927/len(df)*100:.1f}%)")
    print(f"Cells with 27 prefix: {cells_with_27} ({cells_with_27/len(df)*100:.1f}%)")
    
    print("Sample records:")
    print(df[[sim_col, cell_col]].head(3).to_string(index=False))
    print()

def validate_vodacom_data():
    """Validate Vodacom SDR data structure and content"""
    print("=== Vodacom SDR Data Validation ===")
    df = pd.read_excel("vodacom_sdr_sample.xlsx")
    
    print(f"Records: {len(df)}")
    print(f"Columns: {list(df.columns)}")
    
    # Find SIM and Cell columns
    sim_col = [col for col in df.columns if 'sim' in col.lower() or 'icc' in col.lower()][0]
    cell_col = [col for col in df.columns if 'cell' in col.lower() or 'msisdn' in col.lower() or 'number' in col.lower()][-1]
    
    print(f"SIM Column: '{sim_col}'")
    print(f"Cell Column: '{cell_col}'")
    
    # Check data patterns (convert to string first)
    df[sim_col] = df[sim_col].astype(str)
    df[cell_col] = df[cell_col].astype(str)
    sims_with_8927 = df[sim_col].str.startswith('8927').sum()
    cells_with_27 = df[cell_col].str.startswith('27').sum()
    
    print(f"SIMs with 8927 prefix: {sims_with_8927} ({sims_with_8927/len(df)*100:.1f}%)")
    print(f"Cells with 27 prefix: {cells_with_27} ({cells_with_27/len(df)*100:.1f}%)")
    
    print("Sample records:")
    print(df[[sim_col, cell_col]].head(3).to_string(index=False))
    print()

def validate_techtool_data():
    """Validate TechTool data structure and content"""
    print("=== TechTool Data Validation ===")
    df = pd.read_csv("techtool_sample.csv")
    
    print(f"Records: {len(df)}")
    print(f"Columns: {list(df.columns)}")
    
    # Status distribution
    print("\nStatus Distribution:")
    status_counts = df['Status'].value_counts()
    for status, count in status_counts.items():
        percentage = (count / len(df)) * 100
        print(f"  {status}: {count} ({percentage:.1f}%)")
    
    # Check business rules
    cancelled_with_date = df[(df['Status'] == 'Canceled') & (df['Date_Removed'].notna())].shape[0]
    print(f"\nCancelled SIMs with DateRemoved: {cancelled_with_date}")
    
    active_without_customer = df[(df['Status'] == 'Active') & (df['Customer_ID'].isna())].shape[0]
    print(f"Active SIMs without customers: {active_without_customer}")
    
    # SIM number patterns
    sims_with_8927 = df['SIM_Number'].str.startswith('8927').sum()
    print(f"SIMs with 8927 prefix: {sims_with_8927} ({sims_with_8927/len(df)*100:.1f}%)")
    
    print("\nSample records:")
    print(df[['SIM_Number', 'Cell_Number', 'Status', 'Customer_ID', 'Date_Removed']].head(5).to_string(index=False))
    print()

def analyze_overlaps():
    """Analyze overlaps between datasets"""
    print("=== Data Overlap Analysis ===")
    
    # Load data
    mtn_df = pd.read_excel("mtn_tnet_sample.xlsx")
    vodacom_df = pd.read_excel("vodacom_sdr_sample.xlsx")
    techtool_df = pd.read_csv("techtool_sample.csv")
    
    # Get SIM columns
    mtn_sim_col = [col for col in mtn_df.columns if 'sim' in col.lower()][0]
    vodacom_sim_col = [col for col in vodacom_df.columns if 'sim' in col.lower() or 'icc' in col.lower()][0]
    
    # Get SIM sets
    mtn_sims = set(mtn_df[mtn_sim_col])
    vodacom_sims = set(vodacom_df[vodacom_sim_col])
    techtool_sims = set(techtool_df['SIM_Number'])
    
    print(f"MTN SIMs: {len(mtn_sims)}")
    print(f"Vodacom SIMs: {len(vodacom_sims)}")
    print(f"TechTool SIMs: {len(techtool_sims)}")
    
    # Overlaps
    provider_sims = mtn_sims | vodacom_sims
    print(f"Total Provider SIMs: {len(provider_sims)}")
    
    techtool_in_provider = techtool_sims & provider_sims
    techtool_only = techtool_sims - provider_sims
    provider_only = provider_sims - techtool_sims
    
    print(f"TechTool SIMs in Provider data: {len(techtool_in_provider)}")
    print(f"TechTool SIMs NOT in Provider data: {len(techtool_only)}")
    print(f"Provider SIMs NOT in TechTool: {len(provider_only)}")
    
    # Cancelled SIMs in provider data
    cancelled_sims = set(techtool_df[techtool_df['Status'] == 'Canceled']['SIM_Number'])
    cancelled_in_provider = cancelled_sims & provider_sims
    print(f"Cancelled SIMs still in Provider data: {len(cancelled_in_provider)}")
    
    print()

def main():
    """Run all validations"""
    print("Test Data Validation Report")
    print("=" * 50)
    
    validate_mtn_data()
    validate_vodacom_data()
    validate_techtool_data()
    analyze_overlaps()
    
    print("Validation complete! ✓")

if __name__ == "__main__":
    main()
