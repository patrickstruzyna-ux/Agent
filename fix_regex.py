#!/usr/bin/env python3

# Script to fix the broken regex in blockchain_generator.py

with open('src/core/blockchain_generator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the broken multi-line regex with a correct single-line version
broken_regex = '''quoted_match = re.search(r'["\']([^"\'
]+)["\']', prompt)'''
fixed_regex = '''quoted_match = re.search(r'["\']([^"\'
]+)["\']', prompt)'''

content = content.replace(broken_regex, fixed_regex)

# Write back the fixed content
with open('src/core/blockchain_generator.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed the regex pattern in blockchain_generator.py")