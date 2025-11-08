"""
Test script for the consolidated chunking endpoint
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_consolidated_chunking():
    """Test the new consolidated chunk-text endpoint with different formats and methods"""
    
    test_text = """
    Ini adalah paragraph pertama yang berisi kalimat-kalimat panjang untuk testing chunking. 
    Kalimat ini dibuat cukup panjang agar bisa terpecah menjadi beberapa chunk yang berbeda.
    
    Paragraph kedua ini juga memiliki konten yang cukup substansial untuk diuji. 
    Kita akan melihat bagaimana algoritma chunking menangani teks ini dengan berbagai metode.
    
    Paragraph terakhir ini untuk melengkapi test data kita agar lebih komprehensif.
    """
    
    print("🧪 Testing consolidated chunking endpoint...")
    
    # Test 1: Sentence method with detailed format
    print("\n1️⃣ Testing sentence method (detailed format):")
    test_data = {
        "text": test_text,
        "method": "sentence",
        "chunk_size": 200,
        "chunk_overlap": 50,
        "format": "detailed"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/step3/chunk-text",
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Sentence method (detailed) successful!")
            print(f"   Sentence chunks: {len(result.get('sentence_chunks', []))}")
            print(f"   Stats: {result.get('sentence_stats', {})}")
        else:
            print(f"❌ Failed: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
    
    # Test 2: Recursive method with simple format
    print("\n2️⃣ Testing recursive method (simple format):")
    test_data["method"] = "recursive"
    test_data["format"] = "simple"
    
    try:
        response = requests.post(
            f"{BASE_URL}/step3/chunk-text",
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Recursive method (simple) successful!")
            print(f"   Chunk count: {result.get('chunk_count')}")
            print(f"   First chunk preview: {result.get('chunks', [''])[0][:100]}...")
        else:
            print(f"❌ Failed: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
    
    # Test 3: Both methods with detailed format
    print("\n3️⃣ Testing both methods (detailed format):")
    test_data["method"] = "both"
    test_data["format"] = "detailed"
    
    try:
        response = requests.post(
            f"{BASE_URL}/step3/chunk-text",
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Both methods (detailed) successful!")
            print(f"   Sentence chunks: {len(result.get('sentence_chunks', []))}")
            print(f"   Recursive chunks: {len(result.get('recursive_chunks', []))}")
            print(f"   Sentence stats: {result.get('sentence_stats', {})}")
            print(f"   Recursive stats: {result.get('recursive_stats', {})}")
        else:
            print(f"❌ Failed: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def test_form_endpoint():
    """Test the form-based endpoint for UI compatibility"""
    
    print("\n4️⃣ Testing form-based endpoint:")
    
    form_data = {
        "text": "Ini adalah test text untuk form endpoint. Kalimat kedua untuk testing chunking form.",
        "method": "sentence",
        "chunk_size": 100,
        "chunk_overlap": 20
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/step3/chunk-text-form",
            data=form_data
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Form endpoint successful!")
            print(f"   Chunk count: {result.get('chunk_count')}")
            print(f"   Method: {result.get('method')}")
            print(f"   Status: {result.get('status')}")
        else:
            print(f"❌ Failed: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def test_ui_access():
    """Test if the UI is still accessible"""
    
    print("\n5️⃣ Testing UI accessibility:")
    
    try:
        response = requests.get(f"{BASE_URL}/step3/ui")
        if response.status_code == 200:
            print("✅ UI accessible!")
            if "Text Chunking" in response.text and "chunk-text-form" in response.text:
                print("✅ UI updated with new endpoint!")
            else:
                print("⚠️ UI might need updates")
        else:
            print(f"❌ UI not accessible: {response.status_code}")
    except Exception as e:
        print(f"❌ UI error: {str(e)}")

if __name__ == "__main__":
    print("=== Testing Consolidated Chunking Endpoints ===")
    test_consolidated_chunking()
    test_form_endpoint()
    test_ui_access()
    print("\n=== Test Complete ===")