
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment

template_path = r'c:\Evolvus\python-programs\RNA curation Template_Final.xlsx'

def get_cell_style(cell):
    style = {}
    if cell.fill and cell.fill.patternType == 'solid':
        style['fill_color'] = cell.fill.start_color.rgb
    else:
        style['fill_color'] = None
        
    if cell.font:
        style['font_bold'] = cell.font.bold
        style['font_color'] = cell.font.color.rgb if cell.font.color else None
        
    if cell.alignment:
        style['align_horiz'] = cell.alignment.horizontal
        style['align_vert'] = cell.alignment.vertical
        
    return style

wb = openpyxl.load_workbook(template_path)
ws = wb.active

print("Reading styles from first 3 rows...")
styles_map = {}

for row_idx in range(1, 4):
    row_styles = []
    for col_idx in range(1, 56): # Columns 1 to 55
        cell = ws.cell(row=row_idx, column=col_idx)
        s = get_cell_style(cell)
        row_styles.append(s)
    styles_map[row_idx] = row_styles
    
print(f"Captured styles for {len(styles_map)} rows.")

# Just print a few unique colors found to verify
colors = set()
for r in styles_map.values():
    for c in r:
        if c['fill_color']:
            colors.add(c['fill_color'])
print("Unique Fill Colors Found:", colors)
