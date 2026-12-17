# Render the ABSURD-O-METER overlay (600x720 top-left crop) for #13 at 30 fps -> /tmp/mseq13/NNNNN.png
import asyncio, http.server, threading, functools, base64, json, urllib.parse, os, sys
h=functools.partial(http.server.SimpleHTTPRequestHandler, directory='/home/claude/memorable-stories/brand'); h.log_message=lambda *a:None
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8799),h); threading.Thread(target=srv.serve_forever,daemon=True).start()
# cold open: ABSURD! through the hook, tape-rewind to MILD, then skins / dollars / queen / brother quit / "Dragon Lore is coming"
COLD={'until':3.45,'rw':0.45,'finale':'fire','ignite':1.41}   # meter + board catch fire on the rook hit
BEATS=[[3.9,0],[7.42,.25],[16.09,.45],[18.7,.68],[26.56,1]]; PUNCH=[]; FPS=30; T=float(sys.argv[1]) if len(sys.argv)>1 else 56.95
OUT='/tmp/mseq13'; os.makedirs(OUT,exist_ok=True)
async def main():
  from playwright.async_api import async_playwright
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=await b.new_page(viewport={'width':1080,'height':1920})
    q=urllib.parse.urlencode(dict(beats=json.dumps(BEATS),x=215,y=330,s=0.82,finale='explode',appear=0,cold=json.dumps(COLD),punches=json.dumps(PUNCH)))
    await pg.goto('http://127.0.0.1:8799/meter_seq.html?'+q); await pg.wait_for_function('window.__ready')
    for i in range(int(os.environ.get('START','0')),int(T*FPS)):
      d=await pg.evaluate(f'(draw({i/FPS}), grab())')
      open(f'{OUT}/{i:05d}.png','wb').write(base64.b64decode(d.split(',')[1]))
    await b.close()
asyncio.run(main())
