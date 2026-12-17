"""Loopback demonstration server. Never expose it to a network."""
import json
import secrets
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from ledger import connect, inventory, post, seed


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def authorized(self):
        auth = self.headers.get('Authorization', '').encode()
        if secrets.compare_digest(auth, ('Bearer ' + self.server.token).encode()):
            return True
        self.reply(401, {'error': 'Bearer token required'})
        return False

    def do_GET(self):
        if self.authorized():
            if self.path == '/inventory':
                self.reply(200, inventory(self.server.db))
            else:
                self.reply(404, {'error': 'Unknown endpoint'})

    def do_POST(self):
        if not self.authorized():
            return
        if self.path != '/movements':
            return self.reply(404, {'error': 'Unknown endpoint'})
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 < size <= 4096:
                raise ValueError()
            data = json.loads(self.rfile.read(size))
            post(self.server.db, data['sku'], data['delta'], data['reference'])
        except (KeyError, ValueError, TypeError, RecursionError):
            return self.reply(400, {'error': 'Invalid movement'})
        except sqlite3.IntegrityError as err:
            return self.reply(409, {'error': str(err)})
        self.reply(201, {'saved': True})


if __name__ == '__main__':
    with HTTPServer(('127.0.0.1', 8765), Handler) as server:
        server.db = connect()
        seed(server.db)
        server.token = secrets.token_urlsafe(24)
        print('Local API on port 8765. Session token:', server.token)
        server.serve_forever()
