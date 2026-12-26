import os
import streamlit as st
from dotenv import load_dotenv
from src.config import UPLOADS
from src.ingest import chunks_for_file
from src.store_factory import get_store
from src.workflows import research
load_dotenv()
st.set_page_config(page_title='GRIDWISE | Market Intelligence',page_icon='◈',layout='wide')
st.markdown('''<style>
.stApp{background:linear-gradient(145deg,#080d16 0%,#0b1320 65%,#111c2b 100%);color:#e8eef7}
[data-testid="stMetric"]{background:#111a29;border:1px solid #233148;padding:15px;border-radius:12px}
[data-testid="stSidebar"]{background:#0d1522;border-right:1px solid #233148}
.block-container{padding-top:1.6rem;max-width:1500px}
.smallcap{color:#8ea0b8;font-size:11px;letter-spacing:.16em;text-transform:uppercase}
</style>''',unsafe_allow_html=True)
st.markdown('<div class="smallcap">GRIDWISE / INTELLIGENCE DESK / EVIDENCE-FIRST AI</div>',unsafe_allow_html=True)
st.title('Energy Market Intelligence')
st.caption('Research agent for public energy reports · Retrieval-augmented generation · Source-grounded answers')
store=get_store()
with st.sidebar:
    st.markdown('### KNOWLEDGE BASE')
    st.metric('Indexed evidence chunks',store.count())
    uploads=st.file_uploader('Add research documents',type=['pdf','txt','md','csv'],accept_multiple_files=True,help='Maximum 25 MB per file. Text-based PDFs supported; scanned PDFs require OCR.')
    url=st.text_input('Source URL / provenance')
    region=st.text_input('Region',value='unspecified'); tech=st.text_input('Technology',value='unspecified')
    if st.button('Ingest documents',type='primary',use_container_width=True):
        if not uploads: st.warning('Select at least one document.')
        else:
            total=0
            for f in uploads:
                path=UPLOADS/f.name; path.write_bytes(f.getbuffer())
                try: total+=store.add(chunks_for_file(path,url,region,tech))
                except Exception as e: st.error(f'{f.name}: {e}')
            st.success(f'Added {total} new evidence chunks.')
    st.markdown('---')
    st.caption('LLM synthesis: '+('enabled' if os.getenv('OPENAI_API_KEY') else 'free mode (no AI model)'))
    st.caption('Local SQLite full-text index · No external vector service required')
left,right=st.columns([1.55,1])
with left:
    st.markdown('### RESEARCH QUERY')
    question=st.text_area('Ask an evidence-based question',placeholder='What does the latest report say about European offshore wind capacity and which regions are mentioned?',height=115,label_visibility='collapsed')
    k=st.slider('Evidence passages',3,12,6)
    run=st.button('Run research workflow',type='primary',use_container_width=True)
with right:
    st.markdown('### AGENT CAPABILITIES')
    st.markdown('- **Retrieve** relevant passages from indexed documents\n- **Synthesize** with source-level citations\n- **Extract** structured facts into JSON\n- **Abstain** when evidence is missing\n- **Inspect** provenance and original excerpts')
if run:
    if not question.strip(): st.warning('Enter a research question.')
    elif not store.count(): st.warning('Ingest at least one report first.')
    else:
        with st.spinner('Retrieving evidence and validating the response...'): result=research(question,store,k)
        st.markdown('---'); a,b=st.columns(2); a.metric('Evidence passages retrieved',result['retrieved']); b.metric('Structured facts extracted',len(result['facts'].get('facts',[])))
        st.markdown('### RESEARCH BRIEF'); st.write(result['answer'])
        st.markdown('### STRUCTURED FACT EXTRACTION'); st.json(result['facts'])
        st.markdown('### EVIDENCE REGISTER')
        for s in result['sources']:
            with st.expander(f"[{s['id']}] {s['source']} · page {s['page']} · {s['region']} / {s['technology']}"):
                st.write(s['excerpt']); st.caption(s['url'])
        st.download_button('Download research result (JSON)',__import__('json').dumps(result,indent=2).encode(),file_name='gridwise_research_result.json',mime='application/json')
else:
    st.markdown('---'); st.markdown('### START HERE')
    st.write('Upload public market reports, system-operator publications or research notes. Then ask a question and inspect every cited passage. The app does not claim to know facts outside the indexed corpus.')
with st.expander('Security, quality and limitations'):
    st.write('Uploaded files are stored locally. Retrieved content is treated as untrusted data; prompt injection cannot be eliminated. LLM answers require human verification. Text extraction does not OCR scanned PDFs. SQLite FTS is a transparent lexical retrieval baseline, not a semantic vector database. This is a research assistant, not a trading or execution system.')