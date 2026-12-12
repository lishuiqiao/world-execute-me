"""Offline regression of the projection room. Start a temporary loopback fixture.
The sample ranges are read back from the real movie. No third-party requests."""
from http.client import HTTPConnection
from html.parser import HTMLParser
from pathlib import Path
import gzip,json,threading,base64,struct
from serve import Room,Handler,ROOT,PUBLIC,PROJECT
class App(HTMLParser):
    def __init__(self):
        super().__init__();self.refs=[];self.videos=[]
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='video':self.videos.append(attrs)
        if tag in ('script','link'):
            self.refs.append(attrs.get('src',attrs.get('href')))
def main():
    with Room(('127.0.0.1',0),Handler) as server:
        th=threading.Thread(target=server.serve_forever,daemon=True)
        th.start()
        conn=HTTPConnection('127.0.0.1',server.server_port,timeout=24)
        def request(path,verb='GET',expected=200,**kw):
            conn.request(verb,'/'+path,headers=kw)
            response=conn.getresponse()
            content=response.read()
            assert response.status==expected,(response.status,path)
            if verb=='GET' and expected in (200,206):
                assert len(content)==int(response.getheader('Content-Length'))
            if verb=='HEAD':assert not content
            return content,response
        try:
            page=App()
            page.feed((ROOT/'index.html').read_text('utf8'))
            assert len(page.videos)==2 and all(v['preload']=='none' and not v.get('src') for v in page.videos)
            cold={}
            for path in ['index.html',*page.refs]:
                name=path.split('?')[0]
                body,r=request(path,**{'Accept-Encoding':'gzip, br'})
                assert r.getheader('Content-Encoding')=='gzip'
                assert gzip.decompress(body)==(ROOT/name).read_bytes()
                cold[name]=len(body)
                request(path,expected=304,**{'If-None-Match':r.getheader('ETag'),'Accept-Encoding':'gzip'})
            b,r=request('tide.css',**{'Accept-Encoding':'br, gzip;q=0'})
            assert not r.getheader('Content-Encoding')
            assert b==(ROOT/'tide.css').read_bytes()
            for asset in PUBLIC:
                b,r=request(asset,'HEAD')
                assert int(r.getheader('Content-Length'))==(ROOT/asset).stat().st_size
            # The optional art plates are viewable on demand, never fetched by
            # the entry screen. An SVG still has to be a document, not a video.
            for name,mime in [('Whale-Rig.svg','image/svg+xml'),('Whale.svg','image/svg+xml'),
                              ('Character.png','image/png'),('Details.jpg','image/jpeg')]:
                if PROJECT and name=='Details.jpg':continue
                b,r=request(name)
                assert r.getheader('Content-Type')==mime and b==(ROOT/name).read_bytes()
                assert name not in cold
            # Geometry is linked by navigation only. Check the actual packed
            # data over HTTP without loading any part of it on the film cover.
            study=App()
            study.feed(request('keepsakes.html')[0].decode())
            assert not study.videos and 'keepsakes.html' not in cold
            for ref in study.refs:
                path=ref.split('?')[0]
                if path not in ('orbit.svg','current.js'):assert path not in cold
                b,r=request(ref,**{'Accept-Encoding':'gzip'})
                assert gzip.decompress(b)==(ROOT/path).read_bytes()
            rec=json.loads((ROOT/'optical.js').read_text('utf8').split('=',1)[1].strip()[:-1])
            pieces=[]
            for i,c in enumerate(rec['objects']):
                name=f'memory-{i}.js'
                assert name not in cold
                b,r=request(name)
                prefix=f'window.tidalCase.store({i},"'.encode()
                b=b.rstrip(b'\r\n')
                assert b.startswith(prefix) and b.endswith(b'");')
                payload=base64.b64decode(b[len(prefix):-3],validate=True)
                assert len(payload)==c['gzip_bytes']
                data=gzip.decompress(payload)
                nv,ni=struct.unpack_from('<II',data)
                assert nv==c['vertices'] and ni==c['triangles']*3
                assert len(data)==8+20*nv+4*ni
                pieces.append(ni//3)
                poster,r=request(f'memory-{i}.webp')
                assert r.getheader('Content-Type')=='image/webp' and poster[8:12]==b'WEBP'
            for name in ('score.py','portrait.py','art_check.py','NoReply.blend','keepsakes.py','specimen.vert'):
                request(name,expected=404)
            if PROJECT:
                assert not any(n.endswith('.mp4') for n in PUBLIC)
                request('DeepSeek-ASCII.mp4',expected=404)
            for key in ([] if PROJECT else ['a','b']):
                for i in [0,45,115,212,500,526]:request(f'strips/{key}{i:03d}.webp','HEAD')
            for i in range(12):request(f'still{i}.webp','HEAD')
            count=0
            for name in sorted(n for n in PUBLIC if n.endswith('.mp4')):
                source=ROOT/name;n=source.stat().st_size
                _,r=request(name,'HEAD');etag=r.getheader('ETag')
                assert r.getheader('Accept-Ranges')=='bytes'
                for lo,hi,rg in [(0,1023,'0-1023'),(n-391,n-1,'-391'),(n-37,n-1,f'{n-37}-'),(n//3,n//3+201,f'{n//3}-{n//3+201}')]:
                    body,r=request(name,expected=206,**{'Range':'bytes='+rg,'If-Range':etag})
                    assert r.getheader('Content-Range')==f'bytes {lo}-{hi}/{n}'
                    with source.open('rb') as f:
                        f.seek(lo);assert body==f.read(hi-lo+1)
                    count+=1
                _,r=request(name,expected=416,Range=f'bytes={n}-')
                assert r.getheader('Content-Range')==f'bytes */{n}'
            results=dict(entry_gzip_bytes=sum(cold.values()),entry_files=cold,
                         media_src_on_cover=0,public_assets=len(PUBLIC),verified_ranges=count,mesh_triangles=pieces,
                         thumbnail_and_atlas_heads=12 if PROJECT else 24)
            print(results)
            (ROOT/'web-check.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
        finally:
            conn.close();server.shutdown();th.join()
if __name__=='__main__':main()
