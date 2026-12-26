import sqlite3
from src.config import DB

class EvidenceStore:
    def __init__(self,db_path=DB): self.db_path=str(db_path); self._init()
    def _connect(self):
        c=sqlite3.connect(self.db_path); c.row_factory=sqlite3.Row; return c
    def _init(self):
        with self._connect() as c:
            c.execute('''CREATE TABLE IF NOT EXISTS chunks (chunk_id TEXT PRIMARY KEY, text TEXT NOT NULL, source TEXT, source_url TEXT, region TEXT, technology TEXT, page INTEGER, content_hash TEXT)''')
            c.execute('CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(chunk_id UNINDEXED, text, source, region, technology)')
    def add(self,chunks):
        added=0
        with self._connect() as c:
            for x in chunks:
                cur=c.execute('INSERT OR IGNORE INTO chunks VALUES (?,?,?,?,?,?,?,?)',(x['chunk_id'],x['text'],x['source'],x['source_url'],x['region'],x['technology'],x['page'],x['content_hash']))
                if cur.rowcount:
                    c.execute('INSERT INTO chunks_fts(chunk_id,text,source,region,technology) VALUES (?,?,?,?,?)',(x['chunk_id'],x['text'],x['source'],x['region'],x['technology'])); added+=1
        return added
    def count(self):
        with self._connect() as c: return c.execute('SELECT COUNT(*) FROM chunks').fetchone()[0]
    def search(self,query,k=5):
        terms=' OR '.join('"'+t.replace('"','')+'"' for t in query.split() if len(t)>1)
        if not terms:return []
        with self._connect() as c:
            try: rows=c.execute('''SELECT ch.*, bm25(chunks_fts) AS rank FROM chunks_fts f JOIN chunks ch ON ch.chunk_id=f.chunk_id WHERE chunks_fts MATCH ? ORDER BY rank LIMIT ?''',(terms,int(k))).fetchall()
            except sqlite3.OperationalError: return []
        return [dict(r) for r in rows]
    def list_sources(self):
        with self._connect() as c: return [dict(r) for r in c.execute('SELECT source,COUNT(*) chunks,MAX(content_hash) hash FROM chunks GROUP BY source ORDER BY source')]
