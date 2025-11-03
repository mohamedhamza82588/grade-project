#!/usr/bin/env python3
"""
AI Analyzer - Real Ollama AI Analysis
Production-ready with error handling
"""

import json

class RealAIAnalyzer:
    """Real AI analysis using Ollama"""
    
    def __init__(self, config_file='config.json'):
        """Initialize AI analyzer"""
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
        except:
            config = {
                'ai': {
                    'model': 'llama3',
                    'base_url': 'http://localhost:11434',
                    'enabled': True
                }
            }
        
        self.model = config['ai'].get('model', 'llama3')
        self.base_url = config['ai'].get('base_url', 'http://localhost:11434')
        self.ai_enabled = config['ai'].get('enabled', True)
    
    def analyze_real_results(self, scan_results):
        """Analyze REAL scan results from actual network scanning"""
        print("🤖 Running AI Analysis on Real Scan Data...")
        
        if not self.ai_enabled:
            return {'status': 'AI disabled'}
        
        if 'error' in scan_results:
            return {'status': 'Scan had errors', 'error': scan_results.get('error')}
        
        try:
            import ollama
        except ImportError:
            return {
                'status': 'error',
                'message': 'Ollama not installed. Install with: pip install ollama',
                'ai_analysis': 'Ollama AI is not available. Results are still valid but without AI analysis.'
            }
        
        summary = scan_results.get('summary', {})
        vulns = scan_results.get('vulnerabilities', [])
        hosts = scan_results.get('hosts', [])
        
        # Build prompt from REAL data
        prompt = f"""REAL NETWORK SCAN RESULTS - Analyze and provide recommendations:

NETWORK: {scan_results.get('network', 'Unknown')}
SCAN TIME: {scan_results.get('timestamp', 'Unknown')}

DISCOVERED HOSTS: {summary.get('total_hosts_discovered', 0)}
HOSTS UP: {summary.get('hosts_up', 0)}
TOTAL VULNERABILITIES: {summary.get('total_vulnerabilities', 0)}

SEVERITY BREAKDOWN:
- Critical: {summary.get('critical', 0)}
- High: {summary.get('high', 0)}
- Medium: {summary.get('medium', 0)}
- Low: {summary.get('low', 0)}

SECURITY SCORE: {summary.get('security_score', 0)}/100

TOP VULNERABILITIES:
{json.dumps(vulns[:5] if vulns else [], indent=2)}

HOSTS SCANNED:
{json.dumps([{'ip': h.get('ip'), 'status': h.get('status'), 'open_ports': h.get('open_ports')} for h in hosts[:3]], indent=2)}

Please provide:
1. Executive Summary (2-3 sentences)
2. Overall Risk Level (CRITICAL/HIGH/MEDIUM/LOW)
3. Top 3 Priority Actions
4. Estimated Time to Fix
5. Expected Risk Reduction Percentage

Be concise and technical."""
        
        try:
            response = ollama.chat(
                model=self.model,
                messages=[{
                    'role': 'user',
                    'content': prompt
                }]
            )
            
            analysis_text = response['message']['content']
            
            print("✅ AI Analysis Complete\n")
            
            return {
                'status': 'success',
                'ai_analysis': analysis_text,
                'model': self.model,
                'vulnerabilities_analyzed': len(vulns),
                'hosts_analyzed': len(hosts)
            }
        
        except Exception as e:
            print(f"⚠️  AI Analysis failed: {str(e)}")
            return {
                'status': 'error',
                'error': str(e),
                'message': 'Make sure Ollama is running: ollama serve',
                'ai_analysis': 'AI analysis unavailable but scan results are still valid.'
            }