#!/usr/bin/env python3
"""
Basic file inspection of AllIdentifiers.json
"""

import json

def inspect_file():
    """Just look at the basic structure of the file"""
    file_path = r"C:\Users\AiDev\Downloads\AllIdentifiers.json"
    
    try:
        print("Opening file...")
        with open(file_path, 'r', encoding='utf-8') as f:
            # Read just the first few characters to check format
            start = f.read(500)
            print(f"First 500 characters:")
            print(start)
            print("=" * 50)
            
            # Go back to beginning and try to load as JSON
            f.seek(0)
            data = json.load(f)
            
            print(f"JSON loaded successfully")
            print(f"Type: {type(data)}")
            
            if isinstance(data, dict):
                print(f"Keys: {list(data.keys())}")
                
                if 'data' in data:
                    print(f"data field type: {type(data['data'])}")
                    print(f"data length: {len(data['data'])}")
                    
                    if data['data']:
                        first_record = data['data'][0]
                        print(f"First record type: {type(first_record)}")
                        print(f"First record: {first_record}")
                        
            elif isinstance(data, list):
                print(f"List length: {len(data)}")
                if data:
                    first_record = data[0]
                    print(f"First record type: {type(first_record)}")
                    print(f"First record: {first_record}")
    
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    inspect_file()