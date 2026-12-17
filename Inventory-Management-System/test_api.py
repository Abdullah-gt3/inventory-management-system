import json
import threading
import unittest
from http.client import HTTPConnection
from api import HTTPServer, Handler
from ledger import connect, seed


class ApiTests(unittest.TestCase):
    def test_api(self):
        with HTTPServer(('127.0.0.1', 0), Handler) as server:
            server.token = 'test-only'
            import sqlite3
            from ledger import ROOT
            server.db = sqlite3.connect(':memory:', check_same_thread=False)
            server.db.row_factory = sqlite3.Row
            server.db.executescript((ROOT / 'schema.sql').read_text(encoding='utf8'))
            seed(server.db)

            def request(method, path, body=None, token='test-only'):
                worker = threading.Thread(target=server.handle_request)
                worker.start()
                client = HTTPConnection(*server.server_address, timeout=4)
                client.request(method, path, json.dumps(body), {'Authorization': 'Bearer ' + token})
                response = client.getresponse()
                data = json.loads(response.read())
                client.close()
                worker.join()
                return response.status, data

            self.assertEqual(request('GET', '/inventory', token='bad')[0], 401)
            self.assertEqual(request('GET', '/inventory')[0], 200)
            self.assertEqual(request('POST', '/movements', {})[0], 400)
            entry = dict(sku='MS-02', delta=1, reference='delivery')
            self.assertEqual(request('POST', '/movements', entry)[0], 201)
            self.assertEqual(request('POST', '/movements', entry)[0], 409)
            server.db.close()
