from src.llm import extract_facts
from src.agent import run_agent

def research(question,store,k=5):
    agent=run_agent(question,store,k)
    facts=extract_facts(question,agent['hits'])
    return {'answer':agent['answer'],'facts':facts,'sources':agent['sources'],'retrieved':len(agent['sources']),'agent_steps':agent['agent_steps']}

def compare_sources(question,store,k=10):
    hits=store.search(question,k)
    grouped={}
    for h in hits: grouped.setdefault(h['source'],[]).append(h)
    return [{'source':name,'passages':items} for name,items in grouped.items()]
