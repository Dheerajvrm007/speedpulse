#!/usr/bin/env python3
"""SpeedPulse test server. Run: python server.py --host 0.0.0.0 --port 8080"""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs
import os

HTML = Path(__file__).with_name('index.html').read_bytes()
CHUNK = os.urandom(65536)
CHEETAH = Path(__file__).with_name('cheetah.png').read_bytes()
class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def send_response_headers(self, code, size, content_type):
        self.send_response(code)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(size))
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
    def do_GET(self):
        path=urlparse(self.path).path
        if path=='/':
            self.send_response_headers(200,len(HTML),'text/html; charset=utf-8');self.wfile.write(HTML)
        elif path=='/cheetah.png':
            self.send_response_headers(200,len(CHEETAH),'image/png');self.wfile.write(CHEETAH)
        elif path=='/ping':
            self.send_response_headers(200,2,'text/plain');self.wfile.write(b'OK')
        elif path=='/download':
            try: size=int(parse_qs(urlparse(self.path).query).get('size',['2000000'])[0])
            except ValueError: size=2000000
            size=max(1,min(size,10000000))
            self.send_response_headers(200,size,'application/octet-stream')
            try:
                while size:
                    n=min(size,len(CHUNK));self.wfile.write(CHUNK[:n]);size-=n
            except (BrokenPipeError,ConnectionResetError): pass
        else: self.send_response_headers(404,0,'text/plain')
    def do_POST(self):
        if urlparse(self.path).path!='/upload': self.send_response_headers(404,0,'text/plain');return
        try: length=int(self.headers.get('Content-Length','0'))
        except ValueError: length=0
        if length<0 or length>10000000: self.send_response_headers(413,0,'text/plain');return
        remaining=length
        while remaining:
            data=self.rfile.read(min(65536,remaining))
            if not data: break
            remaining-=len(data)
        self.send_response_headers(200,2,'text/plain');self.wfile.write(b'OK')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--host',default='127.0.0.1');p.add_argument('--port',type=int,default=int(os.environ.get('PORT', '8080')));a=p.parse_args()
    print(f'SpeedPulse running at http://{a.host}:{a.port} (Ctrl+C to stop)')
    ThreadingHTTPServer((a.host,a.port),Handler).serve_forever()
