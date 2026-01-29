
import json
import os

def analyze_strictly():
    json_path = r"c:\Evolvus\python-programs\Corrected JSON from CM tool-ready for delivery\WO2024046297A1.json"
    
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    variations = {} # map string -> count
    
    def search(obj):
        if isinstance(obj, dict):
            for v in obj.values():
                search(v)
        elif isinstance(obj, list):
            for item in obj:
                search(item)
        elif isinstance(obj, str):
            if 'deoxy' in obj.lower():
                variations[obj] = variations.get(obj, 0) + 1

    search(data)
    
    with open('deoxy_report.txt', 'w', encoding='utf-8') as f:
        f.write(f"Analyzed {json_path}\n")
        f.write(f"Found {len(variations)} unique variations containing 'deoxy':\n\n")
        
        for s, count in variations.items():
            f.write(f"Variation: \"{s}\"\n")
            f.write(f"Count: {count}\n")
            hex_str = ' '.join([f"U+{ord(c):04X}" for c in s])
            f.write(f"Hex: {hex_str}\n")
            f.write("-" * 40 + "\n")

if __name__ == "__main__":
    analyze_strictly()
