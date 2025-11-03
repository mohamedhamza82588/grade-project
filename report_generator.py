#!/usr/bin/env python3
"""
Report Generator - Generate HTML reports from real scan data
Production-ready with error handling
"""

import json
from datetime import datetime
from pathlib import Path

class RealReportGenerator:
    """Generate HTML reports from real scan data"""
    
    def __init__(self, output_dir='results'):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def generate_html_report(self, scan_results, ai_analysis):
        """Generate HTML report from real data"""
        
        try:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            scan_time = scan_results.get('timestamp', 'Unknown')
            summary = scan_results.get('summary', {})
            vulns = scan_results.get('vulnerabilities', [])
            hosts = scan_results.get('hosts', [])
            
            html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Network Security Scan Report</title>
    <style>
        * {{ margin: 0; padding: 0; }}
        body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f5f5f5; margin: 20px; }}
        .container {{ max-width: 1000px; margin: 0 auto; background: white; padding: 40px; box-shadow: 0 0 20px rgba(0,0,0,0.1); border-radius: 10px; }}
        h1 {{ color: #1e88e5; border-bottom: 3px solid #1e88e5; padding-bottom: 15px; margin-bottom: 30px; }}
        h2 {{ color: #424242; margin-top: 30px; margin-bottom: 15px; }}
        .score-box {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 10px; text-align: center; margin: 20px 0; }}
        .score-number {{ font-size: 48px; font-weight: bold; }}
        .score-label {{ font-size: 18px; margin-top: 10px; }}
        .summary-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; margin: 20px 0; }}
        .summary-card {{ background: #f5f5f5; padding: 15px; border-radius: 5px; text-align: center; }}
        .summary-card-number {{ font-size: 32px; font-weight: bold; color: #1e88e5; }}
        .summary-card-label {{ font-size: 12px; color: #666; margin-top: 5px; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        th {{ background: #1e88e5; color: white; padding: 12px; text-align: left; }}
        td {{ padding: 12px; border-bottom: 1px solid #ddd; }}
        tr:hover {{ background: #f9f9f9; }}
        .critical {{ color: #d32f2f; font-weight: bold; }}
        .high {{ color: #f57c00; font-weight: bold; }}
        .medium {{ color: #fbc02d; font-weight: bold; }}
        .low {{ color: #388e3c; font-weight: bold; }}
        .port-list {{ background: #f5f5f5; padding: 10px; border-radius: 5px; font-family: monospace; }}
        .command-box {{ background: #1e1e1e; color: #00ff00; padding: 15px; border-radius: 5px; font-family: 'Courier New'; margin: 15px 0; overflow-x: auto; }}
        .ai-section {{ background: #e3f2fd; padding: 20px; border-left: 4px solid #1e88e5; margin: 20px 0; border-radius: 5px; }}
        .footer {{ text-align: center; color: #999; font-size: 12px; margin-top: 40px; padding-top: 20px; border-top: 1px solid #ddd; }}
        .vuln-card {{ border-left: 4px solid #d32f2f; padding: 15px; margin: 15px 0; background: #f9f9f9; border-radius: 5px; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🛡️ Network Security Scan Report</h1>
        
        <div class="score-box">
            <div class="score-number">{summary.get('security_score', 0)}</div>
            <div class="score-label">Security Score / 100</div>
        </div>
        
        <h2>📊 Scan Summary</h2>
        <div class="summary-grid">
            <div class="summary-card">
                <div class="summary-card-number">{summary.get('total_hosts_discovered', 0)}</div>
                <div class="summary-card-label">Hosts Discovered</div>
            </div>
            <div class="summary-card">
                <div class="summary-card-number">{summary.get('total_vulnerabilities', 0)}</div>
                <div class="summary-card-label">Vulnerabilities</div>
            </div>
            <div class="summary-card">
                <div class="summary-card-number">{summary.get('total_open_ports', 0)}</div>
                <div class="summary-card-label">Open Ports</div>
            </div>
            <div class="summary-card">
                <div class="summary-card-number">{summary.get('critical', 0)}</div>
                <div class="summary-card-label">Critical</div>
            </div>
        </div>
        
        <h2>🖥️ Scanned Hosts</h2>
        <table>
            <tr>
                <th>Host IP</th>
                <th>Hostname</th>
                <th>Status</th>
                <th>Open Ports</th>
            </tr>
"""
            
            for host in hosts:
                ports_str = ', '.join(map(str, host.get('open_ports', []))) if host.get('open_ports') else 'None'
                html += f"""
            <tr>
                <td>{host.get('ip', 'N/A')}</td>
                <td>{host.get('hostname', 'N/A')}</td>
                <td>{host.get('status', 'N/A')}</td>
                <td class="port-list">{ports_str}</td>
            </tr>
"""
            
            html += """
        </table>
        
        <h2>🔴 Vulnerabilities Found</h2>
"""
            
            if vulns:
                for vuln in vulns:
                    severity_class = vuln.get('severity', 'low').lower()
                    color = '#d32f2f' if severity_class == 'critical' else '#f57c00' if severity_class == 'high' else '#fbc02d'
                    html += f"""
        <div class="vuln-card" style="border-left-color: {color};">
            <h3><span class="{severity_class}">[{vuln.get('severity', 'UNKNOWN').upper()}]</span> {vuln.get('type', 'Unknown')} (Port {vuln.get('port', 'N/A')})</h3>
            <p><strong>Host:</strong> {vuln.get('host', 'N/A')}</p>
            <p><strong>Description:</strong> {vuln.get('description', 'N/A')}</p>
            <p><strong>CVSS Score:</strong> {vuln.get('cvss', 'N/A')}</p>
            <div><strong>Fix Commands:</strong></div>
"""
                    for cmd in vuln.get('commands', []):
                        html += f'<div class="command-box">{cmd}</div>'
                    html += '</div>'
            else:
                html += '<p style="color: #388e3c; font-weight: bold;">✅ No vulnerabilities found!</p>'
            
            html += """
        
        <div class="ai-section">
            <h2>🤖 AI Security Analysis</h2>
"""
            
            if ai_analysis and 'ai_analysis' in ai_analysis:
                analysis_text = ai_analysis['ai_analysis'].replace('\n', '<br>')
                html += f'<p>{analysis_text}</p>'
            else:
                html += '<p>AI analysis not available</p>'
            
            html += f"""
        </div>
        
        <div class="footer">
            <p>Report generated: {timestamp}</p>
            <p>Network: {scan_results.get('network', 'Unknown')}</p>
            <p>Professional Security Scanner v1.0</p>
        </div>
    </div>
</body>
</html>
"""
            
            filename = self.output_dir / f'scan_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.html'
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(html)
            
            print(f"✅ HTML Report saved: {filename}\n")
            return str(filename)
        
        except Exception as e:
            print(f"Error generating report: {e}")
            return None