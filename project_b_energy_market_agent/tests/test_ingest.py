from pathlib import Path
from src.ingest import chunks_for_file

def test_chunk_metadata_and_overlap(tmp_path):
 p=tmp_path/'note.txt'; p.write_text('energy market evidence '*150)
 chunks=chunks_for_file(p,region='Germany',technology='wind',chunk_chars=200,overlap=20)
 assert len(chunks)>1
 assert chunks[0]['region']=='Germany' and chunks[0]['technology']=='wind'
 assert chunks[0]['content_hash']==chunks[-1]['content_hash']
