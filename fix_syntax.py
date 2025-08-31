#!/usr/bin/env python3

# Script to fix the broken regex in blockchain_generator.py

with open('src/core/blockchain_generator.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Fix line 518 (index 517) which contains the broken regex
if len(lines) > 517:
    # Replace the broken line with the correct regex using triple quotes
    fixed_line = '''        quoted_match = re.search(r'["\']([^"\'
]+)["\']', prompt)
'''
    lines[517] = fixed_line
    
    # Check if line 519 (index 518) is a continuation and remove it
    if len(lines) > 518 and '+)' in lines[518]:
        lines[518] = ""

# Write back the fixed content
with open('src/core/blockchain_generator.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed the syntax error in blockchain_generator.py")