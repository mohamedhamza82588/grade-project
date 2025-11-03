// Sample scan data
const scanData = {
  network: {
    subnet: "192.168.10.0/24",
    total_hosts: 3,
    scan_time: "2025-10-28 12:30:00"
  },
  hosts: [
    {
      name: "Ubuntu Vulnerable Server",
      ip: "192.168.10.10",
      status: "up",
      os: "Ubuntu 22.04",
      open_ports: [
        { port: 21, service: "FTP", version: "vsftpd 3.0.5", risk: "high" },
        { port: 22, service: "SSH", version: "OpenSSH 8.9", risk: "low" },
        { port: 23, service: "Telnet", version: "telnetd", risk: "critical" },
        { port: 80, service: "HTTP", version: "Apache 2.4.52", risk: "medium" },
        { port: 3306, service: "MySQL", version: "8.0.32", risk: "medium" }
      ]
    },
    {
      name: "Ubuntu Secure Server",
      ip: "192.168.10.11",
      status: "up",
      os: "Ubuntu 22.04",
      open_ports: [
        { port: 22, service: "SSH", version: "OpenSSH 8.9", risk: "low" },
        { port: 443, service: "HTTPS", version: "Apache 2.4.52", risk: "low" }
      ]
    },
    {
      name: "Kali Linux",
      ip: "192.168.10.20",
      status: "up",
      os: "Kali Linux",
      open_ports: [
        { port: 22, service: "SSH", version: "OpenSSH 9.2", risk: "low" }
      ]
    }
  ],
  vulnerabilities: [
    {
      id: 1,
      type: "Telnet Service Running",
      severity: "critical",
      host: "192.168.10.10",
      port: 23,
      description: "Telnet transmits data in plaintext including passwords",
      cvss: 9.8,
      recommendation: "Disable Telnet immediately and use SSH instead",
      commands: [
        "sudo systemctl stop telnetd",
        "sudo systemctl disable telnetd",
        "sudo apt remove telnetd -y"
      ]
    },
    {
      id: 2,
      type: "Anonymous FTP Access",
      severity: "high",
      host: "192.168.10.10",
      port: 21,
      description: "FTP server allows anonymous access",
      cvss: 7.5,
      recommendation: "Disable anonymous FTP or switch to SFTP",
      commands: [
        "sudo nano /etc/vsftpd.conf",
        "# Set: anonymous_enable=NO",
        "sudo systemctl restart vsftpd"
      ]
    },
    {
      id: 3,
      type: "Unencrypted HTTP",
      severity: "medium",
      host: "192.168.10.10",
      port: 80,
      description: "Web server not using HTTPS encryption",
      cvss: 5.3,
      recommendation: "Enable HTTPS with SSL certificate",
      commands: [
        "sudo apt install certbot python3-certbot-apache -y",
        "sudo certbot --apache -d yourdomain.com"
      ]
    },
    {
      id: 4,
      type: "MySQL Remote Access",
      severity: "medium",
      host: "192.168.10.10",
      port: 3306,
      description: "MySQL accessible from network",
      cvss: 5.0,
      recommendation: "Bind MySQL to localhost only",
      commands: [
        "sudo nano /etc/mysql/mysql.conf.d/mysqld.cnf",
        "# Set: bind-address = 127.0.0.1",
        "sudo systemctl restart mysql"
      ]
    }
  ],
  ai_analysis: {
    executive_summary: "Your network has CRITICAL security issues requiring immediate attention. The vulnerable server (192.168.10.10) has Telnet enabled, which is a severe security risk. Anonymous FTP and unencrypted HTTP services also present significant vulnerabilities. However, your secure server (192.168.10.11) is properly configured with only HTTPS and SSH.",
    overall_risk: "HIGH",
    security_score: 42,
    top_priorities: [
      {
        priority: 1,
        title: "URGENT: Disable Telnet",
        description: "Telnet on port 23 allows unencrypted remote access. Attackers can intercept credentials.",
        time_estimate: "5 minutes"
      },
      {
        priority: 2,
        title: "Secure FTP Service",
        description: "Anonymous FTP access allows unauthorized file access. Switch to SFTP or disable FTP.",
        time_estimate: "10 minutes"
      },
      {
        priority: 3,
        title: "Enable HTTPS",
        description: "HTTP traffic is unencrypted. Enable HTTPS to protect data in transit.",
        time_estimate: "20 minutes"
      }
    ],
    estimated_total_time: "35 minutes",
    risk_reduction: "85%"
  },
  comparison: {
    previous_score: 28,
    current_score: 42,
    improvement: "+50%"
  }
};

// State management
let currentScanResults = null;
let isScanning = false;

// Page navigation
function showPage(pageId) {
  document.querySelectorAll('.page').forEach(page => {
    page.classList.remove('active');
  });
  document.getElementById(pageId).classList.add('active');
}

// Start scan process
function startScan() {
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
  
  // Simulate scanning process
  const stages = [
    { stage: 1, text: "Discovering hosts...", duration: 3000 },
    { stage: 2, text: "Scanning ports...", duration: 5000 },
    { stage: 3, text: "Detecting vulnerabilities...", duration: 4000 },
    { stage: 4, text: "Analyzing with AI...", duration: 3000 },
    { stage: 5, text: "Generating report...", duration: 2000 }
  ];
  
  let currentProgress = 0;
  let currentStageIndex = 0;
  
  function updateProgress(percentage) {
    currentProgress = percentage;
    const offset = 754 - (754 * percentage / 100);
    progressRing.style.strokeDashoffset = offset;
    document.getElementById('progressPercentage').textContent = Math.round(percentage) + '%';
  }
  
  function runStage(index) {
    if (index >= stages.length) {
      completeScan();
      return;
    }
    
    const stage = stages[index];
    const stageElement = document.querySelector(`.stage[data-stage="${stage.stage}"]`);
    
    // Mark current stage as active
    stageElement.classList.add('active');
    document.getElementById('progressStatus').textContent = stage.text;
    
    // Animate progress for this stage
    const startProgress = (index / stages.length) * 100;
    const endProgress = ((index + 1) / stages.length) * 100;
    const progressDuration = stage.duration;
    const startTime = Date.now();
    
    function animateProgress() {
      const elapsed = Date.now() - startTime;
      const progress = Math.min(elapsed / progressDuration, 1);
      const currentPercentage = startProgress + (endProgress - startProgress) * progress;
      
      updateProgress(currentPercentage);
      
      if (progress < 1) {
        requestAnimationFrame(animateProgress);
      } else {
        // Mark stage as completed
        stageElement.classList.remove('active');
        stageElement.classList.add('completed');
        
        // Move to next stage
        setTimeout(() => runStage(index + 1), 500);
      }
    }
    
    animateProgress();
  }
  
  // Start first stage
  runStage(0);
}

// Complete scan and show results
function completeScan() {
  currentScanResults = scanData;
  isScanning = false;
  
  // Update last scan time
  const now = new Date();
  document.getElementById('lastScanTime').textContent = now.toLocaleTimeString();
  
  // Show results page
  setTimeout(() => {
    showPage('resultsPage');
    displayResults(scanData);
    updateStatsGrid(scanData);
  }, 1000);
}

// Display scan results
function displayResults(data) {
  // Update security score
  const score = data.ai_analysis.security_score;
  document.getElementById('securityScore').textContent = score;
  
  // Update gauge
  const gaugeFill = document.getElementById('gaugeFill');
  const gaugeOffset = 377 - (377 * score / 100);
  setTimeout(() => {
    gaugeFill.style.strokeDashoffset = gaugeOffset;
  }, 500);
  
  // Update gauge color based on score
  if (score < 40) {
    gaugeFill.style.stroke = '#ef4444';
  } else if (score < 70) {
    gaugeFill.style.stroke = '#f59e0b';
  } else {
    gaugeFill.style.stroke = '#10b981';
  }
  
  // Update risk level
  const riskBadge = document.querySelector('.risk-badge');
  riskBadge.textContent = data.ai_analysis.overall_risk + ' RISK';
  
  // Update description
  document.getElementById('scoreDescription').textContent = 
    score < 40 ? 'Your network requires immediate attention' :
    score < 70 ? 'Your network has some vulnerabilities to address' :
    'Your network security is in good shape';
  
  // Update comparison
  document.querySelector('.comparison-value').textContent = data.comparison.improvement;
  
  // Count vulnerabilities by severity
  const counts = { critical: 0, high: 0, medium: 0, low: 0 };
  data.vulnerabilities.forEach(v => {
    counts[v.severity]++;
  });
  
  document.getElementById('criticalCount').textContent = counts.critical;
  document.getElementById('highCount').textContent = counts.high;
  document.getElementById('mediumCount').textContent = counts.medium;
  document.getElementById('lowCount').textContent = counts.low;
  
  // Display hosts
  displayHosts(data.hosts);
  
  // Display AI recommendations
  displayAIRecommendations(data.ai_analysis);
  
  // Display vulnerability details
  displayVulnerabilities(data.vulnerabilities);
}

// Display hosts
function displayHosts(hosts) {
  const hostsGrid = document.getElementById('hostsGrid');
  hostsGrid.innerHTML = '';
  
  hosts.forEach(host => {
    const hostCard = document.createElement('div');
    hostCard.className = 'host-card slide-in';
    
    const portsHtml = host.open_ports.map(port => `
      <div class="port-item">
        <div class="port-info">
          <span class="port-number">${port.port}</span>
          <span class="port-service">${port.service} ${port.version}</span>
        </div>
        <span class="risk-badge-small ${port.risk}">${port.risk}</span>
      </div>
    `).join('');
    
    hostCard.innerHTML = `
      <div class="host-header">
        <div class="host-name">${host.name}</div>
        <div class="host-ip">${host.ip}</div>
      </div>
      <div class="host-os">OS: ${host.os}</div>
      <div class="ports-list">
        ${portsHtml}
      </div>
    `;
    
    hostsGrid.appendChild(hostCard);
  });
}

// Display AI recommendations
function displayAIRecommendations(aiAnalysis) {
  // Executive summary
  document.getElementById('aiSummary').textContent = aiAnalysis.executive_summary;
  
  // Top priorities
  const prioritiesGrid = document.getElementById('prioritiesGrid');
  prioritiesGrid.innerHTML = '';
  
  aiAnalysis.top_priorities.forEach(priority => {
    const priorityCard = document.createElement('div');
    priorityCard.className = 'priority-card slide-in';
    
    priorityCard.innerHTML = `
      <div class="priority-number">${priority.priority}</div>
      <div class="priority-content">
        <div class="priority-title">${priority.title}</div>
        <div class="priority-description">${priority.description}</div>
        <div class="priority-meta">
          <span>⏱️ ${priority.time_estimate}</span>
        </div>
      </div>
    `;
    
    prioritiesGrid.appendChild(priorityCard);
  });
}

// Display vulnerabilities
function displayVulnerabilities(vulnerabilities) {
  const vulnList = document.getElementById('vulnerabilitiesList');
  vulnList.innerHTML = '';
  
  vulnerabilities.forEach(vuln => {
    const vulnCard = document.createElement('div');
    vulnCard.className = `vuln-detail-card ${vuln.severity} slide-in`;
    
    const commandsHtml = vuln.commands.map(cmd => `
      <div class="command-item">
        <code>${cmd}</code>
        <button class="copy-btn" onclick="copyToClipboard('${cmd.replace(/'/g, "\\'")}')">Copy</button>
      </div>
    `).join('');
    
    vulnCard.innerHTML = `
      <div class="vuln-detail-header">
        <div class="vuln-title">${vuln.type}</div>
        <div class="vuln-severity ${vuln.severity}">${vuln.severity}</div>
      </div>
      <div class="vuln-meta">
        <span>🎯 ${vuln.host}:${vuln.port}</span>
        <span>📊 CVSS: ${vuln.cvss}</span>
      </div>
      <div class="vuln-description">${vuln.description}</div>
      <div class="vuln-recommendation">
        <strong>💡 Recommendation:</strong> ${vuln.recommendation}
      </div>
      <div class="vuln-commands">
        ${commandsHtml}
      </div>
    `;
    
    vulnList.appendChild(vulnCard);
  });
}

// Update stats grid
function updateStatsGrid(data) {
  document.getElementById('statScore').textContent = data.ai_analysis.security_score;
  document.getElementById('statVulns').textContent = data.vulnerabilities.length;
  document.getElementById('statHosts').textContent = data.hosts.length;
  
  const totalPorts = data.hosts.reduce((sum, host) => sum + host.open_ports.length, 0);
  document.getElementById('statPorts').textContent = totalPorts;
  
  document.getElementById('statsGrid').classList.add('visible');
}

// Copy to clipboard
function copyToClipboard(text) {
  // Create a temporary textarea
  const textarea = document.createElement('textarea');
  textarea.value = text;
  textarea.style.position = 'fixed';
  textarea.style.opacity = '0';
  document.body.appendChild(textarea);
  textarea.select();
  
  try {
    document.execCommand('copy');
    // Show feedback
    const event = new CustomEvent('copy-success');
    document.dispatchEvent(event);
  } catch (err) {
    console.error('Failed to copy:', err);
  }
  
  document.body.removeChild(textarea);
}

// Download report
function downloadReport() {
  if (!currentScanResults) return;
  
  // Generate report content
  let reportContent = `NETWORK SECURITY ASSESSMENT REPORT\n`;
  reportContent += `===========================================\n\n`;
  reportContent += `Scan Date: ${new Date().toLocaleString()}\n`;
  reportContent += `Network: ${currentScanResults.network.subnet}\n`;
  reportContent += `Security Score: ${currentScanResults.ai_analysis.security_score}/100\n`;
  reportContent += `Overall Risk: ${currentScanResults.ai_analysis.overall_risk}\n\n`;
  
  reportContent += `EXECUTIVE SUMMARY\n`;
  reportContent += `===========================================\n`;
  reportContent += `${currentScanResults.ai_analysis.executive_summary}\n\n`;
  
  reportContent += `SCANNED HOSTS\n`;
  reportContent += `===========================================\n`;
  currentScanResults.hosts.forEach(host => {
    reportContent += `\n${host.name} (${host.ip})\n`;
    reportContent += `OS: ${host.os}\n`;
    reportContent += `Open Ports:\n`;
    host.open_ports.forEach(port => {
      reportContent += `  - Port ${port.port}: ${port.service} ${port.version} [Risk: ${port.risk.toUpperCase()}]\n`;
    });
  });
  
  reportContent += `\n\nVULNERABILITIES\n`;
  reportContent += `===========================================\n`;
  currentScanResults.vulnerabilities.forEach((vuln, index) => {
    reportContent += `\n${index + 1}. ${vuln.type} [${vuln.severity.toUpperCase()}]\n`;
    reportContent += `   Host: ${vuln.host}:${vuln.port}\n`;
    reportContent += `   CVSS: ${vuln.cvss}\n`;
    reportContent += `   Description: ${vuln.description}\n`;
    reportContent += `   Recommendation: ${vuln.recommendation}\n`;
    reportContent += `   Remediation Commands:\n`;
    vuln.commands.forEach(cmd => {
      reportContent += `     ${cmd}\n`;
    });
  });
  
  reportContent += `\n\nAI RECOMMENDATIONS\n`;
  reportContent += `===========================================\n`;
  currentScanResults.ai_analysis.top_priorities.forEach(priority => {
    reportContent += `\n${priority.priority}. ${priority.title}\n`;
    reportContent += `   ${priority.description}\n`;
    reportContent += `   Estimated Time: ${priority.time_estimate}\n`;
  });
  
  reportContent += `\n\nTotal Estimated Time: ${currentScanResults.ai_analysis.estimated_total_time}\n`;
  reportContent += `Expected Risk Reduction: ${currentScanResults.ai_analysis.risk_reduction}\n`;
  
  // Create and download file
  const blob = new Blob([reportContent], { type: 'text/plain' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `security-report-${Date.now()}.txt`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}

// Event listeners
document.getElementById('startScanBtn').addEventListener('click', startScan);
document.getElementById('newScanBtn').addEventListener('click', () => {
  showPage('landingPage');
});
document.getElementById('downloadReportBtn').addEventListener('click', downloadReport);

// Initialize
showPage('landingPage');