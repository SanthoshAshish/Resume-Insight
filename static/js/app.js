// --- STATE MANAGEMENT ---
let currentReportId = null;
const scoreCircumference = 2 * Math.PI * 68; // Radius is 68, circumference approx 427.26

// --- DOM ELEMENTS ---
const elements = {
    // View containers
    welcomeView: document.getElementById('welcomeView'),
    loaderView: document.getElementById('loaderView'),
    dashboardView: document.getElementById('dashboardView'),
    analysisProgressText: document.getElementById('analysisProgressText'),
    
    // Sidebar Upload Elements
    uploadZone: document.getElementById('uploadZone'),
    fileInput: document.getElementById('fileInput'),
    uploadArrow: document.getElementById('uploadArrow'),
    uploadSpinner: document.getElementById('uploadSpinner'),
    progressContainer: document.getElementById('progressContainer'),
    progressStatus: document.getElementById('progressStatus'),
    progressBarFill: document.getElementById('progressBarFill'),
    progressPercent: document.getElementById('progressPercent'),
    
    // Sidebar History
    historyList: document.getElementById('historyList'),
    historyCount: document.getElementById('historyCount'),
    
    // Dashboard Core Info
    nameInitials: document.getElementById('nameInitials'),
    resumeName: document.getElementById('resumeName'),
    resumeTrack: document.getElementById('resumeTrack'),
    analyzedDateText: document.getElementById('analyzedDateText'),
    deleteReportBtn: document.getElementById('deleteReportBtn'),
    
    // Tab controls
    tabButtons: document.querySelectorAll('.tab-btn'),
    tabPanels: document.querySelectorAll('.tab-panel'),
    
    // Tab 1: Overview
    scoreRingFill: document.getElementById('scoreRingFill'),
    resumeScore: document.getElementById('resumeScore'),
    scoreVerdict: document.getElementById('scoreVerdict'),
    detEmail: document.getElementById('detEmail'),
    detPhone: document.getElementById('detPhone'),
    detGithub: document.getElementById('detGithub'),
    detLinkedin: document.getElementById('detLinkedin'),
    resumeSummary: document.getElementById('resumeSummary'),
    detFilename: document.getElementById('detFilename'),
    detAnalyzedTime: document.getElementById('detAnalyzedTime'),
    
    // Tab 2: Skills
    skillsGrid: document.getElementById('skillsGrid'),
    trackTitleText: document.getElementById('trackTitleText'),
    trackCheckList: document.getElementById('trackCheckList'),
    
    // Tab 3: Strengths/Weaknesses
    strengthsList: document.getElementById('strengthsList'),
    weaknessesList: document.getElementById('weaknessesList'),
    
    // Tab 4: Roadmap
    roadmapTrackBadge: document.getElementById('roadmapTrackBadge'),
    roadmapTimeline: document.getElementById('roadmapTimeline'),
    
    // Tab 5: Interview
    interviewQuestionsGrid: document.getElementById('interviewQuestionsGrid'),
    
    // Toast
    toastContainer: document.getElementById('toastContainer')
};

// --- INITIALIZATION ---
document.addEventListener('DOMContentLoaded', () => {
    setupUploadZone();
    setupTabNavigation();
    loadHistory();
    setupDeleteHandler();
    setupScoreRing();
});

// --- SCORE RING SET UP ---
function setupScoreRing() {
    elements.scoreRingFill.style.strokeDasharray = `${scoreCircumference} ${scoreCircumference}`;
    elements.scoreRingFill.style.strokeDashoffset = scoreCircumference;
}

// --- TAB NAVIGATION SETUP ---
function setupTabNavigation() {
    elements.tabButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetTab = btn.getAttribute('data-tab');
            
            // Toggle buttons
            elements.tabButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            // Toggle panels
            elements.tabPanels.forEach(panel => {
                panel.classList.remove('active');
                if (panel.id === `panel-${targetTab}`) {
                    panel.classList.add('active');
                }
            });
        });
    });
}

// --- DRAG AND DROP UPLOAD ZONE SETUP ---
function setupUploadZone() {
    // Click behavior
    elements.uploadZone.addEventListener('click', () => elements.fileInput.click());
    
    // File input change
    elements.fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileUpload(e.target.files[0]);
        }
    });
    
    // Drag behaviors
    elements.uploadZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        elements.uploadZone.classList.add('dragover');
    });
    
    elements.uploadZone.addEventListener('dragleave', () => {
        elements.uploadZone.classList.remove('dragover');
    });
    
    elements.uploadZone.addEventListener('drop', (e) => {
        e.preventDefault();
        elements.uploadZone.classList.remove('dragover');
        
        if (e.dataTransfer.files.length > 0) {
            const file = e.dataTransfer.files[0];
            if (file.type === "application/pdf" || file.name.endsWith(".pdf")) {
                handleFileUpload(file);
            } else {
                showToast("Only PDF files are supported.", "error");
            }
        }
    });
}

// --- FILE UPLOAD HANDLER ---
function handleFileUpload(file) {
    // Show loaders
    elements.welcomeView.style.display = 'none';
    elements.dashboardView.style.display = 'none';
    elements.loaderView.style.display = 'flex';
    elements.analysisProgressText.textContent = "Uploading resume file...";
    
    // Upload Icon swap
    elements.uploadArrow.style.display = 'none';
    elements.uploadSpinner.style.display = 'block';
    
    // Prepare FormData
    const formData = new FormData();
    formData.append('file', file);
    
    // Progress UI
    elements.progressContainer.style.display = 'block';
    elements.progressBarFill.style.style = '0%';
    elements.progressPercent.textContent = '0%';
    elements.progressStatus.textContent = 'Uploading resume...';
    
    const xhr = new XMLHttpRequest();
    xhr.open('POST', '/api/upload', true);
    
    // Track upload progress
    xhr.upload.onprogress = (e) => {
        if (e.lengthComputable) {
            const percentComplete = Math.round((e.loaded / e.total) * 100);
            elements.progressBarFill.style.width = percentComplete + '%';
            elements.progressPercent.textContent = percentComplete + '%';
            if (percentComplete === 100) {
                elements.progressStatus.textContent = 'Parsing & analyzing content...';
                elements.analysisProgressText.textContent = "Analyzing document structure & scanning skills...";
            }
        }
    };
    
    xhr.onload = () => {
        // Reset upload elements
        elements.uploadArrow.style.display = 'block';
        elements.uploadSpinner.style.display = 'none';
        elements.progressContainer.style.display = 'none';
        elements.fileInput.value = ''; // clear input
        
        if (xhr.status === 200) {
            const result = JSON.parse(xhr.responseText);
            if (result.status === 'success') {
                showToast("Resume parsed and analyzed successfully!", "success");
                loadHistory(); // reload sidebar history list
                displayReport(result.data); // load into dashboard view
            } else {
                showToast(result.message || "Upload failed", "error");
                returnToWelcome();
            }
        } else {
            let errorMsg = "Error uploading document.";
            try {
                const res = JSON.parse(xhr.responseText);
                errorMsg = res.message || errorMsg;
            } catch (e) {}
            showToast(errorMsg, "error");
            returnToWelcome();
        }
    };
    
    xhr.onerror = () => {
        elements.uploadArrow.style.display = 'block';
        elements.uploadSpinner.style.display = 'none';
        elements.progressContainer.style.display = 'none';
        elements.fileInput.value = '';
        showToast("Network error during file upload.", "error");
        returnToWelcome();
    };
    
    xhr.send(formData);
}

function returnToWelcome() {
    elements.loaderView.style.display = 'none';
    elements.dashboardView.style.display = 'none';
    elements.welcomeView.style.display = 'block';
}

// --- HISTORY LOGIC ---
async function loadHistory() {
    try {
        const response = await fetch('/api/history');
        if (!response.ok) throw new Error('API Error');
        
        const result = await response.json();
        if (result.status === 'success') {
            renderHistoryList(result.data);
        }
    } catch (e) {
        console.error('Failed to load history list', e);
    }
}

function renderHistoryList(historyData) {
    elements.historyList.innerHTML = '';
    elements.historyCount.textContent = historyData.length;
    
    if (historyData.length === 0) {
        elements.historyList.innerHTML = `
            <div class="history-empty">
                <i class="fa-regular fa-folder-open"></i>
                <p>No past analyses saved</p>
            </div>
        `;
        return;
    }
    
    historyData.forEach(item => {
        const historyItem = document.createElement('div');
        historyItem.className = `history-item ${currentReportId === item.id ? 'active' : ''}`;
        historyItem.setAttribute('data-id', item.id);
        
        // Score badge class
        let scoreClass = 'score-low';
        if (item.score >= 80) scoreClass = 'score-high';
        else if (item.score >= 50) scoreClass = 'score-mid';
        
        // Formatted timestamp
        const timeAgo = formatTimeAgo(item.analyzed_at);
        
        historyItem.innerHTML = `
            <div class="hist-info">
                <div class="hist-name">${item.name}</div>
                <div class="hist-meta">${item.career_track} &bull; ${timeAgo}</div>
            </div>
            <div class="hist-score ${scoreClass}">${item.score}</div>
        `;
        
        historyItem.addEventListener('click', () => {
            loadReport(item.id);
        });
        
        elements.historyList.appendChild(historyItem);
    });
}

async function loadReport(reportId) {
    // Show Loader
    elements.welcomeView.style.display = 'none';
    elements.dashboardView.style.display = 'none';
    elements.loaderView.style.display = 'flex';
    elements.analysisProgressText.textContent = "Loading saved analysis report...";
    
    try {
        const response = await fetch(`/api/report/${reportId}`);
        if (!response.ok) throw new Error('Report fetch failed');
        
        const result = await response.json();
        if (result.status === 'success') {
            displayReport(result.data);
        } else {
            showToast(result.message || "Failed to load report", "error");
            returnToWelcome();
        }
    } catch (e) {
        showToast("Error retrieving saved report.", "error");
        returnToWelcome();
    }
}

// --- REPORT PRESENTATION LOGIC ---
function displayReport(report) {
    currentReportId = report.id;
    
    // Highlight sidebar item active status
    document.querySelectorAll('.history-item').forEach(item => {
        item.classList.remove('active');
        if (item.getAttribute('data-id') === report.id) {
            item.classList.add('active');
        }
    });
    
    // Hide Loaders / Show Dashboard
    elements.loaderView.style.display = 'none';
    elements.welcomeView.style.display = 'none';
    elements.dashboardView.style.display = 'block';
    
    // Reset Navigation to Overview tab
    elements.tabButtons.forEach(btn => btn.classList.remove('active'));
    document.querySelector('.tab-btn[data-tab="overview"]').classList.add('active');
    
    elements.tabPanels.forEach(p => p.classList.remove('active'));
    document.getElementById('panel-overview').classList.add('active');
    
    // 1. Canditate Profile Info
    elements.resumeName.textContent = report.personal_info.name || "Candidate";
    
    // Avatar Initials
    if (report.personal_info.name) {
        const words = report.personal_info.name.split(' ');
        const initials = words.map(w => w[0]).join('').substring(0, 2).toUpperCase();
        elements.nameInitials.textContent = initials;
    } else {
        elements.nameInitials.textContent = "C";
    }
    
    elements.resumeTrack.textContent = report.career_track;
    
    const analyzedTimeStr = new Date(report.analyzed_at).toLocaleString();
    elements.analyzedDateText.textContent = `Analyzed: ${formatTimeAgo(report.analyzed_at)}`;
    
    // 2. Overview Panel Elements
    elements.resumeScore.textContent = report.score;
    elements.detFilename.textContent = report.filename;
    elements.detAnalyzedTime.textContent = analyzedTimeStr;
    elements.resumeSummary.textContent = report.summary;
    
    // Circular gauge animation
    const offset = scoreCircumference - (report.score / 100) * scoreCircumference;
    elements.scoreRingFill.style.strokeDashoffset = offset;
    
    // Ring Color change
    if (report.score >= 80) {
        elements.scoreRingFill.style.stroke = "var(--color-success)";
        elements.scoreVerdict.textContent = "Strong Resume Profile";
        elements.scoreVerdict.className = "score-verdict status-present";
    } else if (report.score >= 50) {
        elements.scoreRingFill.style.stroke = "var(--color-warning)";
        elements.scoreVerdict.textContent = "Needs Improvement";
        elements.scoreVerdict.className = "score-verdict status-missing";
    } else {
        elements.scoreRingFill.style.stroke = "var(--color-danger)";
        elements.scoreVerdict.textContent = "Critical Gaps Detected";
        elements.scoreVerdict.className = "score-verdict";
        elements.scoreVerdict.style.color = "var(--color-danger)";
    }
    
    // Contact Info Checks
    elements.detEmail.textContent = report.personal_info.email || "Not detected";
    elements.detEmail.style.color = report.personal_info.email ? "var(--text-secondary)" : "var(--text-muted)";
    
    elements.detPhone.textContent = report.personal_info.phone || "Not detected";
    elements.detPhone.style.color = report.personal_info.phone ? "var(--text-secondary)" : "var(--text-muted)";
    
    // GitHub
    if (report.personal_info.github) {
        elements.detGithub.textContent = cleanUrlText(report.personal_info.github);
        elements.detGithub.href = formatLinkUrl(report.personal_info.github);
        elements.detGithub.parentElement.style.display = "block";
    } else {
        elements.detGithub.textContent = "Not detected";
        elements.detGithub.removeAttribute("href");
        elements.detGithub.style.color = "var(--text-muted)";
    }
    
    // LinkedIn
    if (report.personal_info.linkedin) {
        elements.detLinkedin.textContent = cleanUrlText(report.personal_info.linkedin);
        elements.detLinkedin.href = formatLinkUrl(report.personal_info.linkedin);
        elements.detLinkedin.parentElement.style.display = "block";
    } else {
        elements.detLinkedin.textContent = "Not detected";
        elements.detLinkedin.removeAttribute("href");
        elements.detLinkedin.style.color = "var(--text-muted)";
    }
    
    // 3. Skill Radar Panel
    elements.skillsGrid.innerHTML = '';
    const classMappings = {
        "Programming Languages": "tag-lang",
        "Databases": "tag-db",
        "Web Development": "tag-web",
        "Data Analytics": "tag-data",
        "Machine Learning": "tag-ml",
        "Tools": "tag-tool"
    };
    
    Object.keys(report.skills).forEach(category => {
        const skillsList = report.skills[category];
        const catBox = document.createElement('div');
        catBox.className = 'skill-category-box';
        
        let tagsHtml = '';
        if (skillsList.length > 0) {
            tagsHtml = `<div class="skills-tags-wrap">`;
            skillsList.forEach(s => {
                const tagClass = classMappings[category] || '';
                tagsHtml += `<span class="tag ${tagClass}">${s}</span>`;
            });
            tagsHtml += `</div>`;
        } else {
            tagsHtml = `<span class="skills-empty-text">No ${category.toLowerCase()} identified</span>`;
        }
        
        catBox.innerHTML = `
            <h4>${category}</h4>
            ${tagsHtml}
        `;
        elements.skillsGrid.appendChild(catBox);
    });
    
    // Core Track Skills Check List
    elements.trackTitleText.textContent = report.career_track;
    elements.trackCheckList.innerHTML = '';
    
    const trackSkills = {
        "Machine Learning Engineer": ["Python", "PyTorch", "TensorFlow", "Scikit-learn", "Docker", "Git", "SQL"],
        "Web Developer / Fullstack Engineer": ["JavaScript", "HTML", "CSS", "React", "Node.js", "SQL", "Git"],
        "Data Analyst / Scientist": ["Python", "R", "SQL", "Pandas", "NumPy", "Tableau", "Excel"],
        "Software Engineer": ["Java", "Python", "C++", "C#", "Git", "SQL", "Docker"]
    };
    
    const requiredSkills = trackSkills[report.career_track] || ["Python", "SQL", "Git"];
    // Flatten detected skills
    const detectedFlat = [];
    Object.values(report.skills).forEach(subList => {
        subList.forEach(s => detectedFlat.push(s.toLowerCase()));
    });
    
    requiredSkills.forEach(reqSkill => {
        const isPresent = detectedFlat.includes(reqSkill.toLowerCase());
        const checkItem = document.createElement('div');
        checkItem.className = 'track-check-item';
        
        let statusHtml = '';
        if (isPresent) {
            statusHtml = `<span class="track-check-status status-present"><i class="fa-solid fa-circle-check"></i> Found</span>`;
        } else {
            statusHtml = `<span class="track-check-status status-missing"><i class="fa-solid fa-circle-exclamation"></i> Missing</span>`;
        }
        
        checkItem.innerHTML = `
            <span class="track-check-skill">${reqSkill}</span>
            ${statusHtml}
        `;
        elements.trackCheckList.appendChild(checkItem);
    });
    
    // 4. Strengths & Weaknesses Panel
    elements.strengthsList.innerHTML = '';
    report.strengths.forEach(s => {
        const li = document.createElement('li');
        li.innerHTML = `<i class="fa-solid fa-circle-check"></i> <span>${s}</span>`;
        elements.strengthsList.appendChild(li);
    });
    
    elements.weaknessesList.innerHTML = '';
    if (report.weaknesses.length > 0) {
        report.weaknesses.forEach(w => {
            const li = document.createElement('li');
            li.innerHTML = `<i class="fa-solid fa-circle-exclamation"></i> <span>${w}</span>`;
            elements.weaknessesList.appendChild(li);
        });
    } else {
        elements.weaknessesList.innerHTML = `
            <li style="border-style: dashed; justify-content: center; color: var(--text-muted); font-style: italic;">
                No significant weaknesses detected. Excellent job!
            </li>
        `;
    }
    
    // 5. Roadmap Panel
    elements.roadmapTrackBadge.textContent = report.career_track;
    elements.roadmapTimeline.innerHTML = '';
    
    const dotColors = ["var(--color-primary)", "var(--color-success)", "var(--color-purple)"];
    
    report.roadmap.forEach((step, idx) => {
        const stepCard = document.createElement('div');
        stepCard.className = 'roadmap-phase-card';
        
        const dotColor = dotColors[idx % dotColors.length];
        stepCard.style.setProperty('--dot-color', dotColor);
        
        stepCard.innerHTML = `
            <h4>${step.phase}</h4>
            <p class="roadmap-action">${step.action}</p>
            <div class="roadmap-resources">
                <i class="fa-solid fa-graduation-cap"></i> <strong>Resources:</strong> ${step.resources}
            </div>
        `;
        elements.roadmapTimeline.appendChild(stepCard);
    });
    
    // 6. Interview Preparation Panel
    elements.interviewQuestionsGrid.innerHTML = '';
    report.interview_questions.forEach((qItem, idx) => {
        const qCard = document.createElement('div');
        qCard.className = 'question-card';
        
        qCard.innerHTML = `
            <div class="question-header">
                <span class="question-type-badge">${qItem.type}</span>
                <span style="font-size: 0.75rem; color: var(--text-muted);">Question ${idx + 1}</span>
            </div>
            <h4>${qItem.question}</h4>
            <button class="reveal-tip-btn" data-target="tip-${idx}">
                <i class="fa-solid fa-chevron-down"></i>
                <span>Reveal Prep Tip</span>
            </button>
            <div class="prep-tip-box" id="tip-${idx}">
                <strong>Preparation Strategy:</strong> ${qItem.tip}
            </div>
        `;
        
        const toggleBtn = qCard.querySelector('.reveal-tip-btn');
        const tipBox = qCard.querySelector('.prep-tip-box');
        
        toggleBtn.addEventListener('click', () => {
            const isVisible = tipBox.style.display === 'block';
            tipBox.style.display = isVisible ? 'none' : 'block';
            toggleBtn.classList.toggle('active', !isVisible);
            toggleBtn.querySelector('span').textContent = isVisible ? 'Reveal Prep Tip' : 'Hide Prep Tip';
        });
        
        elements.interviewQuestionsGrid.appendChild(qCard);
    });
}

// --- DELETE REPORT HANDLER ---
function setupDeleteHandler() {
    elements.deleteReportBtn.addEventListener('click', async () => {
        if (!currentReportId) return;
        
        if (confirm("Are you sure you want to delete this resume analysis report? This action cannot be undone.")) {
            try {
                const response = await fetch(`/api/report/${currentReportId}`, {
                    method: 'DELETE'
                });
                
                if (response.ok) {
                    const result = await response.json();
                    if (result.status === 'success') {
                        showToast("Report deleted successfully.", "success");
                        currentReportId = null;
                        loadHistory();
                        returnToWelcome();
                    } else {
                        showToast(result.message || "Failed to delete report", "error");
                    }
                } else {
                    showToast("Error connecting to server.", "error");
                }
            } catch (e) {
                showToast("Failed to delete report.", "error");
            }
        }
    });
}

// --- HELPER FUNCTIONS ---
function formatTimeAgo(dateStr) {
    const date = new Date(dateStr);
    const now = new Date();
    const diffMs = now - date;
    const diffSec = Math.floor(diffMs / 1000);
    const diffMin = Math.floor(diffSec / 60);
    const diffHrs = Math.floor(diffMin / 60);
    const diffDays = Math.floor(diffHrs / 24);
    
    if (diffSec < 60) return "Just now";
    if (diffMin < 60) return `${diffMin}m ago`;
    if (diffHrs < 24) return `${diffHrs}h ago`;
    return `${diffDays}d ago`;
}

function cleanUrlText(url) {
    return url.replace(/^(https?:\/\/)?(www\.)?/, '').replace(/\/$/, '');
}

function formatLinkUrl(url) {
    if (!/^https?:\/\//i.test(url)) {
        return 'https://' + url;
    }
    return url;
}

// --- TOAST UTILITIES ---
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = 'toast';
    
    let iconClass = 'fa-info-circle info';
    if (type === 'success') iconClass = 'fa-circle-check success';
    if (type === 'error') iconClass = 'fa-circle-exclamation error';
    
    toast.innerHTML = `
        <i class="fa-solid ${iconClass} toast-icon"></i>
        <div class="toast-message">${message}</div>
    `;
    
    elements.toastContainer.appendChild(toast);
    
    // Slide-in reflow
    setTimeout(() => toast.classList.add('show'), 10);
    
    // Autoclose after 3s
    setTimeout(() => {
        toast.classList.remove('show');
        toast.addEventListener('transitionend', () => toast.remove());
    }, 3000);
}
