"""Bounded tool-using research agent. Its only tool searches the local corpus."""
import json
import os
import re
from src.llm import SYSTEM, extract_facts

TOOLS=[{
    'type':'function',
    'function':{
        'name':'search_energy_corpus',
        'description':'Search the user-indexed energy research corpus. Use focused queries; repeat with alternative terms when evidence is incomplete.',
        'parameters':{'type':'object','properties':{'query':{'type':'string'},'top_k':{'type':'integer','minimum':1,'maximum':8}},'required':['query'],'additionalProperties':False}
    }
}]

def best_sentences(question,hits,limit=3):
    """Free mode: rank sentences from the retrieved passages by shared words. No AI model."""
    stop={'the','a','an','of','in','on','is','are','was','were','what','which','how','much','many','did','does','do','to','and','for','by','new'}
    words=lambda t:set(re.findall(r'[a-z0-9]+',t.lower()))-stop
    wanted=words(question); found={}
    for i,h in enumerate(hits,1):
        for sentence in re.split(r'(?<=[.!?])\s+',' '.join(h['text'].split())):
            score=len(wanted&words(sentence))
            if score and 30<=len(sentence)<=350:
                if re.search(r'\d\s*(GW|MW|TWh|%|percent)',sentence): score+=1
                found.setdefault(sentence,(score,i))
    top=sorted(found.items(),key=lambda x:-x[1][0])[:limit]
    return [(sentence,f'S{i}') for sentence,(score,i) in top]

def run_agent(question,store,k=5,max_tool_rounds=3):
    if not os.getenv('OPENAI_API_KEY'):
        hits=store.search(question,k)
        top=best_sentences(question,hits)
        answer=('**Key sentences from your documents** (keyword matching, not AI-written):\n\n'+'\n'.join(f'- {t} [{sid}]' for t,sid in top)) if top else 'Insufficient indexed evidence. No matching sentences were found.'
        sources=[{'id':f'S{i}','source':h['source'],'url':h['source_url'],'page':h['page'],'region':h['region'],'technology':h['technology'],'excerpt':h['text']} for i,h in enumerate(hits,1)]
        return {'answer':answer,'hits':hits,'sources':sources,'agent_steps':0}

    from openai import OpenAI
    client=OpenAI(); model=os.getenv('OPENAI_MODEL','gpt-4o-mini')
    messages=[{'role':'system','content':SYSTEM+' You are a bounded research agent. You may only use the search_energy_corpus tool. Search more than once if needed, but never claim to have searched external news or the live web. Cite claims using the evidence IDs returned by the tool.'},{'role':'user','content':question}]
    seen={}; steps=0
    for _ in range(max_tool_rounds+1):
        response=client.chat.completions.create(model=model,temperature=0,messages=messages,tools=TOOLS,tool_choice='auto')
        message=response.choices[0].message
        if not message.tool_calls:
            answer=message.content or 'The agent returned no answer.'
            break
        messages.append({'role':'assistant','content':message.content,'tool_calls':[tc.model_dump() for tc in message.tool_calls]})
        for call in message.tool_calls:
            if call.function.name!='search_energy_corpus':
                payload={'error':'Unsupported tool.'}
            else:
                try:
                    args=json.loads(call.function.arguments)
                    query=str(args.get('query',''))[:500]
                    top_k=max(1,min(int(args.get('top_k',k)),8))
                    hits=store.search(query,top_k)
                    tagged=[]
                    for hit in hits:
                        key=hit.get('chunk_id') or (hit.get('source'),hit.get('page'),hit.get('text'))
                        if key not in seen: seen[key]=f'S{len(seen)+1}'
                        sid=seen[key]
                        tagged.append({'id':sid,'source':hit['source'],'page':hit['page'],'region':hit['region'],'technology':hit['technology'],'text':hit['text']})
                    payload={'query':query,'results':tagged}
                except Exception as exc:
                    payload={'error':f'Invalid search request: {type(exc).__name__}'}
            messages.append({'role':'tool','tool_call_id':call.id,'content':json.dumps(payload,ensure_ascii=False)})
        steps+=1
    else:
        answer='The research workflow reached its tool-call limit before producing a final answer. Inspect the retrieved evidence.'

    hits_by_id={}
    for hit in list(seen):
        # Re-query is avoided: store the full hit records during the search loop below.
        pass
    # Recover the exact passages referenced in the conversation's tool results.
    source_records=[]
    for msg in messages:
        if msg.get('role')=='tool':
            try:
                data=json.loads(msg['content'])
                for item in data.get('results',[]):
                    source_records.append({'id':item['id'],'source':item['source'],'url':'user-supplied provenance','page':item['page'],'region':item['region'],'technology':item['technology'],'excerpt':item['text']})
            except Exception:
                continue
    unique={x['id']:x for x in source_records}
    sources=list(unique.values())
    facts_hits=[{'text':s['excerpt'],'source':s['source'],'page':s['page'],'region':s['region'],'technology':s['technology']} for s in sources]
    return {'answer':answer,'hits':facts_hits,'sources':sources,'agent_steps':steps}