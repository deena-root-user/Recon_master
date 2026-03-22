document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('scan-form');
    const startBtn = document.getElementById('start-btn');
    const statusDisplay = document.getElementById('status-display');
    const statusText = document.getElementById('status-text');
    const resultsWrapper = document.getElementById('results-wrapper');
    const tabsContainer = document.getElementById('tabs');
    const currentFileName = document.getElementById('current-file-name');
    const currentFileStats = document.getElementById('current-file-stats');
    const fileContent = document.getElementById('file-content');
    const artifactCount = document.getElementById('artifact-count');
    const downloadBtn = document.getElementById('download-btn');

    let pollInterval;

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const domain = document.getElementById('domain').value;
        const threads = document.getElementById('threads').value;
        const maxPages = document.getElementById('max-pages').value;

        // UI Updates
        startBtn.disabled = true;
        startBtn.innerHTML = 'Scanning...';
        statusDisplay.classList.remove('hidden');
        resultsWrapper.classList.add('hidden');
        tabsContainer.innerHTML = '';
        fileContent.innerHTML = 'No content...';

        // Ensure infinite scroll animation is shown
        document.querySelector('.spinner').style.display = 'block';
        document.querySelector('.infinite-scroll').style.display = 'block';

        try {
            const res = await fetch('/api/scan', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ domain, threads, max_pages: maxPages })
            });
            const data = await res.json();

            if (data.status === 'success') {
                pollProgress();
            } else {
                alert(data.message);
                resetUI();
            }
        } catch (err) {
            console.error(err);
            resetUI();
        }
    });

    function pollProgress() {
        pollInterval = setInterval(async () => {
            try {
                const res = await fetch('/api/status');
                const data = await res.json();

                statusText.innerText = data.progress;

                if (!data.is_running && data.results_ready) {
                    clearInterval(pollInterval);
                    statusText.innerText = "Scan Complete! Results Loaded.";
                    document.querySelector('.spinner').style.display = 'none';
                    document.querySelector('.infinite-scroll').style.display = 'none';
                    resetUI();
                    loadResults();
                } else if (!data.is_running && data.progress.startsWith("Error")) {
                    clearInterval(pollInterval);
                    document.querySelector('.spinner').style.display = 'none';
                    document.querySelector('.infinite-scroll').style.display = 'none';
                    resetUI();
                }
            } catch (err) {
                console.error(err);
            }
        }, 1500);
    }

    function resetUI() {
        startBtn.disabled = false;
        startBtn.innerHTML = 'Start Reconnaissance <span class="glow"></span>';
    }

    async function loadResults() {
        try {
            const res = await fetch('/api/results');
            const data = await res.json();

            const numFiles = Object.keys(data.files).length;
            if (numFiles > 0) {
                resultsWrapper.classList.remove('hidden');
                artifactCount.innerText = numFiles;
                renderTabs(data.files);
            } else {
                statusText.innerText += " (No artifacts generated)";
            }
        } catch (err) {
            console.error(err);
        }
    }

    function renderTabs(files) {
        let firstFile = null;

        for (const [filename, lines] of Object.entries(files)) {
            if (!firstFile) firstFile = filename;

            const btn = document.createElement('button');
            btn.className = 'tab-btn';
            btn.innerHTML = `
                ${filename}
                <span class="tab-count">${lines.length}</span>
            `;

            btn.addEventListener('click', () => {
                document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');

                currentFileName.innerText = filename;
                currentFileStats.innerText = `${lines.length} lines`;

                // Show download
                downloadBtn.classList.remove('hidden');
                downloadBtn.onclick = () => {
                    window.location.href = `/api/download/${filename}`;
                };

                // Process output so each URL is on a new line beautifully avoiding overflow bugs
                fileContent.innerHTML = lines.map(l => l.replace(/</g, "&lt;").replace(/>/g, "&gt;")).join('\n');
            });

            tabsContainer.appendChild(btn);
        }

        // Auto-click first tab
        if (firstFile) {
            tabsContainer.firstChild.click();
        }
    }
});
