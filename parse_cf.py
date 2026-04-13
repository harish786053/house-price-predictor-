import re

try:
    with open('cf_log.txt', 'r', encoding='utf-16le') as f:
        content = f.read()
        match = re.search(r'(https://[a-zA-Z0-9-]+\.trycloudflare\.com)', content)
        if match:
            print("FOUND_URL:", match.group(1))
        else:
            print("NO URL YET")
except Exception as e:
    print("ERROR:", e)
