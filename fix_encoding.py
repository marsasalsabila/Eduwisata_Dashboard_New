import os
import glob
import re

files = glob.glob('step*.py') + ['dashboard.py']
for file in files:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace pd.read_csv(...)
    content = re.sub(r'read_csv\((.*?)\)', lambda m: f"read_csv({m.group(1)}, encoding='utf-8-sig')" if 'encoding' not in m.group(1) else m.group(0), content)
    
    # Replace .to_csv(...)
    content = re.sub(r'to_csv\((.*?)\)', lambda m: f"to_csv({m.group(1)}, encoding='utf-8-sig')" if 'encoding' not in m.group(1) else m.group(0), content)
    
    with open(file, 'w', encoding='utf-8') as f:
        f.write(content)

print("Encoding fix applied.")
