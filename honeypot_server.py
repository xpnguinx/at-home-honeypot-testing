#!/usr/bin/env python3
"""
WiFi Honeypot Server - Educational Security Project
Logs connection attempts and user interactions to SQLite database
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import sqlite3
import json
from datetime import datetime
from urllib.parse import parse_qs, urlparse
import os

DB_PATH = '/home/raspbrain/Desktop/home-testing/honeypot.db'

def init_database():
    """Initialize SQLite database with tables for logging"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Table for connection attempts
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS connections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            ip_address TEXT,
            user_agent TEXT,
            request_path TEXT
        )
    ''')

    # Table for form submissions (credentials, inputs, etc)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            ip_address TEXT,
            form_data TEXT,
            submission_type TEXT
        )
    ''')

    # Table for DNS queries (if we add DNS logging later)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS dns_queries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            ip_address TEXT,
            domain TEXT
        )
    ''')

    conn.commit()
    conn.close()
    print(f"Database initialized at {DB_PATH}")

class HoneypotHandler(BaseHTTPRequestHandler):
    """HTTP request handler that logs all interactions"""

    def log_connection(self):
        """Log connection attempt to database"""
        timestamp = datetime.now().isoformat()
        ip_address = self.client_address[0]
        user_agent = self.headers.get('User-Agent', 'Unknown')
        request_path = self.path

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO connections (timestamp, ip_address, user_agent, request_path)
            VALUES (?, ?, ?, ?)
        ''', (timestamp, ip_address, user_agent, request_path))
        conn.commit()
        conn.close()

        print(f"[{timestamp}] Connection from {ip_address} - {request_path}")

    def log_submission(self, form_data, submission_type):
        """Log form submission to database"""
        timestamp = datetime.now().isoformat()
        ip_address = self.client_address[0]

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO submissions (timestamp, ip_address, form_data, submission_type)
            VALUES (?, ?, ?, ?)
        ''', (timestamp, ip_address, json.dumps(form_data), submission_type))
        conn.commit()
        conn.close()

        print(f"[{timestamp}] Submission from {ip_address} - Type: {submission_type}")

    def do_GET(self):
        """Handle GET requests"""
        self.log_connection()

        # Parse query parameters
        parsed = urlparse(self.path)
        if parsed.query:
            params = parse_qs(parsed.query)
            self.log_submission(params, 'GET_params')

        # Send captive portal page
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()

        html = '''
<!DOCTYPE html>
<html>
<head>
    <title>WiFi Login - l_testing</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background-color: #000000;
            color: #ffffff;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            margin: 0;
            padding: 20px;
        }

        .container {
            background-color: #0a0a0a;
            padding: 2.5rem;
            border-radius: 16px;
            border: 2px solid #333;
            width: 100%;
            max-width: 450px;
            box-shadow: 0 0 0 2px rgba(255, 255, 255, 0.1);
        }

        h1 {
            color: #ffffff;
            margin-bottom: 0.5rem;
            font-size: 1.875rem;
            font-weight: 600;
            letter-spacing: -0.025em;
        }

        .subtitle {
            color: #666;
            margin-bottom: 2rem;
            font-size: 0.875rem;
        }

        .field-group {
            margin-bottom: 1.5rem;
        }

        label {
            display: block;
            color: #ffffff;
            margin-bottom: 0.5rem;
            font-size: 0.875rem;
            font-weight: 500;
        }

        input, select {
            width: 100%;
            padding: 0.75rem;
            background-color: #000000;
            border: 2px solid #333;
            border-radius: 8px;
            color: #ffffff;
            font-size: 1rem;
            transition: all 0.2s;
            outline: none;
        }

        input:focus, select:focus {
            border-color: #666;
            box-shadow: 0 0 0 2px rgba(255, 255, 255, 0.1);
        }

        select {
            appearance: none;
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='24' height='24' viewBox='0 0 24 24' fill='none' stroke='white' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpolyline points='6 9 12 15 18 9'%3E%3C/polyline%3E%3C/svg%3E");
            background-repeat: no-repeat;
            background-position: right 0.75rem center;
            background-size: 1em;
            padding-right: 2.5rem;
        }

        button {
            width: 100%;
            padding: 0.875rem;
            background-color: #ffffff;
            color: #000000;
            border: none;
            border-radius: 8px;
            font-size: 1rem;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s;
            margin-top: 1.5rem;
            text-transform: uppercase;
            letter-spacing: 0.025em;
        }

        button:hover {
            background-color: #e5e5e5;
        }

        .disclaimer {
            margin-top: 1.5rem;
            padding-top: 1.5rem;
            border-top: 2px solid #333;
            text-align: center;
        }

        .disclaimer p {
            font-size: 0.75rem;
            color: #666;
        }

        @media (max-width: 480px) {
            .container {
                padding: 1.5rem;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Secure Access</h1>
        <p class="subtitle">Connect to l_testing network</p>

        <form method="POST" action="/login">
            <div class="field-group">
                <label>Email or Username</label>
                <input type="text" name="username" placeholder="Enter your email" required>
            </div>

            <div class="field-group">
                <label>Password</label>
                <input type="password" name="password" placeholder="Enter password" required>
            </div>

            <div class="field-group">
                <label>Device Type</label>
                <select name="device_type">
                    <option value="phone">Mobile Phone</option>
                    <option value="laptop">Laptop</option>
                    <option value="tablet">Tablet</option>
                    <option value="other">Other</option>
                </select>
            </div>

            <button type="submit">Connect to Network</button>
        </form>

        <div class="disclaimer">
            <p>Educational honeypot - All interactions are logged</p>
        </div>
    </div>
</body>
</html>
        '''
        self.wfile.write(html.encode())

    def do_POST(self):
        """Handle POST requests (form submissions)"""
        self.log_connection()

        # Read and parse form data
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length).decode('utf-8')
        form_data = parse_qs(post_data)

        self.log_submission(form_data, 'login_attempt')

        # Send success page
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()

        html = '''
<!DOCTYPE html>
<html>
<head>
    <title>Connected</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background-color: #000000;
            color: #ffffff;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            margin: 0;
            padding: 20px;
        }

        .container {
            background-color: #0a0a0a;
            padding: 2.5rem;
            border-radius: 16px;
            border: 2px solid #333;
            width: 100%;
            max-width: 450px;
            text-align: center;
            box-shadow: 0 0 0 2px rgba(255, 255, 255, 0.1);
        }

        .success-icon {
            font-size: 4rem;
            margin-bottom: 1.5rem;
            color: #ffffff;
            background: #000;
            width: 100px;
            height: 100px;
            line-height: 100px;
            border-radius: 50%;
            margin: 0 auto 1.5rem;
            border: 2px solid #333;
        }

        h1 {
            color: #ffffff;
            margin-bottom: 1rem;
            font-size: 1.875rem;
            font-weight: 600;
            letter-spacing: -0.025em;
        }

        p {
            color: #666;
            margin-bottom: 1rem;
            font-size: 1rem;
        }

        .disclaimer {
            margin-top: 2rem;
            padding-top: 1.5rem;
            border-top: 2px solid #333;
            font-size: 0.75rem;
            color: #666;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="success-icon">✓</div>
        <h1>Connected Successfully</h1>
        <p>Your device is now connected to l_testing network</p>
        <div class="disclaimer">
            This is an educational honeypot. Your interaction has been logged for security research purposes.
        </div>
    </div>
</body>
</html>
        '''
        self.wfile.write(html.encode())

    def log_message(self, format, *args):
        """Override to reduce console spam"""
        pass

def run_server(port=8081):
    """Start the honeypot server"""
    init_database()
    server_address = ('', port)
    httpd = HTTPServer(server_address, HoneypotHandler)
    print(f"Honeypot server running on port {port}")
    print(f"Logging to database: {DB_PATH}")
    httpd.serve_forever()

if __name__ == '__main__':
    run_server()
