#!/usr/bin/env python3
"""
Test Dataiku Upload Methods - Find working upload method
"""

import os
import pandas as pd
from dotenv import load_dotenv
import dataikuapi

# Load environment variables from .env file
load_dotenv()

def test_upload_methods():
    print("🔍 Testing Dataiku Upload Methods")
    print("=" * 50)
    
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
        
        # Create a test dataset
        test_dataset_name = "test_upload_methods"
        
        try:
            dataset = project.get_dataset(test_dataset_name)
            print(f"✅ Got existing dataset: {test_dataset_name}")
        except:
            print(f"Creating new dataset: {test_dataset_name}")
            dataset = project.create_dataset(
                test_dataset_name,
                type="Filesystem",
                params={"connection": "filesystem_managed", "path": f"/{test_dataset_name}"},
                formatType="csv"
            )
        
        # Create test data
        test_df = pd.DataFrame({
            'test_col': ['test_value'] * 1000,  # Make it larger
            'test_num': list(range(1000))
        })
        
        print(f"📊 Test data size: {len(test_df)} rows, {test_df.memory_usage(deep=True).sum()} bytes")
        
        # Method 1: Try using the dataset's write method directly
        print(f"\n🧪 Method 1: Direct dataset write...")
        try:
            # Check if dataset has a write method
            if hasattr(dataset, 'write'):
                dataset.write(test_df)
                print("   ✅ Direct write method worked!")
            else:
                print("   ❌ No direct write method available")
        except Exception as e:
            print(f"   ❌ Direct write failed: {e}")
        
        # Method 2: Try using a managed folder
        print(f"\n🧪 Method 2: Managed folder upload...")
        try:
            # Create a managed folder
            folder_name = "test_upload_folder"
            try:
                folder = project.get_managed_folder(folder_name)
            except:
                folder = project.create_managed_folder(folder_name, folder_name)
            
            # Save to local file and upload to folder
            local_file = "test_upload.csv"
            test_df.to_csv(local_file, index=False)
            
            with open(local_file, 'rb') as f:
                folder.upload_stream("test_upload.csv", f)
            
            print("   ✅ Managed folder upload worked!")
            os.remove(local_file)
            
        except Exception as e:
            print(f"   ❌ Managed folder upload failed: {e}")
        
        # Method 3: Try using the dataset's clear and then upload
        print(f"\n🧪 Method 3: Clear and upload...")
        try:
            dataset.clear()
            # Try the uploaded_add_file method again
            local_file = "test_upload2.csv"
            test_df.to_csv(local_file, index=False)
            
            with open(local_file, 'rb') as f:
                dataset.uploaded_add_file("test_upload2.csv", f)
            
            print("   ✅ Clear and upload worked!")
            os.remove(local_file)
            
        except Exception as e:
            print(f"   ❌ Clear and upload failed: {e}")
        
        # Method 4: Check if there are other dataset types
        print(f"\n🧪 Method 4: Check dataset types...")
        try:
            # Try creating a different type of dataset
            sql_dataset_name = "test_sql_dataset"
            try:
                sql_dataset = project.get_dataset(sql_dataset_name)
            except:
                sql_dataset = project.create_dataset(
                    sql_dataset_name,
                    type="SQL",
                    params={"connection": "filesystem_managed", "table": sql_dataset_name}
                )
            
            print("   ✅ SQL dataset created")
            
        except Exception as e:
            print(f"   ❌ SQL dataset failed: {e}")
        
        print(f"\n✅ Upload method testing completed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_upload_methods()
