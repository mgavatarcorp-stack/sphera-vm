#!/usr/bin/env python3
"""
Goose of the Day 3D Print Server - Sphera Integration
Procedurally generates unique 3D printable geese with UUIDs
Integrated with Sphera ledger and ritual tracking system
"""

import uuid
import math
import json
import hashlib
from datetime import datetime
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse

class GooseGenerator:
    """Procedural goose geometry generator"""
    
    def __init__(self, seed=None):
        self.uuid = str(uuid.uuid4()) if seed is None else seed
        self.seed_value = int(self.uuid.replace('-', '')[:16], 16)
        
    def _pseudo_random(self, index, min_val=0.0, max_val=1.0):
        """Deterministic pseudo-random based on UUID seed"""
        x = (self.seed_value + index) * 2654435761
        x = ((x ^ (x >> 16)) * 0x45d9f3b) & 0xFFFFFFFF
        normalized = x / 0xFFFFFFFF
        return min_val + (max_val - min_val) * normalized
    
    def generate_goose_params(self):
        """Generate goose morphological parameters"""
        return {
            'uuid': self.uuid,
            'body_length': self._pseudo_random(1, 80, 120),
            'body_width': self._pseudo_random(2, 60, 90),
            'body_height': self._pseudo_random(3, 70, 100),
            'neck_length': self._pseudo_random(4, 60, 100),
            'neck_thickness': self._pseudo_random(5, 15, 25),
            'head_size': self._pseudo_random(6, 25, 35),
            'beak_length': self._pseudo_random(7, 20, 35),
            'wing_span': self._pseudo_random(8, 40, 70),
            'leg_height': self._pseudo_random(9, 30, 50),
            'tail_length': self._pseudo_random(10, 20, 40),
            'generated_at': datetime.utcnow().isoformat(),
            'sqd_hash': self._generate_sqd_hash()
        }
    
    def _generate_sqd_hash(self):
        """Generate SQD (Squid Drop) hash for Sphera integration"""
        timestamp = datetime.utcnow().timestamp()
        nonce = self.seed_value % 1000000
        sqd_string = f"SQD-{self.uuid}-{timestamp}-{nonce}"
        return hashlib.sha256(sqd_string.encode()).hexdigest()[:16]
    
    def generate_stl(self, params):
        """Generate STL file content for the goose"""
        vertices = []
        faces = []
        
        # Body (ellipsoid approximation with triangulated mesh)
        body_segments = 16
        body_rings = 8
        
        for ring in range(body_rings + 1):
            v = ring / body_rings
            theta = v * math.pi
            
            for seg in range(body_segments):
                u = seg / body_segments
                phi = u * 2 * math.pi
                
                x = params['body_length'] / 2 * math.sin(theta) * math.cos(phi)
                y = params['body_width'] / 2 * math.sin(theta) * math.sin(phi)
                z = params['body_height'] / 2 * math.cos(theta)
                
                vertices.append((x, y, z))
        
        # Generate faces for body
        for ring in range(body_rings):
            for seg in range(body_segments):
                current = ring * body_segments + seg
                next_seg = ring * body_segments + (seg + 1) % body_segments
                next_ring = (ring + 1) * body_segments + seg
                next_both = (ring + 1) * body_segments + (seg + 1) % body_segments
                
                faces.append((current, next_ring, next_seg))
                faces.append((next_seg, next_ring, next_both))
        
        # Neck (cylinder)
        neck_segments = 12
        neck_base_x = params['body_length'] / 2
        
        for i in range(neck_segments):
            angle = (i / neck_segments) * 2 * math.pi
            x = params['neck_thickness'] / 2 * math.cos(angle)
            y = params['neck_thickness'] / 2 * math.sin(angle)
            
            vertices.append((neck_base_x + x, y, params['body_height'] / 4))
            vertices.append((neck_base_x + x + params['neck_length'], y, 
                           params['body_height'] / 4 + params['neck_length'] / 2))
        
        # Head (sphere)
        head_pos = (neck_base_x + params['neck_length'], 0, 
                   params['body_height'] / 4 + params['neck_length'] / 2)
        head_segments = 10
        
        for lat in range(head_segments):
            theta = (lat / head_segments) * math.pi
            for lon in range(head_segments):
                phi = (lon / head_segments) * 2 * math.pi
                
                x = head_pos[0] + params['head_size'] / 2 * math.sin(theta) * math.cos(phi)
                y = head_pos[1] + params['head_size'] / 2 * math.sin(theta) * math.sin(phi)
                z = head_pos[2] + params['head_size'] / 2 * math.cos(theta)
                
                vertices.append((x, y, z))
        
        # Generate STL content
        stl_content = "solid goose\n"
        
        for face in faces:
            if all(idx < len(vertices) for idx in face):
                v1, v2, v3 = [vertices[i] for i in face]
                
                # Calculate normal
                edge1 = (v2[0] - v1[0], v2[1] - v1[1], v2[2] - v1[2])
                edge2 = (v3[0] - v1[0], v3[1] - v1[1], v3[2] - v1[2])
                
                normal = (
                    edge1[1] * edge2[2] - edge1[2] * edge2[1],
                    edge1[2] * edge2[0] - edge1[0] * edge2[2],
                    edge1[0] * edge2[1] - edge1[1] * edge2[0]
                )
                
                length = math.sqrt(sum(n * n for n in normal))
                if length > 0:
                    normal = tuple(n / length for n in normal)
                
                stl_content += f"  facet normal {normal[0]:.6f} {normal[1]:.6f} {normal[2]:.6f}\n"
                stl_content += "    outer loop\n"
                stl_content += f"      vertex {v1[0]:.6f} {v1[1]:.6f} {v1[2]:.6f}\n"
                stl_content += f"      vertex {v2[0]:.6f} {v2[1]:.6f} {v2[2]:.6f}\n"
                stl_content += f"      vertex {v3[0]:.6f} {v3[1]:.6f} {v3[2]:.6f}\n"
                stl_content += "    endloop\n"
                stl_content += "  endfacet\n"
        
        stl_content += "endsolid goose\n"
        
        return stl_content


class SpheraLedger:
    """Interface to Sphera ledger system"""
    
    def __init__(self, ledger_path=None):
        if ledger_path is None:
            # Try to find Sphera ledger
            possible_paths = [
                Path.home() / 'sphera_project' / 'Vaults' / 'Apocrypha' / 'seeds' / 'ledger.jsonl',
                Path('../../sphera_project/Vaults/Apocrypha/seeds/ledger.jsonl'),
                Path('../Apocrypha/seeds/ledger.jsonl')
            ]
            for p in possible_paths:
                if p.exists():
                    ledger_path = p
                    break
        
        self.ledger_path = Path(ledger_path) if ledger_path else None
        self.ritual_log_path = None
        if self.ledger_path:
            self.ritual_log_path = self.ledger_path.parent / 'goose_ritual.log'
    
    def log_goose_generation(self, params):
        """Log goose generation to Sphera ledger"""
        if not self.ledger_path:
            return False
        
        try:
            # Add to ledger.jsonl
            entry = {
                'timestamp': datetime.utcnow().isoformat(),
                'event': 'goose_generated',
                'uuid': params['uuid'],
                'sqd_hash': params['sqd_hash'],
                'parameters': {k: v for k, v in params.items() if k not in ['uuid', 'sqd_hash', 'generated_at']}
            }
            
            with open(self.ledger_path, 'a') as f:
                f.write(json.dumps(entry) + '\n')
            
            # Add to ritual log
            if self.ritual_log_path:
                ritual_entry = f"[{entry['timestamp']}] GOOSE_DROP: UUID={params['uuid']}, SQD={params['sqd_hash']}\n"
                with open(self.ritual_log_path, 'a') as f:
                    f.write(ritual_entry)
            
            return True
        except Exception as e:
            print(f"Ledger logging failed: {e}")
            return False


class GooseRequestHandler(BaseHTTPRequestHandler):
    """HTTP request handler for goose server with Sphera integration"""
    
    ledger = SpheraLedger()
    
    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        
        if parsed_path.path == '/':
            self.serve_index()
        elif parsed_path.path == '/generate':
            self.generate_goose()
        elif parsed_path.path == '/stats':
            self.serve_stats()
        elif parsed_path.path.startswith('/goose/'):
            self.serve_goose(parsed_path.path)
        else:
            self.send_error(404)
    
    def serve_index(self):
        """Serve main page"""
        sphera_status = "🟢 Connected" if self.ledger.ledger_path else "🔴 Disconnected"
        
        html = f"""<!DOCTYPE html>
<html>
<head>
    <title>Goose of the Day - 3D Print Server (Sphera Edition)</title>
    <style>
        body {{ 
            font-family: monospace; 
            background: #0d0d0d; 
            color: #00ff99;
            padding: 2em;
            max-width: 900px;
            margin: 0 auto;
        }}
        h1 {{ color: #00ffff; }}
        .goose-card {{ 
            border: 2px solid #00ff99; 
            padding: 1em; 
            margin: 1em 0;
            background: #0d0d0d;
        }}
        button {{
            background: #00ff99;
            color: #000;
            border: none;
            padding: 0.5em 1em;
            font-family: monospace;
            cursor: pointer;
            font-size: 1em;
            margin: 0.5em 0;
        }}
        button:hover {{ background: #00ffff; }}
        code {{ 
            background: #2a2a2a; 
            padding: 0.2em 0.5em;
            color: #ff9900;
        }}
        .status {{
            padding: 0.5em;
            margin: 1em 0;
            border-left: 4px solid #00ff99;
            background: #1a1a1a;
        }}
        .footer {{
            margin-top: 2em;
            font-style: italic;
            color: #666;
        }}
    </style>
</head>
<body>
    <h1>🪿 Goose of the Day - Sphera Edition</h1>
    <p>Procedurally generated 3D printable geese integrated with Sphera ritual tracking</p>
    
    <div class="status">
        <strong>Sphera Ledger Status:</strong> {sphera_status}
    </div>
    
    <div class="goose-card">
        <h2>Generate New Goose</h2>
        <p>Each goose is unique, tracked in the Sphera ledger with SQD hash</p>
        <button onclick="location.href='/generate'">Generate Goose 🦆</button>
        <button onclick="location.href='/stats'">View Stats 📊</button>
    </div>
    
    <div class="goose-card">
        <h2>API Endpoints</h2>
        <ul>
            <li><code>GET /generate</code> - Generate new goose (returns JSON with UUID and download links)</li>
            <li><code>GET /goose/{{uuid}}.stl</code> - Download STL file</li>
            <li><code>GET /goose/{{uuid}}.json</code> - Download parameters JSON</li>
            <li><code>GET /stats</code> - View generation statistics</li>
        </ul>
    </div>
    
    <div class="goose-card">
        <h2>Sphera Integration</h2>
        <p>Each goose generation is logged to the Sphera ledger with:</p>
        <ul>
            <li><strong>UUID</strong> - Unique identifier for deterministic generation</li>
            <li><strong>SQD Hash</strong> - Squid Drop hash for ritual tracking</li>
            <li><strong>Timestamp</strong> - ISO format timestamp</li>
            <li><strong>Parameters</strong> - All morphological parameters</li>
        </ul>
        <p>Ritual logs are written to <code>goose_ritual.log</code></p>
    </div>
    
    <div class="footer">
        Open source • Procedural • Reproducible • Event-sourced<br>
        Each goose generated from UUID seed for deterministic recreation<br>
        Integrated with Sphera ledger and ritual tracking system
    </div>
</body>
</html>"""
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(html.encode())
    
    def generate_goose(self):
        """Generate a new goose and return JSON with links"""
        generator = GooseGenerator()
        params = generator.generate_goose_params()
        
        # Save files
        output_dir = Path('generated_geese')
        output_dir.mkdir(exist_ok=True)
        
        # Save parameters
        json_path = output_dir / f"{params['uuid']}.json"
        with open(json_path, 'w') as f:
            json.dump(params, f, indent=2)
        
        # Generate and save STL
        stl_content = generator.generate_stl(params)
        stl_path = output_dir / f"{params['uuid']}.stl"
        with open(stl_path, 'w') as f:
            f.write(stl_content)
        
        # Log to Sphera ledger
        ledger_logged = self.ledger.log_goose_generation(params)
        
        response = {
            'success': True,
            'uuid': params['uuid'],
            'sqd_hash': params['sqd_hash'],
            'parameters': params,
            'sphera_logged': ledger_logged,
            'downloads': {
                'stl': f"/goose/{params['uuid']}.stl",
                'json': f"/goose/{params['uuid']}.json"
            }
        }
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(response, indent=2).encode())
    
    def serve_stats(self):
        """Serve generation statistics"""
        output_dir = Path('generated_geese')
        
        total_geese = len(list(output_dir.glob('*.json'))) if output_dir.exists() else 0
        
        # Try to read ledger stats
        ledger_entries = 0
        if self.ledger.ledger_path and self.ledger.ledger_path.exists():
            with open(self.ledger.ledger_path, 'r') as f:
                ledger_entries = sum(1 for line in f if 'goose_generated' in line)
        
        html = f"""<!DOCTYPE html>
<html>
<head>
    <title>Goose Stats - Sphera Edition</title>
    <style>
        body {{ 
            font-family: monospace; 
            background: #0d0d0d; 
            color: #00ff99;
            padding: 2em;
            max-width: 900px;
            margin: 0 auto;
        }}
        h1 {{ color: #00ffff; }}
        .stat {{ 
            border: 2px solid #00ff99; 
            padding: 1em; 
            margin: 1em 0;
            background: #1a1a1a;
        }}
        .big-number {{
            font-size: 3em;
            color: #00ffff;
        }}
        button {{
            background: #00ff99;
            color: #000;
            border: none;
            padding: 0.5em 1em;
            font-family: monospace;
            cursor: pointer;
        }}
    </style>
</head>
<body>
    <h1>📊 Goose Generation Statistics</h1>
    
    <div class="stat">
        <h2>Total Geese Generated</h2>
        <div class="big-number">{total_geese}</div>
    </div>
    
    <div class="stat">
        <h2>Ledger Entries</h2>
        <div class="big-number">{ledger_entries}</div>
    </div>
    
    <button onclick="location.href='/'">Back to Home</button>
</body>
</html>"""
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(html.encode())
    
    def serve_goose(self, path):
        """Serve generated goose files"""
        filename = path.split('/')[-1]
        file_path = Path('generated_geese') / filename
        
        if not file_path.exists():
            self.send_error(404)
            return
        
        content_type = 'application/json' if filename.endswith('.json') else 'application/sla'
        
        self.send_response(200)
        self.send_header('Content-type', content_type)
        self.send_header('Content-Disposition', f'attachment; filename="{filename}"')
        self.end_headers()
        
        with open(file_path, 'rb') as f:
            self.wfile.write(f.read())
    
    def log_message(self, format, *args):
        """Custom logging"""
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {format % args}")


def main():
    """Start the goose server"""
    port = 8080
    server_address = ('', port)
    httpd = HTTPServer(server_address, GooseRequestHandler)
    
    print(f"""
╔═══════════════════════════════════════════════╗
║  Goose of the Day 3D Print Server - Sphera  ║
╚═══════════════════════════════════════════════╝

Server running on port {port}
Access at: http://localhost:{port}

Sphera Integration:
  • Event-sourced ledger logging
  • SQD (Squid Drop) hash generation
  • Ritual log tracking
  • Deterministically reproducible geese

Each goose is:
  • Procedurally generated from UUID seed
  • Logged to Sphera ledger (JSONL)
  • Tracked in ritual logs
  • Ready for 3D printing (STL format)
  • Following LENR open methodologies

Press Ctrl+C to stop the server
""")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n\n🦆 Shutting down goose server...")
        httpd.shutdown()


if __name__ == '__main__':
    main()
