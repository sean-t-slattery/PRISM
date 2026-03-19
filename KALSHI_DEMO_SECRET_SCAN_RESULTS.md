# KALSHI_DEMO_SECRET_SCAN_RESULTS

## Method 1 — tracked-file private-key block scan
Command (tracked files only):

```bash
python3 - <<'PY'
import subprocess,re
files=subprocess.check_output(['git','ls-files']).decode().splitlines()
pat=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----')
hits=[f for f in files if pat.search(open(f,'r',encoding='utf-8',errors='ignore').read())]
print('PRIVATE_KEY_BLOCK_HITS',len(hits))
for h in hits: print(h)
PY
```

Result:
- `PRIVATE_KEY_BLOCK_HITS 0`

## Method 2 — tracked demo key-id literal scan
Command:

```bash
python3 - <<'PY'
import subprocess,re
files=subprocess.check_output(['git','ls-files']).decode().splitlines()
pat=re.compile(r'KALSHI_DEMO_API_KEY_ID\\s*=\\s*[0-9a-fA-F-]{20,}')
hits=[f for f in files if pat.search(open(f,'r',encoding='utf-8',errors='ignore').read())]
print('DEMO_KEY_ID_LITERAL_HITS',len(hits))
for h in hits: print(h)
PY
```

Result:
- `DEMO_KEY_ID_LITERAL_HITS 0`

## Method 3 — git grep direct key-marker scan
Command:

```bash
git grep -n "BEGIN RSA PRIVATE KEY\\|BEGIN PRIVATE KEY\\|BEGIN OPENSSH PRIVATE KEY"
```

Result:
- no hits

## Residual note
- This scan covers active tracked tree only.
- Historical commits may still contain legacy secret material and require history remediation workflow.
