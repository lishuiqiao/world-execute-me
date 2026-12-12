"""Offline projection room. Local GET/HEAD, conditional requests and single byte ranges.
Never serves the parent folder, source score, Blender files or arbitrary workspace paths.
"""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit,unquote
from functools import lru_cache
from email.utils import formatdate
import sys,re,gzip,socket
ROOT=Path(__file__).resolve().parent
PUBLIC=set(('index.html tide.css orbit.svg weave.js current.js motion.js stamps.js '
            'player.js atlas.js three.min.js instrument.js orrery.js cover.js '
            'DeepSeek-ASCII.mp4 DeepSeek-Linework.mp4 ASCII-Seek.mp4 ASCII-Base.mp4 '
            'NoReply.mp4 Crossing.mp4 ASCII-Preview.mp4 Whale-Rig.svg Whale.svg Character.png Details.jpg '
            'keepsakes.html keepsakes.css keepsakes.js optical.js memory-0.js memory-1.js memory-2.js '
            'memory-0.webp memory-1.webp memory-2.webp').split())
PROJECT='window.tidalProject=true' in (ROOT/'current.js').read_text(encoding='utf-8')
if PROJECT:
    PUBLIC={name for name in PUBLIC if not name.endswith('.mp4') and name!='Details.jpg'}
MIMES={'js':'text/javascript; charset=utf-8','css':'text/css; charset=utf-8','html':'text/html; charset=utf-8',
       'svg':'image/svg+xml','webp':'image/webp','mp4':'video/mp4','jpg':'image/jpeg','png':'image/png'}
def asset(name):
    return name in PUBLIC or re.fullmatch(r'still(?:[0-9]|1[01])\.webp|strips/[ab]\d{3}\.webp',name)
def interval(value,n):
    if not value:return None
    m=re.fullmatch(r'bytes=(\d{0,17})-(\d{0,17})',value.strip())
    if not m or not any(m.groups()):return False
    a,b=m.groups()
    start=int(a) if a else max(0,n-int(b))
    stop=min(n-1,int(b)) if a and b else n-1
    return (start,stop) if start<=stop else False
@lru_cache(44)
def packed(p,stamp,gz):
    data=p.read_bytes()
    return gzip.compress(data,compresslevel=5,mtime=0) if gz else data

class Handler(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    disable_nagle_algorithm=True
    def handle(self):
        # A seek normally cancels the preceding Range request mid-read.
        try:super().handle()
        except (ConnectionError,TimeoutError):self.close_connection=True
    def do_HEAD(self):self.respond(False)
    def do_GET(self):self.respond(True)
    def log_message(self,*args):pass
    def respond(self,content):
        url=urlsplit(self.path)
        name=unquote(url.path).lstrip('/') or 'index.html'
        if not asset(name):return self.send_error(404)
        p=ROOT/name
        try:
            if not p.resolve().is_relative_to(ROOT):return self.send_error(404)
            stat=p.stat()
        except OSError:return self.send_error(404)
        ext=p.suffix[1:]
        token=f'{stat.st_mtime_ns:x}-{stat.st_size:x}'
        accepts=self.headers.get('Accept-Encoding','').lower()
        allows=any(a.split(';',1)[0].strip()=='gzip' and not re.search(r';\s*q\s*=\s*0(?:\.0*)?\s*$',a) for a in accepts.split(','))
        text=ext in ('js','html','svg','css')
        gz=text and allows and not self.headers.get('Range')
        data=packed(p,token,gz) if text else None
        etag='"'+token+('-z' if gz else '')+'"'
        n=len(data) if data else stat.st_size
        if self.headers.get('If-None-Match')==etag:
            self.send_response(304);self.send_header('ETag',etag);self.end_headers();return
        seg=interval(self.headers.get('Range'),n) if self.headers.get('If-Range',etag)==etag else None
        if seg is False:
            self.send_response(416);self.send_header('Content-Range',f'bytes */{n}')
            self.send_header('Content-Length','0');self.end_headers();return
        lo,hi=seg if seg else (0,n-1)
        self.send_response(206 if seg else 200)
        self.send_header('Content-Type',MIMES[ext]);self.send_header('Content-Length',str(hi-lo+1))
        self.send_header('ETag',etag);self.send_header('Accept-Ranges','bytes')
        self.send_header('Last-Modified',formatdate(stat.st_mtime,usegmt=True))
        # Version changes in HTML select fresh assets. HTML itself revalidates on every open.
        pref='private, max-age=86400' if 'v=' in url.query and ext not in ('html','mp4') and name!='current.js' else 'private, no-cache'
        self.send_header('Cache-Control',pref)
        if text:self.send_header('Vary','Accept-Encoding')
        if gz:self.send_header('Content-Encoding','gzip')
        if seg:self.send_header('Content-Range',f'bytes {lo}-{hi}/{n}')
        self.end_headers()
        if not content:return
        try:
            if data is not None:self.wfile.write(data[lo:hi+1]);return
            with p.open('rb') as source:
                source.seek(lo)
                remaining=hi-lo+1
                buffer=memoryview(bytearray(min(remaining,256*1024)))
                while remaining:
                    count=source.readinto(buffer[:remaining])
                    if not count:break
                    self.wfile.write(buffer[:count]);remaining-=count
        except (ConnectionError,TimeoutError):self.close_connection=True;return
class Room(ThreadingHTTPServer):
    request_queue_size=40
    daemon_threads=True
    def get_request(self):
        sock,addr=super().get_request();sock.settimeout(20);return sock,addr
def same_film(port):
    """A second launch can reuse this release, never take over another listener."""
    import http.client
    conn=http.client.HTTPConnection('127.0.0.1',port,timeout=1.75)
    try:
        for name in ('index.html','player.js','current.js'):
            our=(ROOT/name).read_bytes()
            conn.request('GET','/'+name,headers={'Accept-Encoding':'identity'})
            result=conn.getresponse()
            if result.status!=200 or result.read(len(our)+1)!=our:return False
        return True
    except (OSError,http.client.HTTPException,ValueError):return False
    finally:conn.close()

def start(port=8775,reuse=False,show=False):
    def present(p):
        address=f'http://127.0.0.1:{p}/'
        print(address,flush=True)
        if show:
            import webbrowser
            webbrowser.open_new_tab(address)
    if reuse and port and same_film(port):
        present(port)
        return
    try:
        room=Room(('127.0.0.1',port),Handler)
    except OSError as e:
        if not reuse or e.errno not in {48,98,10048,10013}:raise
        room=Room(('127.0.0.1',0),Handler)
    with room:
        present(room.server_port)
        if show:print('Keep this window open while watching. Press Ctrl+C to stop.',flush=True)
        try:room.serve_forever()
        except KeyboardInterrupt:pass

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description='Tidal Loop local player')
    parser.add_argument('port',nargs='?',type=int,default=8775)
    parser.add_argument('--open',action='store_true',help='Open the default browser and reuse a matching local player')
    parser.add_argument('--reuse',action='store_true',help='Reuse a matching local player, or pick a free port if busy')
    args=parser.parse_args()
    start(args.port,reuse=args.reuse or args.open,show=args.open)
