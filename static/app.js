// ===== Navigation =====
function navigateTo(screen) {
    document.querySelectorAll('.screen').forEach(s => s.classList.remove('active'));
    document.getElementById(`screen-${screen}`).classList.add('active');

    if (screen === 'game') {
        loadRandomCard();
    } else if (screen === 'all') {
        loadAllTerms();
    }
}

// ===== API Helpers =====
async function api(url, options = {}) {
    const res = await fetch(url, {
        headers: { 'Content-Type': 'application/json', ...options.headers },
        ...options,
    });
    if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: 'Ошибка сервера' }));
        throw new Error(err.detail || 'Ошибка');
    }
    return res.json();
}

// ===== Game =====
let currentTerm = '';
let currentMeaning = '';
let isFlipped = false;

async function loadRandomCard(direction = 'next') {
    const card = document.querySelector('.card');
    const cardTerm = document.getElementById('card-term');
    const cardAnswer = document.getElementById('card-answer');

    // Unflip if needed
    if (isFlipped) {
        card.classList.remove('flipped');
        isFlipped = false;
        await new Promise(r => setTimeout(r, 200));
    }

    // Slide out animation
    const slideOut = direction === 'next' ? 'slideOutLeft' : 'slideOutRight';
    card.style.animation = `${slideOut} 0.3s ease forwards`;

    await new Promise(r => setTimeout(r, 300));
    card.style.animation = '';

    try {
        const data = await api('/api/random');
        currentTerm = data.term;
        currentMeaning = data.meaning;
        cardTerm.textContent = currentTerm;
        cardAnswer.textContent = currentMeaning;

        // Slide in animation
        const slideIn = direction === 'next' ? 'slideInLeft' : 'slideInRight';
        card.style.animation = `${slideIn} 0.4s ease forwards`;
        await new Promise(r => setTimeout(r, 400));
        card.style.animation = '';
    } catch (e) {
        cardTerm.textContent = 'Нет больше карточек';
        cardAnswer.textContent = '';
    }
}

function flipCard() {
    const card = document.querySelector('.card');
    isFlipped = !isFlipped;

    if (isFlipped) {
        card.classList.add('flipped');
    } else {
        card.classList.remove('flipped');
    }
}

async function nextCard() {
    await loadRandomCard('next');
}

async function prevCard() {
    await loadRandomCard('prev');
}

// ===== Add Term =====
async function saveTerm() {
    const termInput = document.getElementById('add-term');
    const meaningInput = document.getElementById('add-meaning');
    const msg = document.getElementById('add-msg');

    const term = termInput.value.trim();
    const meaning = meaningInput.value.trim();

    if (!term || !meaning) {
        msg.textContent = 'Оба поля должны быть заполнены.';
        msg.className = 'message error';
        return;
    }

    try {
        await api('/api/terms', {
            method: 'POST',
            body: JSON.stringify({ term, meaning }),
        });
        msg.textContent = `Термин «${term}» сохранён!`;
        msg.className = 'message success';
        termInput.value = '';
        meaningInput.value = '';
    } catch (e) {
        msg.textContent = e.message;
        msg.className = 'message error';
    }
}

// ===== Add Bulk =====
async function saveBulk() {
    const termsText = document.getElementById('bulk-terms').value;
    const meaningsText = document.getElementById('bulk-meanings').value;
    const msg = document.getElementById('bulk-msg');

    const terms = termsText.split('\n').map(l => l.trim()).filter(Boolean);
    const meanings = meaningsText.split('\n').map(l => l.trim()).filter(Boolean);

    if (!terms.length || !meanings.length) {
        msg.textContent = 'Заполните оба поля.';
        msg.className = 'message error';
        return;
    }

    if (terms.length !== meanings.length) {
        msg.textContent = `Количество строк не совпадает: ${terms.length} терминов и ${meanings.length} значений.`;
        msg.className = 'message error';
        return;
    }

    const pairs = {};
    terms.forEach((t, i) => { pairs[t] = meanings[i]; });

    try {
        const data = await api('/api/terms/bulk', {
            method: 'POST',
            body: JSON.stringify({ pairs }),
        });
        msg.textContent = `Сохранено ${data.count} термин(ов).`;
        msg.className = 'message success';
        document.getElementById('bulk-terms').value = '';
        document.getElementById('bulk-meanings').value = '';
    } catch (e) {
        msg.textContent = e.message;
        msg.className = 'message error';
    }
}

// ===== All Terms =====
async function loadAllTerms() {
    const list = document.getElementById('terms-list');
    list.innerHTML = '<div class="empty-state">Загрузка...</div>';

    try {
        const terms = await api('/api/terms');
        const entries = Object.entries(terms);

        if (entries.length === 0) {
            list.innerHTML = '<div class="empty-state">Список пуст.</div>';
            return;
        }

        list.innerHTML = entries.map(([term, meaning]) => `
            <div class="term-item">
                <div class="term-info">
                    <div class="term-name">${escapeHtml(term)}</div>
                    <div class="term-meaning">${escapeHtml(meaning)}</div>
                </div>
                <button class="term-delete" onclick="deleteTerm('${escapeHtml(term)}')" title="Удалить">🗑</button>
            </div>
        `).join('');
    } catch (e) {
        list.innerHTML = `<div class="empty-state">Ошибка: ${e.message}</div>`;
    }
}

async function deleteTerm(term) {
    try {
        await api(`/api/terms/${encodeURIComponent(term)}`, { method: 'DELETE' });
        loadAllTerms();
    } catch (e) {
        alert(e.message);
    }
}

function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}
