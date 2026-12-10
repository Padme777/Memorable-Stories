import asyncio, http.server, threading, functools, base64, json, urllib.parse
from playwright.async_api import async_playwright
h=functools.partial(http.server.SimpleHTTPRequestHandler, directory='/home/claude/memorable-stories/brand'); h.log_message=lambda *a:None
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8799),h); threading.Thread(target=srv.serve_forever,daemon=True).start()
BEATS=[[10.6,.15],[18.4,.35],[25.0,.55],[35.7,.75],[54.9,1]]; FPS=30; T=69.6
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=await b.new_page(viewport={'width':1080,'height':1920})
    q=urllib.parse.urlencode(dict(beats=json.dumps(BEATS),x=215,y=330,s=0.82,finale='fire',appear=0))
    await pg.goto('http://127.0.0.1:8799/meter_seq.html?'+q); await pg.wait_for_function('window.__ready')
    for i in range(int(T*FPS)):
      d=await pg.evaluate(f'(draw({i/FPS}), grab())')
      open(f'/tmp/mseq30/{i:05d}.png','wb').write(base64.b64decode(d.split(',')[1]))
    await b.close()
asyncio.run(main())
