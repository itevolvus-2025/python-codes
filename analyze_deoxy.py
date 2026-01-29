
import json
import os
import re

def analyze_deoxy_usage():
    json_path = r"c:\Evolvus\python-programs\Corrected JSON from CM tool-ready for delivery\WO2024046297A1.json"
    print(f"Reading {json_path}")
    
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    if isinstance(data, dict):
        data = [data]
        
    variations = set()
    count_total = 0
    
    # Recursive search for strings containing 'deoxy'
    def search_recursive(obj):
        nonlocal count_total
        if isinstance(obj, dict):
            for k, v in obj.items():
                search_recursive(v)
        elif isinstance(obj, list):
            for item in obj:
                search_recursive(item)
        elif isinstance(obj, str):
            if 'deoxy' in obj.lower():
                variations.add(obj)
                count_total += 1

    search_recursive(data)
    
    print("\n--- Variations Found ---")
    for v in variations:
        # Repr to show exact chars
        print(f"String: {v}")
        print(f"Repr: {repr(v)}")
        # Print hex of each char
        chars_hex = ' '.join([f"{c}(U+{ord(c):04X})" for c in v])
        print(f"Codepoints: {chars_hex}")
        print("-" * 20)

    print(f"\nTotal occurrences: {count_total}")

if __name__ == "__main__":
    analyze_deoxy_usage()
