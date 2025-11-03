let currentScanResults = null;
let isScanning = false;
let scanResults = null;

// Page navigation
function showPage(pageId) {
    document.querySelectorAll('.page').forEach(page => {
        page.classList.remove('active');
    });
    document.getElementById(pageId).classList.add('active');
}

// ====== REAL API CALL - NO FAKE DATA ======
async function startScan() {
    if (isScanning) return;
    
    isScanning = true;
    showPage('scanningPage');
    
    // Reset progress
    const progressRing = document.getElementById('progressRing');
    progressRing.style.strokeDashoffset = 754;
    
    // Reset stages
    document.querySelectorAll('.stage').forEach(stage => {
        stage.classList.remove('active', 'completed');
    });
    
    try {
        // REAL: Start scan on backend
        console.log('🔍 Starting REAL network scan...');
        const startResponse = await fetch('/api/start-scan', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        if (!startResponse.ok) {
            throw new Error('Failed to start scan');
        }
        
        // Poll for results
        await pollForResults();
        
    } catch (error) {
        console.error('❌ Scan error:', error);
        showErrorPage(error.message);
        isScanning = false;
    }
}

// Poll backend for scan completion
async function pollForResults() {
    const maxAttempts = 120; // 2 minutes max
    let attempts = 0;
    
    const pollInterval = setInterval(async () => {
        attempts++;
        
        try {
            // Get scan status
            const statusResponse = await fetch('/api/scan-status');
            const status = await statusResponse.json();
            
            console.log('📊 Scan status:', status);
            
            // Update progress based on status
            updateProgressFromStatus(status.progress);
            
            // Check if scan complete
            if (!status.in_progress && status.has_results) {
                clearInterval(pollInterval);
                
                // Get final results
                const resultsResponse = await fetch('/api/scan-results');
                const results = await resultsResponse.json();
                
                console.log('✅ Scan complete! Results received:', results);
                
                // Check for errors
                if (results.error) {
                    throw new Error(results.error);
                }
                
                // Display results
                completeScan(results);
                return;
            }
            
            // Stop if max attempts reached
            if (attempts >= maxAttempts) {
                clearInterval(pollInterval);
                throw new Error('Scan timeout - took too long');
            }
            
        } catch (error) {
            console.error('Polling error:', error);
            clearInterval(pollInterval);
            showErrorPage(error.message);
            isScanning = false;
        }
    }, 1000); // Poll every 1 second
}

// Update progress visualization from real status
function updateProgressFromStatus(progress) {
    if (!progress) return;
    
    const percentage = progress.progress || 0;
    const message = progress.message || 'Scanning...';
    
    // Update progress ring
    const progressRing = document.getElementById('progressRing');
    const offset = 754 - (754 * percentage / 100);
    progressRing.style.strokeDashoffset = offset;
    
    // Update percentage text
    document.getElementById('progressPercentage').textContent = Math.round(percentage) + '%';
    
    // Update status message
    document.getElementById('progressStatus').textContent = message;
    
    // Update stage indicators
    updateStageIndicators(progress.status);
}

// Update visible stages based on real scan status
function updateStageIndicators(status) {
    const stages = {
        'discovering': 1,
        'in_progress': 2,
        'complete': 3,
        'analyzing': 4,
        'reporting': 5,
        'complete': 5
    };
    
    const currentStage = stages[status] || 1;
    
    document.querySelectorAll('.stage').forEach((stage, index) => {
        const stageNum = index + 1;
        stage.classList.remove('active', 'completed');
        
        if (stageNum === currentStage) {
            stage.classList.add('active');
        } else if (stageNum < currentStage) {
            stage.classList.add('completed');
        }
    });
}

// Complete scan with REAL results
function completeScan(data) {
    console.log('🎉 Processing real scan results...', data);
    
    currentScanResults = data;
    isScanning = false;
    
    // Update last scan time
    const now = new Date();
    document.getElementById('lastScanTime').textContent = now.toLocaleTimeString();
    
    // Show results page
    setTimeout(() => {
        showPage('resultsPage');
        displayResults(data);
        updateStatsGrid(data);
    }, 1000);
}

// Display REAL scan results
function displayResults(data) {
    console.log('📊 Displaying real results:', data);
    
    if (!data.summary) {
        console.error('Invalid data format');
        return;
    }
    
    const summary = data.summary;
    const security_score = summary.security_score || 0;
    
    // Update security score
    document.getElementById('securityScore').textContent = security_score;
    
    // Update gauge
    const gaugeFill = document.getElementById('gaugeFill');
    const gaugeOffset = 377 - (377 * security_score / 100);
    
    setTimeout(() => {
        gaugeFill.style.strokeDashoffset = gaugeOffset;
    }, 500);
    
    // Update gauge color based on score
    if (security_score < 40) {
        gaugeFill.style.stroke = '#ef4444';
    } else if (security_score < 70) {
        gaugeFill.style.stroke = '#f59e0b';
    } else {
        gaugeFill.style.stroke = '#10b981';
    }
    
    // Update risk level
    const riskLevel = security_score < 40 ? 'CRITICAL' : security_score < 70 ? 'HIGH' : 'LOW';
    const riskBadge = document.querySelector('.risk-badge');
    riskBadge.textContent = riskLevel + ' RISK';
    
    // Update description
    document.getElementById('scoreDescription').textContent = 
        security_score < 40 ? 'Your network requires immediate attention' : 
        security_score < 70 ? 'Your network has some vulnerabilities to address' : 
        'Your network security is in good shape';
    
    // Update vulnerability counts
    document.getElementById('criticalCount').textContent = summary.critical || 0;
    document.getElementById('highCount').textContent = summary.high || 0;
    document.getElementById('mediumCount').textContent = summary.medium || 0;
    document.getElementById('lowCount').textContent = summary.low || 0;
    
    // Display hosts from REAL scan
    displayHosts(data.hosts);
    
    // Display AI analysis
    if (data.ai_analysis && data.ai_analysis.ai_analysis) {
        displayAIRecommendations(data.ai_analysis);
    }
    
    // Display vulnerabilities from REAL scan
    displayVulnerabilities(data.vulnerabilities);
}

// Display REAL hosts from scan
function displayHosts(hosts) {
    const hostsGrid = document.getElementById('hostsGrid');
    if (!hostsGrid) return;
    
    hostsGrid.innerHTML = '';
    
    if (!hosts || hosts.length === 0) {
        hostsGrid.innerHTML = '<p>No hosts discovered</p>';
        return;
    }
    
    hosts.forEach(host => {
        const hostCard = document.createElement('div');
        hostCard.className = 'host-card slide-in';
        
        const portsHtml = (host.open_ports || []).map(port => 
            `<div style="font-size: 0.85rem; color: #94a3b8; margin: 4px 0;">
                Port ${port}: ${host.services && host.services.find(s => s.port === port)?.service || 'Unknown'}
            </div>`
        ).join('');
        
        hostCard.innerHTML = `
            <div style="display: flex; justify-content: space-between; margin-bottom: 12px;">
                <div>
                    <div style="font-weight: 600; color: #f1f5f9;">${host.ip}</div>
                    <div style="font-size: 0.85rem; color: #94a3b8;">${host.hostname || 'Unknown'}</div>
                </div>
                <span class="status-badge status-${host.status}">
                    ${host.status.toUpperCase()}
                </span>
            </div>
            <div style="border-top: 1px solid rgba(148, 163, 184, 0.2); padding-top: 8px;">
                <div style="font-size: 0.8rem; color: #94a3b8; margin-bottom: 4px;">
                    ${host.open_ports ? host.open_ports.length : 0} open ports
                </div>
                ${portsHtml}
            </div>
        `;
        
        hostsGrid.appendChild(hostCard);
    });
}

// Display REAL vulnerabilities from scan
function displayVulnerabilities(vulnerabilities) {
    const vulnContainer = document.getElementById('vulnerabilitiesContainer');
    if (!vulnContainer) return;
    
    vulnContainer.innerHTML = '';
    
    if (!vulnerabilities || vulnerabilities.length === 0) {
        vulnContainer.innerHTML = '<p>No vulnerabilities found!</p>';
        return;
    }
    
    vulnerabilities.forEach(vuln => {
        const vulnCard = document.createElement('div');
        vulnCard.className = `vulnerability-card severity-${vuln.severity}`;
        
        const commandsHtml = (vuln.commands || []).map(cmd => 
            `<div class="command-box"><code>${cmd}</code></div>`
        ).join('');
        
        vulnCard.innerHTML = `
            <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 12px;">
                <div style="flex: 1;">
                    <div style="font-weight: 600; color: #f1f5f9;">${vuln.type}</div>
                    <div style="font-size: 0.85rem; color: #94a3b8; margin-top: 4px;">
                        ${vuln.host}:${vuln.port}
                    </div>
                </div>
                <span class="severity-badge" style="background-color: ${getSeverityColor(vuln.severity)}; padding: 4px 12px; border-radius: 4px; font-size: 0.75rem; font-weight: 600;">
                    ${vuln.severity.toUpperCase()}
                </span>
            </div>
            <div style="margin: 12px 0; color: #cbd5e1; font-size: 0.9rem;">
                ${vuln.description}
            </div>
            ${commandsHtml}
        `;
        
        vulnContainer.appendChild(vulnCard);
    });
}

// Display AI recommendations from REAL analysis
function displayAIRecommendations(aiAnalysis) {
    const aiContainer = document.getElementById('aiRecommendations');
    if (!aiContainer) return;
    
    if (!aiAnalysis || !aiAnalysis.ai_analysis) {
        aiContainer.innerHTML = '<p>AI analysis not available</p>';
        return;
    }
    
    aiContainer.innerHTML = `
        <div style="color: #f1f5f9; line-height: 1.6;">
            ${aiAnalysis.ai_analysis.split('\n').map(line => 
                `<p style="margin: 8px 0;">${line}</p>`
            ).join('')}
        </div>
    `;
}

// Update stats grid
function updateStatsGrid(data) {
    const summary = data.summary || {};
    
    // Update total hosts
    const hostsElement = document.querySelector('[data-stat="hosts"]');
    if (hostsElement) {
        hostsElement.textContent = summary.total_hosts_discovered || 0;
    }
    
    // Update open ports
    const portsElement = document.querySelector('[data-stat="ports"]');
    if (portsElement) {
        portsElement.textContent = summary.total_open_ports || 0;
    }
    
    // Update vulnerabilities
    const vulnElement = document.querySelector('[data-stat="vulns"]');
    if (vulnElement) {
        vulnElement.textContent = summary.total_vulnerabilities || 0;
    }
}

// Error handling
function showErrorPage(errorMsg) {
    showPage('resultsPage');
    const resultsContainer = document.getElementById('resultsContainer');
    if (resultsContainer) {
        resultsContainer.innerHTML = `
            <div style="text-align: center; padding: 2rem; color: #ef4444;">
                <h2>❌ Scan Failed</h2>
                <p>${errorMsg}</p>
                <p style="font-size: 0.9rem; color: #94a3b8; margin-top: 1rem;">
                    Make sure:<br/>
                    • All Python files are in the same folder<br/>
                    • Flask is running (python app.py)<br/>
                    • EVE-NG network is accessible<br/>
                    • Network devices are online
                </p>
            </div>
        `;
    }
}

// Helper: Get severity color
function getSeverityColor(severity) {
    const colors = {
        'critical': '#dc2626',
        'high': '#ea580c',
        'medium': '#f59e0b',
        'low': '#10b981'
    };
    return colors[severity] || '#94a3b8';
}

// Initialize
console.log('✅ App loaded - Ready to scan REAL network!');