from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import json
import base64
from datetime import datetime

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            # Parse query parameters
            query = urlparse(self.path).query
            params = parse_qs(query)
            token = params.get('token', [None])[0]

            if not token:
                return self.send_error(400, "Token parameter is required")

            parts = token.split('.')
            if len(parts) != 3:
                return self.send_error(400, "Invalid JWT format")

            def decode_base64(data):
                data += '=' * (4 - len(data) % 4)  # Add padding
                return json.loads(base64.urlsafe_b64decode(data).decode('utf-8'))

            payload = decode_base64(parts[1])

            # Convert Unix timestamp to readable date if needed
            if 'exp' in payload:
                payload['exp_date'] = datetime.utcfromtimestamp(payload['exp']).strftime('%Y-%m-%d %H:%M:%S')
            if 'lock_region_time' in payload:
                payload['lock_region_date'] = datetime.utcfromtimestamp(payload['lock_region_time']).strftime('%Y-%m-%d %H:%M:%S')

            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(payload, indent=2).encode())

        except Exception as e:
            self.send_error(400, str(e))