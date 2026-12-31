with open('index.html', 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()

import re
print("=== Audio tag ===")
for m in re.finditer(r'<audio[^>]*>', text):
    print(m.group(0))

print("=== Music CSS ===")
m_css = re.search(r'#music\s*\{[^}]+\}', text)
if m_css:
    print(m_css.group(0))

print("=== Music JS ===")
for s in re.findall(r'<script[^>]*>(.*?)</script>', text, re.DOTALL):
    if 'song' in s or 'music' in s:
        print(s)
