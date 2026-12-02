/* ==========================================================================
   AgroVision AI — Tomato Diagnostic Controller & Leaf Quality Gatekeeper
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
    // Elements on Diagnostic Page
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const browseBtn = document.getElementById('browse-btn');
    const dropPrompt = document.getElementById('drop-prompt');
    const previewContainer = document.getElementById('preview-container');
    const imagePreview = document.getElementById('image-preview');
    const previewFilename = document.getElementById('preview-filename');
    const btnRemove = document.getElementById('btn-remove');
    const btnAnalyze = document.getElementById('btn-analyze');
    const loadingSpinner = document.getElementById('loading-spinner');
    const sampleCards = document.querySelectorAll('.sample-card');

    // Result container states
    const placeholderState = document.getElementById('placeholder-state');
    const analyzingState = document.getElementById('analyzing-state');
    const invalidState = document.getElementById('invalid-state');
    const invalidMsg = document.getElementById('invalid-msg');
    const btnTryAgain = document.getElementById('btn-try-again');
    const resultsContent = document.getElementById('results-content');
    const btnResetAnalysis = document.getElementById('btn-reset-analysis');

    // Result data fields
    const conditionBadge = document.getElementById('condition-badge');
    const resultCondition = document.getElementById('result-condition');
    const resultConfidence = document.getElementById('result-confidence');
    const resultSeverity = document.getElementById('result-severity');
    const confidenceBarFill = document.getElementById('confidence-bar-fill');
    const resultScientificName = document.getElementById('result-scientific-name');
    const resultCommonName = document.getElementById('result-common-name');

    // Probability distribution bars (6 classes)
    const distBacterial = document.getElementById('dist-bacterial');
    const distBacterialPct = document.getElementById('dist-bacterial-pct');
    const distEarly = document.getElementById('dist-early');
    const distEarlyPct = document.getElementById('dist-early-pct');
    const distLate = document.getElementById('dist-late');
    const distLatePct = document.getElementById('dist-late-pct');
    const distSeptoria = document.getElementById('dist-septoria');
    const distSeptoriaPct = document.getElementById('dist-septoria-pct');
    const distYlcv = document.getElementById('dist-ylcv');
    const distYlcvPct = document.getElementById('dist-ylcv-pct');
    const distHealthy = document.getElementById('dist-healthy');
    const distHealthyPct = document.getElementById('dist-healthy-pct');

    const symptomsList = document.getElementById('symptoms-list');
    const guidanceList = document.getElementById('guidance-list');

    // Stat counter elements
    const statTotal = document.getElementById('stat-total');
    const statHealthy = document.getElementById('stat-healthy');
    const statBacterial = document.getElementById('stat-bacterial');
    const statEarly = document.getElementById('stat-early');
    const statLate = document.getElementById('stat-late');
    const statSeptoria = document.getElementById('stat-septoria');
    const statYlcv = document.getElementById('stat-ylcv');

    let currentFile = null;
    let selectedSampleName = null;

    // --------------------------------------------------------------------------
    // File Selection & Drag-and-Drop Handling
    // --------------------------------------------------------------------------
    if (browseBtn && fileInput) {
        browseBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            fileInput.click();
        });
    }

    if (dropZone && fileInput) {
        dropZone.addEventListener('click', () => {
            if (!currentFile && !selectedSampleName) {
                fileInput.click();
            }
        });

        ['dragenter', 'dragover'].forEach(eventName => {
            dropZone.addEventListener(eventName, (e) => {
                e.preventDefault();
                e.stopPropagation();
                dropZone.classList.add('dragover');
            });
        });

        ['dragleave', 'drop'].forEach(eventName => {
            dropZone.addEventListener(eventName, (e) => {
                e.preventDefault();
                e.stopPropagation();
                dropZone.classList.remove('dragover');
            });
        });

        dropZone.addEventListener('drop', (e) => {
            const dt = e.dataTransfer;
            const files = dt.files;
            if (files && files.length > 0) {
                handleSelectedFile(files[0]);
            }
        });

        fileInput.addEventListener('change', () => {
            if (fileInput.files && fileInput.files.length > 0) {
                handleSelectedFile(fileInput.files[0]);
            }
        });
    }

    function handleSelectedFile(file) {
        if (!file.type.startsWith('image/')) {
            alert('Please select a valid image file (JPEG, PNG, or WebP).');
            return;
        }

        currentFile = file;
        selectedSampleName = null;
        clearSampleSelection();

        const reader = new FileReader();
        reader.onload = (e) => {
            showPreview(e.target.result, file.name);
        };
        reader.readAsDataURL(file);
    }

    function showPreview(src, filename) {
        imagePreview.src = src;
        previewFilename.textContent = filename;
        if (dropPrompt) dropPrompt.classList.add('hidden');
        if (previewContainer) previewContainer.classList.remove('hidden');
        if (btnAnalyze) btnAnalyze.disabled = false;
        
        // Hide invalid state when user selects a new image
        if (invalidState) invalidState.classList.add('hidden');
    }

    function resetUploadState() {
        currentFile = null;
        selectedSampleName = null;
        if (fileInput) fileInput.value = '';
        if (dropPrompt) dropPrompt.classList.remove('hidden');
        if (previewContainer) previewContainer.classList.add('hidden');
        if (imagePreview) imagePreview.src = '';
        if (btnAnalyze) btnAnalyze.disabled = true;
        clearSampleSelection();
    }

    if (btnRemove) {
        btnRemove.addEventListener('click', (e) => {
            e.stopPropagation();
            resetUploadState();
        });
    }

    // --------------------------------------------------------------------------
    // Sample Image Quick Selection
    // --------------------------------------------------------------------------
    sampleCards.forEach(card => {
        card.addEventListener('click', () => {
            const sampleName = card.getAttribute('data-sample');
            const sampleImg = card.querySelector('img');

            clearSampleSelection();
            card.classList.add('active');

            selectedSampleName = sampleName;
            currentFile = null;
            if (fileInput) fileInput.value = '';

            const label = card.querySelector('.sample-name').textContent;
            showPreview(sampleImg.src, `Sample: ${label}`);
        });
    });

    function clearSampleSelection() {
        sampleCards.forEach(c => c.classList.remove('active'));
    }

    // --------------------------------------------------------------------------
    // Inference Prediction Call (AJAX)
    // --------------------------------------------------------------------------
    if (btnAnalyze) {
        btnAnalyze.addEventListener('click', async () => {
            if (!currentFile && !selectedSampleName) return;

            const formData = new FormData();
            if (selectedSampleName) {
                formData.append('sample_name', selectedSampleName);
            } else if (currentFile) {
                formData.append('image', currentFile);
            }

            // UI: Entering Loading State
            btnAnalyze.disabled = true;
            if (loadingSpinner) loadingSpinner.classList.remove('hidden');
            if (placeholderState) placeholderState.classList.add('hidden');
            if (resultsContent) resultsContent.classList.add('hidden');
            if (invalidState) invalidState.classList.add('hidden');
            if (analyzingState) analyzingState.classList.remove('hidden');

            try {
                const response = await fetch('/predict', {
                    method: 'POST',
                    body: formData
                });

                const data = await response.json();

                // Case 1: Quality Gatekeeper rejected wrong/non-leaf photo
                if (data.is_valid_leaf === false || (!response.ok && data.is_valid_leaf === false)) {
                    renderInvalidPhoto(data.error || 'Please upload a valid tomato leaf photo.', data.details);
                    return;
                }

                if (!response.ok || !data.success) {
                    throw new Error(data.error || 'Diagnostic server error');
                }

                // Case 2: Valid Tomato Leaf -> Render Results
                renderResults(data);
                updateStatCounters(data.condition);

            } catch (err) {
                console.error('Prediction failed:', err);
                alert(`Analysis failed: ${err.message}`);
                if (analyzingState) analyzingState.classList.add('hidden');
                if (placeholderState) placeholderState.classList.remove('hidden');
            } finally {
                btnAnalyze.disabled = false;
                if (loadingSpinner) loadingSpinner.classList.add('hidden');
            }
        });
    }

    // --------------------------------------------------------------------------
    // Render Non-Leaf / Invalid Photo Warning
    // --------------------------------------------------------------------------
    function renderInvalidPhoto(errorMessage, details) {
        if (analyzingState) analyzingState.classList.add('hidden');
        if (resultsContent) resultsContent.classList.add('hidden');
        if (placeholderState) placeholderState.classList.add('hidden');
        if (invalidState) {
            invalidState.classList.remove('hidden');
            if (invalidMsg) {
                invalidMsg.textContent = `${errorMessage} ${details ? '(' + details + ')' : ''}`;
            }
        }
    }

    if (btnTryAgain) {
        btnTryAgain.addEventListener('click', () => {
            resetUploadState();
            if (invalidState) invalidState.classList.add('hidden');
            if (placeholderState) placeholderState.classList.remove('hidden');
        });
    }

    // --------------------------------------------------------------------------
    // Render Valid Diagnostic Results on UI
    // --------------------------------------------------------------------------
    function renderResults(data) {
        if (analyzingState) analyzingState.classList.add('hidden');
        if (invalidState) invalidState.classList.add('hidden');
        if (resultsContent) resultsContent.classList.remove('hidden');

        const condition = data.condition;
        const confidence = data.confidence;
        const probs = data.probabilities || {};
        const guidance = data.guidance || {};

        // 1. Condition Badge & Severity
        resultCondition.textContent = condition;
        conditionBadge.className = 'condition-badge';

        if (condition === 'Healthy') {
            conditionBadge.classList.add('healthy');
            resultSeverity.textContent = 'Zero Risk (Healthy)';
            resultSeverity.style.background = '#dcfce7';
            resultSeverity.style.color = '#15803d';
        } else if (condition === 'Bacterial Spot') {
            conditionBadge.classList.add('bacterial');
            resultSeverity.textContent = 'High Threat (Bacterial)';
            resultSeverity.style.background = '#ede9fe';
            resultSeverity.style.color = '#6d28d9';
        } else if (condition === 'Early Blight') {
            conditionBadge.classList.add('early');
            resultSeverity.textContent = 'Moderate Threat';
            resultSeverity.style.background = '#fef3c7';
            resultSeverity.style.color = '#b45309';
        } else if (condition === 'Late Blight') {
            conditionBadge.classList.add('late');
            resultSeverity.textContent = 'Emergency Threat';
            resultSeverity.style.background = '#fee2e2';
            resultSeverity.style.color = '#b91c1c';
        } else if (condition === 'Septoria Leaf Spot') {
            conditionBadge.classList.add('septoria');
            resultSeverity.textContent = 'Foliar Defoliation Threat';
            resultSeverity.style.background = '#ffedd5';
            resultSeverity.style.color = '#c2410c';
        } else if (condition === 'Yellow Leaf Curl Virus') {
            conditionBadge.classList.add('ylcv');
            resultSeverity.textContent = 'Severe Threat (Viral / Whitefly)';
            resultSeverity.style.background = '#fef9c3';
            resultSeverity.style.color = '#a16207';
        }

        // 2. Confidence Score & Bar
        resultConfidence.textContent = `${confidence}%`;
        setTimeout(() => {
            confidenceBarFill.style.width = `${confidence}%`;
            if (condition === 'Healthy') {
                confidenceBarFill.style.background = '#10b981';
            } else if (condition === 'Bacterial Spot') {
                confidenceBarFill.style.background = '#8b5cf6';
            } else if (condition === 'Early Blight') {
                confidenceBarFill.style.background = '#f59e0b';
            } else if (condition === 'Late Blight') {
                confidenceBarFill.style.background = '#ef4444';
            } else if (condition === 'Septoria Leaf Spot') {
                confidenceBarFill.style.background = '#ea580c';
            } else {
                confidenceBarFill.style.background = '#eab308';
            }
        }, 50);

        // 3. Botanical / Pathogen names
        resultScientificName.textContent = guidance.scientific_name || 'Solanum lycopersicum';
        resultCommonName.textContent = guidance.common_name || condition;

        // 4. Probability Breakdown for all 6 classes
        const bacterialProb = probs['Bacterial Spot'] || 0;
        const earlyProb = probs['Early Blight'] || 0;
        const lateProb = probs['Late Blight'] || 0;
        const septoriaProb = probs['Septoria Leaf Spot'] || 0;
        const ylcvProb = probs['Yellow Leaf Curl Virus'] || 0;
        const healthyProb = probs['Healthy'] || 0;

        if (distBacterial) {
            distBacterial.style.width = `${bacterialProb}%`;
            distBacterialPct.textContent = `${bacterialProb}%`;
        }
        if (distEarly) {
            distEarly.style.width = `${earlyProb}%`;
            distEarlyPct.textContent = `${earlyProb}%`;
        }
        if (distLate) {
            distLate.style.width = `${lateProb}%`;
            distLatePct.textContent = `${lateProb}%`;
        }
        if (distSeptoria) {
            distSeptoria.style.width = `${septoriaProb}%`;
            distSeptoriaPct.textContent = `${septoriaProb}%`;
        }
        if (distYlcv) {
            distYlcv.style.width = `${ylcvProb}%`;
            distYlcvPct.textContent = `${ylcvProb}%`;
        }
        if (distHealthy) {
            distHealthy.style.width = `${healthyProb}%`;
            distHealthyPct.textContent = `${healthyProb}%`;
        }

        // 5. Symptoms List
        symptomsList.innerHTML = '';
        const symptoms = guidance.symptoms || [];
        symptoms.forEach(sym => {
            const li = document.createElement('li');
            li.textContent = sym;
            symptomsList.appendChild(li);
        });

        // 6. Cultural Care Guidance
        guidanceList.innerHTML = '';
        const practices = guidance.management_guidance || [];
        practices.forEach(p => {
            const li = document.createElement('li');
            li.textContent = p;
            guidanceList.appendChild(li);
        });
    }

    function updateStatCounters(condition) {
        if (statTotal) {
            statTotal.textContent = parseInt(statTotal.textContent || '0') + 1;
        }
        if (condition === 'Healthy' && statHealthy) {
            statHealthy.textContent = parseInt(statHealthy.textContent || '0') + 1;
        } else if (condition === 'Bacterial Spot' && statBacterial) {
            statBacterial.textContent = parseInt(statBacterial.textContent || '0') + 1;
        } else if (condition === 'Early Blight' && statEarly) {
            statEarly.textContent = parseInt(statEarly.textContent || '0') + 1;
        } else if (condition === 'Late Blight' && statLate) {
            statLate.textContent = parseInt(statLate.textContent || '0') + 1;
        } else if (condition === 'Septoria Leaf Spot' && statSeptoria) {
            statSeptoria.textContent = parseInt(statSeptoria.textContent || '0') + 1;
        } else if (condition === 'Yellow Leaf Curl Virus' && statYlcv) {
            statYlcv.textContent = parseInt(statYlcv.textContent || '0') + 1;
        }
    }

    if (btnResetAnalysis) {
        btnResetAnalysis.addEventListener('click', () => {
            resetUploadState();
            if (resultsContent) resultsContent.classList.add('hidden');
            if (invalidState) invalidState.classList.add('hidden');
            if (placeholderState) placeholderState.classList.remove('hidden');
        });
    }

    // --------------------------------------------------------------------------
    // History Page: Search & Filtering
    // --------------------------------------------------------------------------
    const searchInput = document.getElementById('history-search');
    const filterChips = document.querySelectorAll('.filter-chips .chip');
    const historyRows = document.querySelectorAll('.history-row');
    const btnClearHistory = document.getElementById('btn-clear-history');

    if (searchInput) {
        searchInput.addEventListener('input', applyHistoryFilters);
    }

    filterChips.forEach(chip => {
        chip.addEventListener('click', () => {
            filterChips.forEach(c => c.classList.remove('active'));
            chip.classList.add('active');
            applyHistoryFilters();
        });
    });

    function applyHistoryFilters() {
        const query = searchInput ? searchInput.value.toLowerCase().trim() : '';
        const activeChip = document.querySelector('.filter-chips .chip.active');
        const activeFilter = activeChip ? activeChip.getAttribute('data-filter') : 'all';

        historyRows.forEach(row => {
            const rowCondition = row.getAttribute('data-condition') || '';
            const rowText = row.textContent.toLowerCase();

            const matchesQuery = query === '' || rowText.includes(query);
            const matchesCategory = activeFilter === 'all' || rowCondition === activeFilter;

            if (matchesQuery && matchesCategory) {
                row.style.display = '';
            } else {
                row.style.display = 'none';
            }
        });
    }

    if (btnClearHistory) {
        btnClearHistory.addEventListener('click', async () => {
            if (!confirm('Are you sure you want to clear all analysis history records from the SQLite database?')) {
                return;
            }

            try {
                const response = await fetch('/api/history/clear', { method: 'POST' });
                const res = await response.json();
                if (res.success) {
                    window.location.reload();
                } else {
                    alert('Failed to clear history');
                }
            } catch (e) {
                console.error(e);
                alert('Error clearing history');
            }
        });
    }
});
