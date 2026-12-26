from pathlib import Path
import hashlib
import re
import pandas as pd
from pypdf import PdfReader
from src.config import ALLOWED,MAX_FILE_MB

def extract_text(path: Path):
    if path.suffix.lower() not in ALLOWED: raise ValueError(f'Unsupported file type: {path.suffix}')
    if path.stat().st_size>MAX_FILE_MB*1024*1024: raise ValueError(f'File exceeds {MAX_FILE_MB} MB limit.')
    ext=path.suffix.lower()
    if ext=='.pdf':
        reader=PdfReader(str(path)); pages=[]
        for i,page in enumerate(reader.pages,1):
            text=page.extract_text() or ''
            if text.strip(): pages.append((i,text))
        return pages
    if ext=='.csv':
        df=pd.read_csv(path).fillna('')
        return [(1,df.to_string(index=False))]
    return [(1,path.read_text(encoding='utf-8',errors='replace'))]

def chunks_for_file(path: Path, source_url='', region='unspecified', technology='unspecified', chunk_chars=1100, overlap=160):
    digest=hashlib.sha256(path.read_bytes()).hexdigest(); result=[]
    for page,text in extract_text(path):
        clean=re.sub(r'\\s+',' ',text).strip()
        if not clean: continue
        start=0; part=0
        while start<len(clean):
            end=min(start+chunk_chars,len(clean)); piece=clean[start:end].strip()
            if piece:
                result.append({'chunk_id':f'{digest[:12]}-{page}-{part}','text':piece,'source':path.name,'source_url':source_url or 'user-uploaded','region':region,'technology':technology,'page':page,'content_hash':digest})
            if end==len(clean): break
            start=end-overlap; part+=1
    return result
