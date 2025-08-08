#!/usr/bin/env python3
"""
Test Dataiku API - Check available methods
"""

import os
import pandas as pd
from dotenv import load_dotenv
import dataikuapi

# Load environment variables from .env file
load_dotenv()

def test_dataiku_api():
    print("🔍 Testing Dataiku API Methods")
    print("=" * 40)
    
    # Setup
    dataiku_url = os.getenv('DKU_DSS_URL')
    dataiku_key = os.getenv('DKU_API_KEY')
    
    if not all([dataiku_url, dataiku_key]):
        print("❌ Missing Dataiku environment variables")
        return
    
    try:
        # Connect to Dataiku
        client = dataikuapi.DSSClient(dataiku_url, dataiku_key)
        print("✅ Connected to Dataiku")
        
        # Get project
        project = client.get_project("LIVECHAT_EXPORT")
        print("✅ Got project")
        
        # Get dataset
        dataset = project.get_dataset("one_hour_conversations")
        print("✅ Got dataset")
        
        # Check available methods
        print(f"\n📋 Available methods on dataset:")
        methods = [method for method in dir(dataset) if not method.startswith('_')]
        for method in sorted(methods):
            print(f"   - {method}")
        
        # Try to create a simple test dataframe
        test_df = pd.DataFrame({
            'test_col': ['test_value'],
            'test_num': [123]
        })
        
        print(f"\n🧪 Testing upload methods...")
        
        # Try different upload methods
        try:
            print("   Trying get_writer()...")
            with dataset.get_writer() as writer:
                test_df.to_csv(writer, index=False)
            print("   ✅ get_writer() worked!")
        except Exception as e:
            print(f"   ❌ get_writer() failed: {e}")
            
            try:
                print("   Trying write_dataframe()...")
                dataset.write_dataframe(test_df)
                print("   ✅ write_dataframe() worked!")
            except Exception as e:
                print(f"   ❌ write_dataframe() failed: {e}")
                
                try:
                    print("   Trying write_with_schema()...")
                    dataset.write_with_schema(test_df)
                    print("   ✅ write_with_schema() worked!")
                except Exception as e:
                    print(f"   ❌ write_with_schema() failed: {e}")
                    
                    try:
                        print("   Trying write_csv()...")
                        dataset.write_csv(test_df.to_csv(index=False))
                        print("   ✅ write_csv() worked!")
                    except Exception as e:
                        print(f"   ❌ write_csv() failed: {e}")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_dataiku_api()
