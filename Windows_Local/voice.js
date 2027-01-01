()=>{
let current=null
const el=id=>document.getElementById(id)
function status(s){el('status').textContent=s}
function finish(v,s){
 if(current!==v)return
 current=null
 clearTimeout(v.timer)
 v.stream?.getTracks().forEach(t=>t.stop())
 v.socket?.close()
 v.node?.disconnect()
 v.ctx?.close()
 el('call').textContent='開始即時語音'
 status(s)
}
window.stopVoice=()=>{if(current)finish(current,'通話已結束')}
window.addEventListener('pagehide',window.stopVoice)
document.addEventListener('click',async ev=>{
 if(!ev.target.closest('#call'))return
 if(current)return window.stopVoice()
 if(!HAS_KEY)return status('請先設定 GEMINI_API_KEY，再重新啟動小冰。')
 let v=current={end:0,players:new Set()}
 el('call').textContent='結束通話'
 status('請允許使用麥克風…')
 try{
 let ctx=v.ctx=new AudioContext()
 await ctx.resume()
 let stream=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true,autoGainControl:true}})
 if(current!==v){stream.getTracks().forEach(t=>t.stop());return}
 v.stream=stream
 status('正在連線 Gemini Live…')
 let url=new URL('live?t=TOKEN_HERE',location.href)
 url.protocol=location.protocol==='https:'?'wss:':'ws:'
 let ws=v.socket=new WebSocket(url)
 ws.binaryType='arraybuffer'
 v.timer=setTimeout(()=>finish(v,'連線逾時，請重試或上傳錄音。'),35000)
 ws.onclose=()=>finish(v,'語音已中斷。按「開始即時語音」重新連線，請先核對上一筆提案。')
 ws.onmessage=event=>{
 if(current!==v)return
 if(typeof event.data==='string'){
 let d=JSON.parse(event.data)
 if(d.error)return finish(v,d.error)
 if(d.caption)status(d.caption)
 if(d.stop){for(let p of v.players)p.stop();v.end=0}
 if(d.ready){
 clearTimeout(v.timer)
 status('小冰正在聽 • 可以開始說話了')
 let src=ctx.createMediaStreamSource(stream),node=v.node=ctx.createScriptProcessor(4096,1,1)
 node.onaudioprocess=e=>{
 if(ws.readyState!==1||ws.bufferedAmount>64000||(d.guard&&ctx.currentTime<v.end))return
 let f=e.inputBuffer.getChannelData(0),ratio=ctx.sampleRate/16000
 let pcm=new Int16Array(Math.floor(f.length/ratio))
 for(let i=0;i<pcm.length;i++)pcm[i]=Math.max(-1,Math.min(1,f[Math.floor(i*ratio)]))*32767
 ws.send(pcm.buffer)
 }
 src.connect(node);node.connect(ctx.destination);v.source=src
 }
 return
 }
 let pcm=new Int16Array(event.data),buf=ctx.createBuffer(1,pcm.length,24000)
 buf.copyToChannel(Float32Array.from(pcm,x=>x/32768),0)
 let p=ctx.createBufferSource()
 p.buffer=buf;p.connect(ctx.destination)
 v.players.add(p);p.onended=()=>v.players.delete(p)
 let at=Math.max(ctx.currentTime,v.end)
 p.start(at);v.end=at+buf.duration
 }
 }catch(e){if(current===v)finish(v,'無法啟動（'+e.name+'），請檢查麥克風權限及裝置。')}
})
}
