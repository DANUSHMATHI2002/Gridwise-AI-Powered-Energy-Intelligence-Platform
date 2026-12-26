import argparse,json
from pathlib import Path
from src.store_factory import get_store
from src.workflows import research

def main():
 p=argparse.ArgumentParser(); p.add_argument('--file',default='evaluation/questions.jsonl'); args=p.parse_args(); store=get_store()
 rows=[json.loads(x) for x in Path(args.file).read_text().splitlines() if x.strip()]
 for row in rows:
  result=research(row['question'],store,row.get('k',5))
  print(json.dumps({'id':row['id'],'retrieved':result['retrieved'],'answer':result['answer'],'expected_sources':row.get('expected_sources',[])},ensure_ascii=False))
 print('Note: human-labelled relevance and citation correctness must be scored; this runner does not fabricate quality metrics.')
if __name__=='__main__':main()
