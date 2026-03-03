import { signInWithEmailAndPassword, createUserWithEmailAndPassword, onAuthStateChanged, signOut } from "https://www.gstatic.com/firebasejs/10.9.0/firebase-auth.js";

document.addEventListener('DOMContentLoaded', () => {
    // 1. Setup Navbar based on auth state
    const navLinks = document.getElementById('nav-links');
    
    if (navLinks) {
        onAuthStateChanged(window.firebaseAuth, (user) => {
            if (user) {
                navLinks.innerHTML = `
                    <a href="/dashboard">Dashboard</a>
                    <a href="#" id="logoutBtn" class="nav-btn">Logout</a>
                `;
                
                document.getElementById('logoutBtn').addEventListener('click', async (e) => {
                    e.preventDefault();
                    await signOut(window.firebaseAuth);
                    setCookie('token', '', -1); // Clear session token fallback
                    window.location.href = '/auth/login';
                });
            } else {
                navLinks.innerHTML = `
                    <a href="/auth/login" class="nav-btn">Login</a>
                    <a href="/auth/register" class="nav-btn" style="background:var(--primary); color:#fff; border:none;">Sign Up</a>
                `;
                if(window.location.pathname === '/dashboard') {
                    window.location.href = '/auth/login';
                }
            }
        });
    }

    // 2. Auth Forms
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const username = document.getElementById('username').value;
            const password = document.getElementById('password').value;
            const alertBox = document.getElementById('alert-box');
            
            try {
                const userCredential = await signInWithEmailAndPassword(window.firebaseAuth, username, password);
                const user = userCredential.user;
                
                // Exchange Firebase auth for Backend JWT Session
                const res = await fetch('/auth/firebase-login', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({email: user.email})
                });
                const data = await res.json();
                
                if (res.ok) {
                    setCookie('token', data.token, 1);
                    window.location.href = '/dashboard';
                } else {
                    alertBox.innerHTML = `<div class="alert alert-error">Backend auth failed: ${data.message}</div>`;
                }
            } catch (err) {
                alertBox.innerHTML = `<div class="alert alert-error">${err.message}</div>`;
            }
        });
    }

    const registerForm = document.getElementById('registerForm');
    if (registerForm) {
        registerForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const username = document.getElementById('username').value;
            const email = document.getElementById('email').value;
            const password = document.getElementById('password').value;
            const alertBox = document.getElementById('alert-box');
            
            try {
                // Since user requested 'username', Firebase primarily uses Email/Password. 
                // We will treat username input as email if it has @, otherwise append a dummy domain (or they should just use email for username field)
                const loginEmail = email || (username.includes('@') ? username : `${username}@nexscreener.com`);
                
                const userCredential = await createUserWithEmailAndPassword(window.firebaseAuth, loginEmail, password);
                const user = userCredential.user;
                
                // Also create the user in the backend DB for relationship mapping
                const res = await fetch('/auth/firebase-login', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({email: user.email})
                });
                
                if (res.ok) {
                    const data = await res.json();
                    setCookie('token', data.token, 1);
                    window.location.href = '/dashboard';
                } else {
                    window.location.href = '/auth/login';
                }
            } catch (err) {
                alertBox.innerHTML = `<div class="alert alert-error">${err.message}</div>`;
            }
        });
    }

    // 3. Dashboard Functionality
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');
    const fileNameDisplay = document.getElementById('fileNameDisplay');
    const analyzeBtn = document.getElementById('analyzeBtn');
    let selectedFile = null;

    if (dropZone) {
        // Auth state listener handles redirect for dashboard now

        dropZone.addEventListener('click', () => fileInput.click());
        
        dropZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            dropZone.classList.add('dragover');
        });
        
        dropZone.addEventListener('dragleave', () => {
            dropZone.classList.remove('dragover');
        });
        
        dropZone.addEventListener('drop', (e) => {
            e.preventDefault();
            dropZone.classList.remove('dragover');
            if (e.dataTransfer.files.length) {
                selectedFile = e.dataTransfer.files[0];
                fileNameDisplay.textContent = selectedFile.name;
            }
        });

        fileInput.addEventListener('change', (e) => {
            if (e.target.files.length) {
                selectedFile = e.target.files[0];
                fileNameDisplay.textContent = selectedFile.name;
            }
        });

        loadHistory();
        loadSavedJobs();

        const savedJobsSelect = document.getElementById('savedJobs');
        if (savedJobsSelect) {
            savedJobsSelect.addEventListener('change', (e) => {
                const selectedOption = e.target.options[e.target.selectedIndex];
                const jobTitleInput = document.getElementById('jobTitle');
                const jobDescInput = document.getElementById('jobDesc');
                
                if (e.target.value) {
                    jobTitleInput.value = selectedOption.text;
                    jobDescInput.value = e.target.value;
                } else {
                    jobTitleInput.value = '';
                    jobDescInput.value = '';
                }
            });
        }
    }

    if (analyzeBtn) {
        analyzeBtn.addEventListener('click', async () => {
            if (!selectedFile) {
                alert("Please select a resume file first.");
                return;
            }
            
            const jobTitle = document.getElementById('jobTitle').value;
            const jobDesc = document.getElementById('jobDesc').value;
            
            const formData = new FormData();
            formData.append('resume', selectedFile);
            formData.append('job_title', jobTitle);
            formData.append('job_description', jobDesc);

            const loader = document.getElementById('loader');
            loader.style.display = 'block';
            analyzeBtn.disabled = true;

            const token = getCookie('token');

            try {
                const res = await fetch('/api/upload', {
                    method: 'POST',
                    headers: { 'Authorization': `Bearer ${token}` },
                    body: formData
                });
                const data = await res.json();
                
                if (res.ok) {
                    window.location.href = `/results/${data.resume_id}`;
                } else {
                    alert("Error: " + data.message);
                }
            } catch (err) {
                alert("Upload failed.");
            } finally {
                loader.style.display = 'none';
                analyzeBtn.disabled = false;
            }
        });
    }

    // 4. Load Results
    if (window.RESUME_ID) {
        loadResults(window.RESUME_ID);
    }
});

function setCookie(name, value, days) {
    let expires = "";
    if (days) {
        let date = new Date();
        date.setTime(date.getTime() + (days*24*60*60*1000));
        expires = "; expires=" + date.toUTCString();
    }
    document.cookie = name + "=" + (value || "")  + expires + "; path=/";
}

function getCookie(name) {
    let nameEQ = name + "=";
    let ca = document.cookie.split(';');
    for(let i=0;i < ca.length;i++) {
        let c = ca[i];
        while (c.charAt(0)==' ') c = c.substring(1,c.length);
        if (c.indexOf(nameEQ) == 0) return c.substring(nameEQ.length,c.length);
    }
    return null;
}

async function loadHistory() {
    const token = getCookie('token');
    if (!token) return;
    try {
        const res = await fetch('/api/history', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        if (res.ok) {
            const data = await res.json();
            const tbody = document.getElementById('historyBody');
            tbody.innerHTML = '';
            
            if(data.length === 0) {
                tbody.innerHTML = '<tr><td colspan="5" style="text-align:center; color:var(--text-muted);">No recent scans found.</td></tr>';
                return;
            }
            
            data.forEach(item => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${item.upload_date}</td>
                    <td>${item.filename}</td>
                    <td>${item.job_title}</td>
                    <td><span class="score-badge">${item.ats_score}%</span></td>
                    <td><a href="/results/${item.id}" class="action-link">View Analysis</a></td>
                `;
                tbody.appendChild(tr);
            });
        }
    } catch(err) {
        console.error(err);
    }
}

async function loadSavedJobs() {
    const token = getCookie('token');
    if (!token) return;
    try {
        const res = await fetch('/api/job-descriptions', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        if (res.ok) {
            const data = await res.json();
            const select = document.getElementById('savedJobs');
            if(!select || data.length === 0) return;
            
            data.forEach(job => {
                const opt = document.createElement('option');
                opt.value = job.description; // We store the full description text in the value
                opt.text = job.title;        // We display the title
                select.appendChild(opt);
            });
        }
    } catch(err) {
        console.error("Failed to load saved jobs:", err);
    }
}

async function loadResults(resumeId) {
    const token = getCookie('token');
    if (!token) return;
    try {
        const res = await fetch(`/api/results/${resumeId}`, {
             headers: { 'Authorization': `Bearer ${token}` }
        });
        if (res.ok) {
            const data = await res.json();
            document.getElementById('resumeFilename').textContent = data.filename;
            document.getElementById('scoreText').innerHTML = `${data.ats_score}<span>%</span>`;
            document.getElementById('matchPercentage').textContent = `${data.match_percentage}% Skills Match`;
            
            if(data.ats_score >= 80) document.getElementById('scoreFeedback').textContent = "Excellent match! Highly optimized.";
            else if(data.ats_score >= 50) document.getElementById('scoreFeedback').textContent = "Good match, but room for improvement.";
            else document.getElementById('scoreFeedback').textContent = "Low match. Needs significant tailoring.";

            // Render Chart
            renderChart(data.ats_score);

            // Render Skills
            renderSkills('extractedSkillsList', data.skills_extracted, 'found');
            renderSkills('missingSkillsList', data.missing_skills, 'missing');

            // Render Suggestions
            const ul = document.getElementById('suggestionsList');
            data.improvement_suggestions.forEach(sug => {
                const li = document.createElement('li');
                li.textContent = sug;
                ul.appendChild(li);
            });
        }
    } catch(err) {
         console.error(err);
    }
}

function renderSkills(elementId, skills, className) {
    const container = document.getElementById(elementId);
    if (!skills || skills.length === 0) {
        container.innerHTML = `<span style="color:var(--text-muted); font-size: 0.9rem;">None found.</span>`;
        return;
    }
    skills.forEach(skill => {
        const span = document.createElement('span');
        span.className = `skill-tag ${className}`;
        span.textContent = skill;
        container.appendChild(span);
    });
}

function renderChart(score) {
    const ctx = document.getElementById('scoreChart').getContext('2d');
    let color = '#ef4444'; // red
    if (score >= 80) color = '#10b981'; // green
    else if (score >= 50) color = '#f59e0b'; // yellow

    new Chart(ctx, {
        type: 'doughnut',
        data: {
            datasets: [{
                data: [score, 100 - score],
                backgroundColor: [color, 'rgba(255, 255, 255, 0.1)'],
                borderWidth: 0,
                cutout: '80%'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: { animateRotate: true, animateScale: false },
            plugins: {
                tooltip: { enabled: false }
            }
        }
    });
}
