
import json

def inspect_specific_sequence():
    files = [
        r"c:\Evolvus\python-programs\Corrected JSON from CM tool-ready for delivery\WO2009152346A2.json",
        r"c:\Evolvus\python-programs\Corrected JSON from CM tool-ready for delivery\AU2023354015A1.json",
        r"c:\Evolvus\python-programs\Corrected JSON from CM tool-ready for delivery\WO2025052316A1.json"
    ]
    
    target_seq = "CUGCUGAGA"
    
    print("Searching for strings containing 'CUGCUGAGA'...")
    
    for json_path in files:
        print(f"\nChecking {json_path}")
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            def search_recursive(obj, path=""):
                if isinstance(obj, dict):
                    for k, v in obj.items():
                        search_recursive(v, f"{path}.{k}")
                elif isinstance(obj, list):
                    for i, item in enumerate(obj):
                        search_recursive(item, f"{path}[{i}]")
                elif isinstance(obj, str):
                    if target_seq in obj:
                        print(f"Match at {path}:")
                        print(f"  Value: {repr(obj)}")
                        # Print codepoints
                        hex_str = ' '.join([f"U+{ord(c):04X}" for c in obj])
                        print(f"  Hex: {hex_str}")

            if isinstance(data, dict):
                data = [data]
            search_recursive(data)
            
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    import sys
    # Redirect stdout to a file with utf-8 encoding
    with open('inspect_result.txt', 'w', encoding='utf-8') as f:
        sys.stdout = f
        inspect_specific_sequence()

