import json
import io
import pandas as pd
import streamlit as st
from extractor import extract, parse

st.set_page_config(page_title='Metadata Studio',page_icon='🌐',layout='wide')
st.markdown('''<style>[data-testid="stSidebar"]{background:#101d32;} [data-testid="stSidebar"] *{color:#f4f2ed;} [data-testid="stMetric"]{background:#fff;border:1px solid #ddd8ce;border-radius:12px;padding:18px;} </style>''',unsafe_allow_html=True)
st.title('Web Page Metadata Extractor')
st.caption('METADATA STUDIO  /  SEO & WEB INTELLIGENCE')
st.sidebar.title('Metadata Studio')
mode=st.sidebar.radio('Workspace',['Single URL','Batch URLs','History','Demo'])
st.sidebar.caption('Local desktop use only. Inspect authorized public pages.')
if 'history' not in st.session_state: st.session_state.history=[]
if mode=='Demo':
    st.session_state.results=[parse('<html lang="en"><head><title>Example Store</title><meta name="description" content="Demo storefront"><meta property="og:title" content="Example Store"><link rel="canonical" href="https://example.com/"></head><body><h1>Welcome</h1><a href="/shop">Shop</a></body></html>','https://example.com/')]
elif mode=='History':
    st.session_state.results=st.session_state.history
else:
    with st.form('extract'):
        urls=st.text_input('Website URL',placeholder='https://example.com') if mode=='Single URL' else st.text_area('One URL per line (maximum 10)')
        go=st.form_submit_button('Extract metadata',type='primary')
    if go:
        results=[]
        for url in list(dict.fromkeys(u.strip() for u in urls.splitlines() if u.strip()))[:10]:
            try:
                with st.spinner('Extracting '+url): results.append(extract(url))
            except Exception as e: st.error(f'{url}: {e}')
        st.session_state.results=results
        st.session_state.history=(results+st.session_state.history)[:30]
results=st.session_state.get('results',[])
if results:
    idx=st.selectbox('Extracted page',range(len(results)),format_func=lambda i: results[i]['url'])
    r=results[idx]
    st.subheader(r['title'] or 'Untitled page')
    st.write(r['url'])
    for col,key,label in zip(st.columns(4),['meta','open_graph','twitter','links'],['Meta tags','Open Graph','Twitter cards','Links']): col.metric(label,len(r[key]))
    tabs=st.tabs(['Overview','Meta tags','Open Graph','Twitter','Structured data','Headings','Links','Images','SEO checks','Export'])
    with tabs[0]: st.json({k:v for k,v in r.items() if not isinstance(v,list)})
    for tab,key in zip(tabs[1:9],['meta','open_graph','twitter','structured','headings','links','images','checks']):
        with tab:
            if key=='structured': st.json(r[key])
            else: st.dataframe(pd.DataFrame(r[key]),use_container_width=True)
    with tabs[9]:
        st.download_button('Download all results (JSON)',json.dumps(results,ensure_ascii=False,indent=2),'metadata.json','application/json')
        rows=[{'url':x['url'],'title':x['title'],'description':x['description'],'canonical':x['canonical']} for x in results]
        # Protect spreadsheet users from formula injection.
        def safe(v): return "'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v
        frame=pd.DataFrame(rows).apply(lambda c:c.map(safe))
        st.download_button('Download summary CSV',frame.to_csv(index=False),'metadata.csv','text/csv')
        buf=io.BytesIO()
        with pd.ExcelWriter(buf,engine='openpyxl') as writer: frame.to_excel(writer,index=False)
        st.download_button('Download summary Excel',buf.getvalue(),'metadata.xlsx')
else: st.info('Enter a URL or choose Demo to explore the interface.')
