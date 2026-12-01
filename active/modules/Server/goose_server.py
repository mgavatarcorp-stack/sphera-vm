#!/usr/bin/env python3
"""
Goose of the Day 3D Print Server
Procedurally generates unique 3D printable geese with UUIDs
Follows LENR open source methodologies
"""

import uuid
import math
import json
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
            'generated_at': datetime.utcnow().isoformat()
        }
    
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


class GooseRequestHandler(BaseHTTPRequestHandler):
    """HTTP request handler for goose server"""
    
    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        
        if parsed_path.path == '/':
            self.serve_index()
        elif parsed_path.path == '/generate':
            self.generate_goose()
        elif parsed_path.path.startswith('/goose/'):
            self.serve_goose(parsed_path.path)
        else:
            self.send_error(404)
    
    def serve_index(self):
        """Serve main page"""
        html = """<!DOCTYPE html>
<html>
<head>
    <title>Goose of the Day - 3D Print Server</title>
    <style>
        body { 
            font-family: monospace; 
            background: #1a1a1a; 
            color: #00ff99;
            padding: 2em;
            max-width: 900px;
            margin: 0 auto;
        }
        h1 { color: #00ffff; }
        .goose-card { 
            border: 2px solid #00ff99; 
            padding: 1em; 
            margin: 1em 0;
            background: #0d0d0d;
        }
        button {
            background: #00ff99;
            color: #000;
            border: none;
            padding: 0.5em 1em;
            font-family: monospace;
            cursor: pointer;
            font-size: 1em;
        }
        button:hover { background: #00ffff; }
        code { 
            background: #2a2a2a; 
            padding: 0.2em 0.5em;
            color: #ff9900;
        }
        .footer {
            margin-top: 2em;
            font-style: italic;
            color: #666;
        }
    </style>
</head>
<body>
    <h1>🪿 Goose of the Day</h1>
    <p>Procedurally generated 3D printable geese following LENR open source methodologies</p>
    
    <div class="goose-card">
        <h2>Generate New Goose</h2>
        <p>Each goose is unique, identified by UUID, and ready for 3D printing</p>
        <button onclick="location.href='/generate'">Generate Goose</button>
    </div>
    
    <div class="goose-card">
        <h2>API Endpoints</h2>
        <ul>
            <li><code>GET /generate</code> - Generate new goose (returns JSON with UUID and download links)</li>
            <li><code>GET /goose/{uuid}.stl</code> - Download STL file</li>
            <li><code>GET /goose/{uuid}.json</code> - Download parameters JSON</li>
        </ul>
    </div>
    
    <div class="footer">
        Open source • Procedural • Reproducible<br>
        Each goose generated from UUID seed for deterministic recreation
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
        
        response = {
            'success': True,
            'uuid': params['uuid'],
            'parameters': params,
            'downloads': {
                'stl': f"/goose/{params['uuid']}.stl",
                'json': f"/goose/{params['uuid']}.json"
            }
        }
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(response, indent=2).encode())
    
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
╔═══════════════════════════════════════╗
║   Goose of the Day 3D Print Server   ║
╚═══════════════════════════════════════╝

Server running on port {port}
Access at: http://localhost:{port}

Each goose is:
  • Procedurally generated from UUID seed
  • Deterministically reproducible
  • Ready for 3D printing (STL format)
  • Following LENR open methodologies

Press Ctrl+C to stop the server
""")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n\nShutting down server...")
        httpd.shutdown()


if __name__ == '__main__':
    main()
