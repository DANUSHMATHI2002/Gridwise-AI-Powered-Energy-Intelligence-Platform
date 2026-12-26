from src.agent import run_agent
from src.store import EvidenceStore

def test_agent_falls_back_to_local_retrieval_without_key(tmp_path,monkeypatch):
    monkeypatch.delenv('OPENAI_API_KEY',raising=False)
    store=EvidenceStore(tmp_path/'kb.sqlite')
    item={'chunk_id':'a','text':'Wind generation is discussed in the report.','source':'report.txt','source_url':'local','region':'Germany','technology':'wind','page':1,'content_hash':'x'}
    store.add([item])
    result=run_agent('wind generation',store)
    assert result['agent_steps']==0
    assert result['sources'][0]['id']=='S1'
