"""Optional semantic retrieval adapter backed by Chroma and sentence-transformers."""
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer
from src.config import STORAGE

class SemanticEvidenceStore:
    def __init__(self, persist_dir=None, model_name='sentence-transformers/all-MiniLM-L6-v2'):
        self.client = chromadb.PersistentClient(path=str(persist_dir or (STORAGE / 'chroma')))
        self.collection = self.client.get_or_create_collection('energy_evidence', metadata={'hnsw:space':'cosine'})
        self.encoder = SentenceTransformer(model_name)

    def count(self):
        return self.collection.count()

    def add(self, chunks):
        if not chunks:
            return 0
        ids=[x['chunk_id'] for x in chunks]
        existing=set(self.collection.get(ids=ids)['ids'])
        fresh=[x for x in chunks if x['chunk_id'] not in existing]
        if not fresh:
            return 0
        texts=[x['text'] for x in fresh]
        embeddings=self.encoder.encode(texts,normalize_embeddings=True).tolist()
        metadata=[{k:(v if v is not None else '') for k,v in x.items() if k not in {'text','chunk_id'}} for x in fresh]
        self.collection.add(ids=[x['chunk_id'] for x in fresh],documents=texts,metadatas=metadata,embeddings=embeddings)
        return len(fresh)

    def search(self, query, k=5):
        if not self.count():
            return []
        vector=self.encoder.encode([query],normalize_embeddings=True).tolist()
        result=self.collection.query(query_embeddings=vector,n_results=min(int(k),self.count()),include=['documents','metadatas','distances'])
        hits=[]
        for i,doc in enumerate(result['documents'][0]):
            hits.append({'text':doc,**result['metadatas'][0][i],'distance':result['distances'][0][i]})
        return hits

    def list_sources(self):
        rows=self.collection.get(include=['metadatas'])
        grouped={}
        for meta in rows['metadatas']:
            grouped[meta.get('source','unknown')]=grouped.get(meta.get('source','unknown'),0)+1
        return [{'source':name,'chunks':count} for name,count in sorted(grouped.items())]
