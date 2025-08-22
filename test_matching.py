"""
Quick test to verify SIM + Cell matching is working correctly
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from backend.app.business_logic import SimAnalyticsPlatform, SimRecord, Provider

def test_sim_and_cell_matching():
    """Test that SIM + Cell matching is working correctly"""
    
    # Create platform instance
    platform = SimAnalyticsPlatform()
    
    # Create test data
    provider_records = [
        SimRecord(
            sim_number="89270123456789012345", 
            cell_number="27821234567000000000",
            provider=Provider.MTN, 
            source="provider"
        ),
        SimRecord(
            sim_number="89270234567890123456", 
            cell_number="27822345678000000000",
            provider=Provider.MTN, 
            source="provider"
        ),
        SimRecord(
            sim_number="89270345678901234567", 
            # No cell number in provider data
            provider=Provider.MTN, 
            source="provider"
        ),
    ]
    
    techtool_records = [
        SimRecord(
            sim_number="89270123456789012345", 
            cell_number="27821234567000000000",
            customer="Customer A",
            status="Active",
            source="techtool"
        ),
        SimRecord(
            sim_number="89270456789012345678", 
            cell_number="27823456789000000000",
            customer="Customer B",
            status="Active",
            source="techtool"
        ),
        SimRecord(
            sim_number="89270345678901234567", 
            cell_number="27824567890000000000",
            customer="Customer C",
            status="Active",
            source="techtool"
        ),
    ]
    
    # Run analysis
    results = platform.run_comprehensive_analysis(
        provider_records=provider_records,
        techtool_records=techtool_records
    )
    
    print("=== SIM + Cell Number Matching Test Results ===")
    print(f"Total Provider Records: {len(provider_records)}")
    print(f"Total TechTool Records: {len(techtool_records)}")
    print()
    
    merge_summary = results.get("merge_summary", {})
    print("Merge Results:")
    print(f"  Matched Records: {merge_summary.get('matched_records', 0)}")
    print(f"  Provider-Only Records: {merge_summary.get('provider_only_records', 0)}")
    print(f"  TechTool-Only Records: {merge_summary.get('techtool_only_records', 0)}")
    print()
    
    analyses = results.get("analyses", {})
    for analysis_type, analysis_results in analyses.items():
        print(f"{analysis_type}: {len(analysis_results)} records")
    
    print("\n=== Test Summary ===")
    # With SIM+Cell matching, we expect:
    # - 1 exact match (provider[0] matches techtool[0])
    # - 2 provider-only (provider[1] and provider[2])
    # - 2 techtool-only (techtool[1] and techtool[2])
    
    expected_matches = 1
    expected_provider_only = 2
    expected_techtool_only = 2
    
    actual_matches = merge_summary.get('matched_records', 0)
    actual_provider_only = merge_summary.get('provider_only_records', 0)
    actual_techtool_only = merge_summary.get('techtool_only_records', 0)
    
    print(f"Expected Matches: {expected_matches}, Actual: {actual_matches} - {'✓' if actual_matches == expected_matches else '✗'}")
    print(f"Expected Provider-Only: {expected_provider_only}, Actual: {actual_provider_only} - {'✓' if actual_provider_only == expected_provider_only else '✗'}")
    print(f"Expected TechTool-Only: {expected_techtool_only}, Actual: {actual_techtool_only} - {'✓' if actual_techtool_only == expected_techtool_only else '✗'}")
    
    if (actual_matches == expected_matches and 
        actual_provider_only == expected_provider_only and 
        actual_techtool_only == expected_techtool_only):
        print("\n🎉 Test PASSED: SIM + Cell matching is working correctly!")
        return True
    else:
        print("\n❌ Test FAILED: SIM + Cell matching is not working as expected!")
        return False

if __name__ == "__main__":
    test_sim_and_cell_matching()
