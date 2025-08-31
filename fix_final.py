#!/usr/bin/env python3

# Final fix for the broken regex in blockchain_generator.py

with open('src/core/blockchain_generator.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find line 518 (index 517) and replace it with a working regex
for i, line in enumerate(lines):
    if i == 517:  # Line 518 (0-indexed)
        # Use a simple regex that works
        lines[i] = "        quoted_match = re.search(r'[\"\\']([^\"\\'
]+)[\"\\']', prompt)\n"
        break

# Write back the fixed content
with open('src/core/blockchain_generator.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed line 518 in blockchain_generator.py")