#!/usr/bin/env python3
"""
Flask Web Application - Main Entry Point
Production-Ready Security Scanner with Real Network Scanning
Real Nmap scanning on actual 192.168.9.0/24 network
"""

from flask import Flask, jsonify, send_from_directory, request
from flask_cors import CORS
import threading
import json
import sys
from datetime import datetime

try:
    from scanner_engine import RealScanner
    from ai_analyzer import RealAIAnalyzer
    from report_generator import RealReportGenerator
    IMPORTS_OK = True
except ImportError as e:
    IMPORTS_OK = False
    IMPORT_ERROR = str(e)

app = Flask(__name__, static_folder='static', static_url_path='')
CORS(app)

# Global state
current_scan = None
scan_in_progress = False
scan_progress = {'status': 'idle', 'message': '', 'progress': 0}

@app.route('/')
def index():
    """Serve main page"""
    try:
        return send_from_directory('static', 'index.html')
    except Exception as e:
        return f"""
        <html>
        <head><title>Security Scanner</title></head>
        <body style="font-family:Arial; padding:20px;">
        <h1>🛡️ Professional Security Scanner</h1>
        <p>Please extract security-scanner-pro.zip in the static folder</p>
        <p>Error: {str(e)}</p>
        </body>
        </html>
        """

@app.route('/api/start-scan', methods=['POST'])
def start_scan():
    """Start REAL network scan on 192.168.9.0/24"""
    global scan_in_progress, current_scan, scan_progress
    
    if not IMPORTS_OK:
        return jsonify({'error': f'Import error: {IMPORT_ERROR}'}), 500
    
    if scan_in_progress:
        return jsonify({'error': 'Scan already in progress'}), 400
    
    scan_in_progress = True
    scan_progress = {'status': 'starting', 'message': 'Initializing scanner...', 'progress': 0}
    
    def run_real_scan():
        global current_scan, scan_in_progress, scan_progress
        
        try:
            print("\n" + "="*70)
            print("🚀 STARTING REAL NETWORK SCAN")
            print("="*70)
            
            # Initialize scanner
            scanner = RealScanner('config.json')
            
            # Run REAL scan
            scan_progress = {'status': 'discovering', 'message': 'Discovering hosts on 192.168.9.0/24...', 'progress': 15}
            print(f"Progress: {scan_progress['message']}")
            
            results = scanner.full_scan()
            
            # Check for errors
            if 'error' in results:
                current_scan = results
                scan_in_progress = False
                scan_progress = {'status': 'error', 'message': results.get('error', 'Unknown error'), 'progress': 0}
                return
            
            scan_progress = {'status': 'analyzing', 'message': 'Analyzing with AI...', 'progress': 60}
            
            # Run AI analysis on REAL results
            ai_analyzer = RealAIAnalyzer('config.json')
            ai_results = ai_analyzer.analyze_real_results(results)
            
            scan_progress = {'status': 'reporting', 'message': 'Generating report...', 'progress': 85}
            
            # Generate report from REAL data
            report_gen = RealReportGenerator()
            report_path = report_gen.generate_html_report(results, ai_results)
            
            # Combine everything
            results['ai_analysis'] = ai_results
            results['report_path'] = report_path
            
            current_scan = results
            scan_in_progress = False
            scan_progress = {'status': 'complete', 'message': 'Scan complete!', 'progress': 100}
            
            print("\n✅ REAL SCAN COMPLETE")
            print("="*70 + "\n")
        
        except Exception as e:
            print(f"\n❌ SCAN ERROR: {str(e)}")
            import traceback
            traceback.print_exc()
            current_scan = {
                'error': str(e),
                'error_type': type(e).__name__
            }
            scan_in_progress = False
            scan_progress = {'status': 'error', 'message': str(e), 'progress': 0}
    
    # Run in background thread
    thread = threading.Thread(target=run_real_scan)
    thread.daemon = True
    thread.start()
    
    return jsonify({'status': 'started', 'message': 'Real network scan started on 192.168.9.0/24'})

@app.route('/api/scan-status')
def scan_status():
    """Get scan status"""
    return jsonify({
        'in_progress': scan_in_progress,
        'has_results': current_scan is not None,
        'progress': scan_progress
    })

@app.route('/api/scan-results')
def scan_results():
    """Get latest REAL scan results"""
    if current_scan is None:
        return jsonify({'error': 'No scan results available'}), 404
    
    return jsonify(current_scan)

@app.route('/api/network-info')
def network_info():
    """Get network configuration"""
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
        return jsonify({
            'subnet': config['network']['subnet'],
            'gateway': config['network'].get('gateway', '192.168.9.1')
        })
    except:
        return jsonify({
            'subnet': '192.168.9.0/24',
            'gateway': '192.168.9.1'
        })

@app.route('/api/test')
def test():
    """Test API"""
    return jsonify({
        'status': 'ok',
        'message': 'Production API is working',
        'imports_ok': IMPORTS_OK
    })

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': f'Server error: {str(e)}'}), 500

if __name__ == '__main__':
    print("\n" + "="*70)
    print("🛡️  PROFESSIONAL SECURITY SCANNER - PRODUCTION MODE")
    print("="*70)
    print("\n✅ Network: 192.168.9.0/24")
    print("✅ Real Nmap Scanning: Enabled")
    print("✅ Ollama AI Analysis: Check if running (ollama serve)")
    print("\n🌐 Starting server...")
    print("   URL: http://localhost:5000")
    print("\n📝 Features:")
    print("   • Auto-discovers live hosts")
    print("   • Real port scanning with Nmap")
    print("   • Real vulnerability detection")
    print("   • Ollama AI recommendations")
    print("   • HTML report generation")
    print("\n" + "="*70 + "\n")
    
    if not IMPORTS_OK:
        print(f"⚠️  WARNING: Import error detected: {IMPORT_ERROR}")
        print("Make sure all Python files are in the same directory")
    
    app.run(host='0.0.0.0', port=5000, debug=False)