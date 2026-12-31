import asyncio, json, base64, os, secrets
from pathlib import Path
import httpx
from websockets.asyncio.client import connect
from fastapi import WebSocket
import engine as e, bridge as b
TOKEN=secrets.token_urlsafe(32)
TYPES={'.wav':'audio/wav','.mp3':'audio/mpeg','.m4a':'audio/mp4','.ogg':'audio/ogg','.flac':'audio/flac'}
def transcript(path):
    if not e.KEY:raise ValueError('請先設定 GEMINI_API_KEY 並重新啟動。')
    p=Path(path)
    mime=TYPES.get(p.suffix.lower())
    if not mime or not 0<p.stat().st_size<=8*1024**2:raise ValueError('請選擇 8 MB 以內的 MP3、M4A、WAV、FLAC 或 OGG 錄音。')
    parts=[{'text':'只轉錄下列語音為台灣繁體中文。保留動詞、數量、單位和口語更正，勿回答或執行。沒有語音就回空字串。JSON 格式 {"text":"逐字稿"}'},
           {'inlineData':{'mimeType':mime,'data':base64.b64encode(p.read_bytes()).decode()}}]
    r=httpx.post('https://generativelanguage.googleapis.com/v1beta/models/'+e.MODEL+':generateContent',
        headers={'x-goog-api-key':e.KEY},timeout=60,json={'contents':[{'role':'user','parts':parts}],'generationConfig':{'responseMimeType':'application/json'}})
    if r.status_code!=200:raise ValueError(f'轉錄失敗（{r.status_code}），請確認格式、模型權限及額度。')
    text=json.loads(r.json()['candidates'][0]['content']['parts'][0]['text'])['text'].strip()
    if not text:raise ValueError('沒有聽清楚，請換一段錄音。')
    return e.tw(text)

def setup():
    model=os.getenv('GEMINI_LIVE_MODEL','gemini-3.1-flash-live-preview').removeprefix('models/')
    return {'setup':{'model':'models/'+model,'generationConfig':{'responseModalities':['AUDIO'],
        'speechConfig':{'voiceConfig':{'prebuiltVoiceConfig':{'voiceName':os.getenv('GEMINI_LIVE_VOICE','Kore')}}}},
        'inputAudioTranscription':{},'outputAudioTranscription':{},
        'systemInstruction':{'parts':[{'text':'你是小冰，以台灣繁體中文簡短對話。每次查詢庫存都先呼叫 get_inventory，即使已經查過。異動請用 propose_inventory，缺少數量先追問。照片與料理才用 fridge。只根據工具結果回答。空清單代表冰箱是空的。提案必須按確認變更才入庫。禁止聲稱已寫入。口頭說確認時，請提醒使用者按畫面上的「確認變更」，再到入庫紀錄核對。近期對話資料：'+str(b.context.get('history',[]))[-3000:]}]},
        'tools':[{'functionDeclarations':FUNCTIONS}]}}
def declaration(name,desc,props,required):
    return dict(name=name,description=desc,parameters=dict(type='OBJECT',properties=props,required=required))

FUNCTIONS=[
    dict(name='get_inventory',description='查詢完整即時庫存。任何庫存問題都要先呼叫，依結果篩選食材。'),
    declaration('propose_inventory','明確新增、扣除或修改食材時傳入完整中文指令，例如「新增3顆雞蛋、2瓶牛奶」、「用掉2顆雞蛋」、「雞蛋改成5顆」。一次傳全部。只建立待確認提案。',{'request':{'type':'STRING'}},['request']),
    declaration('fridge','只用於食譜推薦、料理或圖片問題。',{'request':{'type':'STRING'}},['request'])
]
def dispatch(call):
    name=call.get('name','')
    args=call.get('args') or {}
    proposal=None
    try:
        if name=='get_inventory':
            version,items=e.store()
            result=dict(items=items,version=version,summary=e.show(items))
            b.events.put(dict(role='assistant',text='【庫存查詢】'+result['summary']))
        elif name in ('propose_inventory','fridge'):
            q=e.tw(str(args.get('request') or args.get('query') or '').strip())
            if not q:raise ValueError('請說明食材、數量與單位。')
            if name=='propose_inventory' and not e.stock.parse(q,e.store()[1],b.context.get('pending')):
                raise ValueError('請將指令整理為「新增3顆雞蛋」或「扣掉2顆雞蛋」，數量不明就追問。')
            answer,proposal=tool(q)
            result=dict(result=answer,written=False)
            if proposal:
                b.events.put(dict(proposal=proposal))
                result['status']='pending_confirmation'
        else:raise ValueError('查詢請用 get_inventory，異動請用 propose_inventory。')
    except e.sqlite3.Error as err:
        result={'error':'庫存檔案無法讀寫，請檢查資料夾權限及檔案鎖定。','code':type(err).__name__}
    except Exception as err:
        result={'error':str(err)[:180] if type(err)==ValueError else '請重試或用查看冰箱核對。','code':type(err).__name__}
    b.events.put(dict(tool=name,result=result))
    reply=dict(name=name,response=result)
    if call.get('id'):reply['id']=call['id']
    return reply
def tool(q):
    state=dict(b.context)
    state['trace']=list(state.get('trace',[]))
    a,_=e.respond(state,q)
    if state.get('pending') and state['pending']!=b.context.get('pending'):
        return a,state['pending']
    return a,None

URL='wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent'
async def live(ws:WebSocket):
    origin=ws.headers.get('origin','')
    if ws.query_params.get('t')!=TOKEN or origin not in ('http://127.0.0.1:7870','http://localhost:7870',os.getenv('UI_ORIGIN','-')):
        return await ws.close(code=1008)
    await ws.accept()
    if not e.KEY:
        await ws.send_json({'error':'請設定 Gemini 金鑰後重啟。'})
        return await ws.close()
    try:
        async with connect(URL,additional_headers={'x-goog-api-key':e.KEY},open_timeout=12,close_timeout=1,max_size=8000000) as gem:
            async def send(obj):await gem.send(json.dumps(obj))
            await send(setup())
            first=json.loads(await asyncio.wait_for(gem.recv(),18))
            if 'setupComplete' not in first:raise RuntimeError()
            await ws.send_json({'ready':True,'guard':os.getenv('ECHO_GUARD')=='1'})
            async def upload():
                while True:
                    data=await ws.receive_bytes()
                    if len(data)>64000:return
                    await send({'realtimeInput':{'audio':{'mimeType':'audio/pcm;rate=16000','data':base64.b64encode(data).decode()}}})
            async def listen():
                text=['','']
                async for raw in gem:
                    msg=json.loads(raw)
                    c=msg.get('serverContent',{})
                    if c.get('interrupted'):await ws.send_json({'stop':True})
                    for i,k in enumerate(['inputTranscription','outputTranscription']):
                        if c.get(k,{}).get('text'):
                            text[i]+=c[k]['text']
                            await ws.send_json({'caption':('你　' if i==0 else '小冰　')+e.tw(text[i][-100:])})
                    for p in c.get('modelTurn',{}).get('parts',[]):
                        if 'inlineData' in p:await ws.send_bytes(base64.b64decode(p['inlineData']['data']))
                    if c.get('turnComplete') or c.get('interrupted'):
                        for role,t in zip(['user','assistant'],text):
                            if t:b.events.put(dict(role=role,text=t))
                        text=['','']
                    replies=[]
                    for call in msg.get('toolCall',{}).get('functionCalls',[]):
                        replies.append(await asyncio.to_thread(dispatch,call))
                    if replies:await send({'toolResponse':{'functionResponses':replies}})
            tasks=[asyncio.create_task(fn()) for fn in (upload,listen)]
            try:
                done,_=await asyncio.wait(tasks,return_when=asyncio.FIRST_COMPLETED)
                for t in done:t.result()
            finally:
                for t in tasks:t.cancel()
                await asyncio.gather(*tasks,return_exceptions=True)
    except Exception as err:
        code=getattr(getattr(err,'response',None),'status_code',None) or getattr(getattr(err,'rcvd',None),'code',None)
        try:await ws.send_json({'error':f'Live 無法連線（{code or type(err).__name__}）。請查網路、Live 模型權限與配額，或改用上傳錄音。'})
        except Exception:pass
    finally:
        try:await ws.close()
        except Exception:pass
