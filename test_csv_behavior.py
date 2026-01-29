
import csv

def test_csv_none():
    with open('test_none.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['A', None, 'B'])
        
    with open('test_none.csv', 'r') as f:
        content = f.read()
        print(f"Content: {repr(content)}")

if __name__ == "__main__":
    test_csv_none()
