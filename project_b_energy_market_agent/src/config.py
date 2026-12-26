from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
STORAGE=ROOT/'storage'; UPLOADS=STORAGE/'uploads'; DB=STORAGE/'knowledge.sqlite3'
for p in (STORAGE,UPLOADS): p.mkdir(parents=True,exist_ok=True)
MAX_FILE_MB=25
ALLOWED={'.pdf','.txt','.md','.csv'}
