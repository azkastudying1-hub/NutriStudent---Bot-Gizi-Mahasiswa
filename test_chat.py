import os, traceback
from langchain.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI

k = open('.env.example','r',encoding='utf-8').read().strip().split('=',1)[1]
os.environ['GOOGLE_API_KEY'] = k
print('Initializing chat client...')
client = ChatGoogleGenerativeAI(model='gemini-2.0-flash-lite', client_args={'timeout':30})
print('Invoking chat...')
try:
    resp = client.invoke([HumanMessage(content='Halo, apa kabar?')])
    print('Response:', resp)
except Exception:
    print('Chat failed, traceback:')
    traceback.print_exc()
