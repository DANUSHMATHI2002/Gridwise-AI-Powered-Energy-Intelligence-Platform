from src.store import EvidenceStore

def test_store_deduplicates_and_retrieves(tmp_path):
 s=EvidenceStore(tmp_path/'test.sqlite')
 item={'chunk_id':'abc','text':'offshore wind generation capacity increased','source':'report.pdf','source_url':'https://example.com','region':'Germany','technology':'wind','page':2,'content_hash':'hash'}
 assert s.add([item])==1; assert s.add([item])==0
 assert s.count()==1
 assert s.search('offshore wind',3)[0]['source']=='report.pdf'
