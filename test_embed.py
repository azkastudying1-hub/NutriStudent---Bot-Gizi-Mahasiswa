import os, traceback
k=open('.env.example','r',encoding='utf-8').read().strip().split('=',1)[1]
os.environ['GOOGLE_API_KEY']=k
from langchain_google_genai import GoogleGenerativeAIEmbeddings
print('Initializing embedding model...')
emb=GoogleGenerativeAIEmbeddings(model='gemini-embedding-2-preview', client_args={'timeout':30})
print('Calling embed_query...')
try:
    v=emb.embed_query('test embedding connectivity')
    print('Success, len:', len(v))
except Exception:
    print('Embed failed, traceback:')
    traceback.print_exc()
