from pathlib import Path
import secrets, os, json, base64
root=Path(__file__).resolve().parents[1]
p=root/'secret-mysql.yaml'
if p.exists():raise SystemExit('Secret already exists; not overwriting.')
data={'username':'appuser','password':secrets.token_urlsafe(24),'root-password':secrets.token_urlsafe(24)}
doc={'apiVersion':'v1','kind':'Secret','metadata':{'name':'mysql-pass'},'type':'Opaque','data':{k:base64.b64encode(v.encode()).decode() for k,v in data.items()}}
fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
with os.fdopen(fd,'w') as f:json.dump(doc,f,indent=2)
print('Generated secret-mysql.yaml (values not displayed).')
