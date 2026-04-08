let currentQuestion = null;
let currentSimulationId = null;
let simulationQuestions = [];
let currentSimIndex = 0;
let simAnsweredIds = [];
let currentConfidence = null;
let massQuestions = [];
let massIndex = 0;
let massStats = { total: 0, correct: 0 };

document.addEventListener('DOMContentLoaded', async () => {
    initNavigation();
    await loadDisciplines();
    loadStatistics();
});

function initNavigation() {
    document.querySelectorAll('nav a').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const page = e.target.dataset.page;
            showPage(page);
        });
    });
}

function showPage(page) {
    document.querySelectorAll('.view').forEach(v => v.classList.add('hidden'));
    document.querySelectorAll('nav a').forEach(a => a.classList.remove('active'));
    
    document.getElementById(`${page}-view`).classList.remove('hidden');
    document.querySelector(`nav a[data-page="${page}"]`).classList.add('active');
    
    if (page === 'statistics') loadStatistics();
    if (page === 'review') loadKeywords();
}

async function loadDisciplines() {
    try {
        const disciplines = await api.questions.getDisciplines();
        const selects = [document.getElementById('practice-discipline'), document.getElementById('mass-discipline')];
        selects.forEach(select => {
            disciplines.forEach(d => {
                const opt = document.createElement('option');
                opt.value = d.id;
                opt.textContent = d.name;
                select.appendChild(opt);
            });
        });
    } catch (e) {
        console.error('Erro ao carregar disciplinas:', e);
    }
}

async function loadPracticeQuestion() {
    const discId = document.getElementById('practice-discipline').value;
    try {
        const questions = await api.questions.getAll(1, 0, discId || null);
        if (!questions.length) {
            alert('Nenhuma questão encontrada');
            return;
        }
        currentQuestion = questions[0];
        renderPracticeQuestion();
    } catch (e) {
        alert('Erro ao carregar questão: ' + e.message);
    }
}

function renderPracticeQuestion() {
    document.getElementById('practice-question').classList.remove('hidden');
    document.getElementById('q-text').textContent = currentQuestion.statement;
    
    const altContainer = document.getElementById('q-alternatives');
    altContainer.innerHTML = '';
    
    const alts = currentQuestion.alternatives;
    Object.keys(alts).forEach(key => {
        const div = document.createElement('div');
        div.className = 'alternative';
        div.innerHTML = `<span class="alternative-label">${key})</span> ${alts[key]}`;
        div.onclick = () => selectPracticeAnswer(key);
        altContainer.appendChild(div);
    });
    
    document.getElementById('q-result').classList.add('hidden');
    document.getElementById('q-pattern').classList.add('hidden');
    document.getElementById('btn-next').classList.add('hidden');
}

async function selectPracticeAnswer(answer) {
    try {
        const result = await api.questions.submitAnswer({
            question_id: currentQuestion.id,
            user_answer: answer,
            mode: 'practice'
        });
        
        renderPracticeResult(answer, result);
    } catch (e) {
        alert('Erro ao enviar resposta: ' + e.message);
    }
}

function renderPracticeResult(answer, result) {
    const alts = document.querySelectorAll('#q-alternatives .alternative');
    alts.forEach(div => {
        const label = div.querySelector('.alternative-label').textContent.replace(')', '');
        if (label === currentQuestion.correct_answer) {
            div.classList.add('correct');
        } else if (label === answer && !result.correct) {
            div.classList.add('wrong');
        }
    });
    
    const resDiv = document.getElementById('q-result');
    resDiv.classList.remove('hidden');
    resDiv.className = `result-message ${result.correct ? 'correct' : 'wrong'}`;
    resDiv.textContent = result.correct ? '✓ Correto!' : `✗ Errado. Resposta correta: ${result.correct_answer}`;
    
    if (!result.correct) {
        document.getElementById('q-pattern').classList.remove('hidden');
        document.getElementById('q-pattern-text').textContent = 'Analisando padrão...';
        setTimeout(async () => {
            try {
                const patterns = await api.errorPatterns.getAll(1);
                if (patterns.length) {
                    document.getElementById('q-pattern-text').textContent = patterns[0].pattern_description;
                }
            } catch (e) {}
        }, 1500);
    }
    
    document.getElementById('btn-next').classList.remove('hidden');
}

function nextPracticeQuestion() {
    loadPracticeQuestion();
}

async function startMassification() {
    const discId = document.getElementById('mass-discipline').value;
    try {
        const data = await api.questions.massification(discId || null, 100);
        massQuestions = data.questions;
        massIndex = 0;
        massStats = { total: 0, correct: 0 };
        
        document.getElementById('mass-stats').classList.remove('hidden');
        document.getElementById('mass-questions').innerHTML = '';
        
        renderMassQuestion();
    } catch (e) {
        alert('Erro: ' + e.message);
    }
}

function renderMassQuestion() {
    if (massIndex >= massQuestions.length) {
        alert(`Sessão encerrada! Acertos: ${massStats.correct}/${massStats.total} (${Math.round(massStats.correct/massStats.total*100)}%)`);
        return;
    }
    
    const q = massQuestions[massIndex];
    const container = document.getElementById('mass-questions');
    const card = document.createElement('div');
    card.className = 'question-card';
    card.innerHTML = `
        <p class="question-text">${q.statement}</p>
        <div class="alternatives">
            ${Object.entries(q.alternatives).map(([k, v]) => 
                `<div class="alternative" onclick="answerMass('${k}')"><span class="alternative-label">${k})</span> ${v}</div>`
            ).join('')}
        </div>
    `;
    container.appendChild(card);
}

async function answerMass(answer) {
    const q = massQuestions[massIndex];
    try {
        const result = await api.questions.submitAnswer({
            question_id: q.id,
            user_answer: answer,
            mode: 'massification'
        });
        
        massStats.total++;
        if (result.correct) massStats.correct++;
        
        updateMassStats();
        
        const card = document.querySelector('#mass-questions .question-card:last-child');
        card.querySelectorAll('.alternative').forEach(div => {
            const label = div.querySelector('.alternative-label').textContent.replace(')', '');
            if (label === q.correct_answer) div.classList.add('correct');
            else if (label === answer && !result.correct) div.classList.add('wrong');
        });
        
        setTimeout(() => {
            massIndex++;
            renderMassQuestion();
        }, 500);
    } catch (e) {
        console.error(e);
    }
}

function updateMassStats() {
    document.getElementById('mass-total').textContent = massStats.total;
    document.getElementById('mass-correct').textContent = massStats.correct;
    document.getElementById('mass-accuracy').textContent = massStats.total ? Math.round(massStats.correct/massStats.total*100) + '%' : '0%';
}

async function startSimulation() {
    try {
        const data = await api.simulations.start('Simulado Cebraspe', 120);
        currentSimulationId = data.simulation_id;
        simulationQuestions = data.questions;
        currentSimIndex = 0;
        simAnsweredIds = [];
        
        document.getElementById('simulation-progress').classList.remove('hidden');
        document.getElementById('simulation-results').classList.add('hidden');
        
        renderSimulationQuestion();
    } catch (e) {
        alert('Erro: ' + e.message);
    }
}

function renderSimulationQuestion() {
    if (currentSimIndex >= simulationQuestions.length) {
        finishSimulation();
        return;
    }
    
    const q = simulationQuestions[currentSimIndex];
    document.getElementById('sim-progress-text').textContent = `Questões: ${currentSimIndex + 1}/120`;
    document.getElementById('sim-progress-bar').style.width = `${(currentSimIndex / 120) * 100}%`;
    document.getElementById('simulation-question').classList.remove('hidden');
    
    document.getElementById('sim-q-text').textContent = q.statement;
    
    const altContainer = document.getElementById('sim-q-alternatives');
    altContainer.innerHTML = '';
    
    currentConfidence = null;
    document.querySelectorAll('.confidence-btn').forEach(b => b.classList.remove('selected'));
    
    const alts = q.alternatives;
    Object.keys(alts).forEach(key => {
        const div = document.createElement('div');
        div.className = 'alternative';
        div.innerHTML = `<span class="alternative-label">${key})</span> ${alts[key]}`;
        div.onclick = () => selectSimAnswer(key);
        altContainer.appendChild(div);
    });
}

function selectSimAnswer(answer) {
    const q = simulationQuestions[currentSimIndex];
    const altDivs = document.querySelectorAll('#sim-q-alternatives .alternative');
    altDivs.forEach(div => div.classList.remove('selected'));
    const selected = [...altDivs].find(d => d.querySelector('.alternative-label').textContent.replace(')', '') === answer);
    if (selected) selected.classList.add('selected');
}

function setConfidence(conf) {
    currentConfidence = conf;
    document.querySelectorAll('.confidence-btn').forEach(b => b.classList.remove('selected'));
    document.querySelector(`.confidence-btn.${conf}`).classList.add('selected');
    
    if (currentConfidence) {
        setTimeout(() => submitSimAnswer(), 300);
    }
}

async function submitSimAnswer() {
    const q = simulationQuestions[currentSimIndex];
    const selected = document.querySelector('#sim-q-alternatives .alternative.selected');
    if (!selected) return;
    
    const answer = selected.querySelector('.alternative-label').textContent.replace(')', '');
    
    try {
        await api.simulations.submitAnswer({
            simulation_id: currentSimulationId,
            question_id: q.id,
            user_answer: answer,
            confidence: currentConfidence
        });
        
        simAnsweredIds.push(q.id);
        currentSimIndex++;
        renderSimulationQuestion();
    } catch (e) {
        console.error(e);
    }
}

async function finishSimulation() {
    try {
        const result = await api.simulations.complete(currentSimulationId);
        showSimulationResults(result);
    } catch (e) {
        alert('Erro: ' + e.message);
    }
}

function showSimulationResults(data) {
    document.getElementById('simulation-question').classList.add('hidden');
    document.getElementById('simulation-progress').classList.add('hidden');
    document.getElementById('simulation-results').classList.remove('hidden');
    
    document.getElementById('sim-total').textContent = data.results.total;
    document.getElementById('sim-correct').textContent = data.results.correct;
    document.getElementById('sim-accuracy').textContent = data.results.accuracy + '%';
    
    document.getElementById('sim-probability-text').textContent = data.probability_suggestions.recommendation;
}

function resetSimulation() {
    document.getElementById('simulation-results').classList.add('hidden');
    startSimulation();
}

async function loadKeywords() {
    try {
        const keywords = await api.review.getKeywords();
        const container = document.getElementById('keyword-tags');
        container.innerHTML = keywords.map(k => 
            `<span class="keyword-tag" onclick="searchKeyword('${k.keyword}')">${k.keyword}</span>`
        ).join('');
    } catch (e) {
        console.error(e);
    }
}

function searchKeyword(kw) {
    document.getElementById('review-keyword').value = kw;
    searchByKeyword();
}

async function searchByKeyword() {
    const kw = document.getElementById('review-keyword').value;
    if (!kw) return;
    
    try {
        const questions = await api.review.searchByKeyword(kw);
        const container = document.getElementById('review-results');
        container.innerHTML = questions.map(q => `
            <div class="question-card">
                <p class="question-text">${q.statement}</p>
                <p><strong>Disciplina:</strong> ${q.discipline_name}</p>
                <p><strong>Resposta:</strong> ${q.correct_answer}</p>
            </div>
        `).join('');
    } catch (e) {
        console.error(e);
    }
}

async function loadStatistics() {
    try {
        const stats = await api.questions.getStatistics();
        
        document.getElementById('stat-total').textContent = stats.total_questions;
        document.getElementById('stat-answered').textContent = stats.total_answered;
        document.getElementById('stat-correct').textContent = stats.accuracy_rate + '%';
        document.getElementById('stat-today').textContent = stats.today_answered;
        
        const discContainer = document.getElementById('stat-disciplines');
        discContainer.innerHTML = stats.discipline_stats.map(d => `
            <div class="stat-card">
                <div class="value">${d.total || 0}</div>
                <div class="label">${d.name}</div>
                <div>${d.correct || 0} acertos</div>
            </div>
        `).join('');
        
        const patterns = await api.errorPatterns.getFrequent(5);
        const patContainer = document.getElementById('stat-patterns');
        patContainer.innerHTML = patterns.map(p => `
            <div class="error-pattern">
                <p><strong>${p.discipline_name}</strong> - ${p.count} ocorrências</p>
                <p>${p.pattern_description}</p>
            </div>
        `).join('');
    } catch (e) {
        console.error(e);
    }
}