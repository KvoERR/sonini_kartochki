// ===== Storage keys =====
const TERMS_KEY = 'sonini.terms';
const SESSION_KEY = 'sonini.session';

// ===== State =====
let terms = loadTerms();
let session = loadSession();
let isFlipped = false;
let currentTerm = '';
let currentMeaning = '';

// ===== Persistence =====
function loadTerms() {
    try {
        const raw = localStorage.getItem(TERMS_KEY);
        if (!raw) return {};
        const parsed = JSON.parse(raw);
        return parsed && typeof parsed === 'object' && !Array.isArray(parsed) ? parsed : {};
    } catch (e) {
        return {};
    }
}

function saveTerms() {
    try {
        localStorage.setItem(TERMS_KEY, JSON.stringify(terms));
        return true;
    } catch (e) {
        return false;
    }
}

function loadSession() {
    try {
        const raw = localStorage.getItem(SESSION_KEY);
        if (!raw) return null;
        const parsed = JSON.parse(raw);
        if (!parsed || !Array.isArray(parsed.deck) || !parsed.deck.length) return null;
        return {
            deck: parsed.deck.filter(t => typeof t === 'string'),
            index: Number.isInteger(parsed.index) ? parsed.index : 0,
            flipped: Boolean(parsed.flipped),
        };
    } catch (e) {
        return null;
    }
}

function saveSession() {
    try {
        if (session) {
            localStorage.setItem(SESSION_KEY, JSON.stringify(session));
        } else {
            localStorage.removeItem(SESSION_KEY);
        }
    } catch (e) {
        // Хранилище недоступно — игра продолжит работать без сохранения
    }
}

function shuffle(items) {
    const result = [...items];
    for (let i = result.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [result[i], result[j]] = [result[j], result[i]];
    }
    return result;
}

// ===== Navigation =====
function navigateTo(screen) {
    document.querySelectorAll('.screen').forEach(s => s.classList.remove('active'));
    document.getElementById(`screen-${screen}`).classList.add('active');

    if (screen === 'game') {
        showCurrentCard();
    } else if (screen === 'all') {
        loadAllTerms();
    }
}

// ===== Game =====
function ensureSession() {
    const keys = Object.keys(terms);
    if (!keys.length) {
        session = null;
        saveSession();
        return false;
    }

    // Убираем из колоды удалённые термины и добавляем новые
    if (session) {
        const inDeck = new Set(session.deck);
        session.deck = session.deck.filter(t => Object.prototype.hasOwnProperty.call(terms, t));
        for (const key of keys) {
            if (!inDeck.has(key) && !session.deck.includes(key)) {
                session.deck.push(key);
            }
        }
        if (!session.deck.length) session = null;
    }

    if (!session) {
        session = { deck: shuffle(keys), index: 0, flipped: false };
    }
    session.index = Math.min(Math.max(0, session.index), session.deck.length - 1);
    saveSession();
    return true;
}

function renderCard(term, meaning, flipped) {
    currentTerm = term;
    currentMeaning = meaning;
    isFlipped = Boolean(flipped);

    document.getElementById('card-term').textContent = term;
    document.getElementById('card-answer').textContent = meaning;
    document.querySelector('.card').classList.toggle('flipped', isFlipped);
}

function showCurrentCard() {
    if (!ensureSession()) {
        renderCard('Нет карточек', 'Добавьте термины', false);
        return;
    }
    const term = session.deck[session.index];
    renderCard(term, terms[term] ?? '', session.flipped);
}

async function animateToCard(direction) {
    const card = document.querySelector('.card');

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

    if (!ensureSession()) {
        renderCard('Нет карточек', 'Добавьте термины', false);
        return;
    }

    if (direction === 'next') {
        if (session.index + 1 < session.deck.length) {
            session.index += 1;
        } else {
            // Колода пройдена — начинаем новый круг
            session.deck = shuffle(Object.keys(terms));
            session.index = 0;
        }
    } else {
        session.index = Math.max(0, session.index - 1);
    }
    session.flipped = false;
    saveSession();

    const term = session.deck[session.index];
    renderCard(term, terms[term] ?? '', false);

    // Slide in animation
    const slideIn = direction === 'next' ? 'slideInLeft' : 'slideInRight';
    card.style.animation = `${slideIn} 0.4s ease forwards`;
    await new Promise(r => setTimeout(r, 400));
    card.style.animation = '';
}

function flipCard() {
    if (!currentTerm) return;
    isFlipped = !isFlipped;
    document.querySelector('.card').classList.toggle('flipped', isFlipped);
    if (session) {
        session.flipped = isFlipped;
        saveSession();
    }
}

async function nextCard() {
    await animateToCard('next');
}

async function prevCard() {
    await animateToCard('prev');
}

// ===== Add Term =====
function saveTerm() {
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

    terms[term] = meaning;
    if (!saveTerms()) {
        msg.textContent = 'Не удалось сохранить: хранилище браузера недоступно.';
        msg.className = 'message error';
        return;
    }
    msg.textContent = `Термин «${term}» сохранён!`;
    msg.className = 'message success';
    termInput.value = '';
    meaningInput.value = '';
}

// ===== Add Bulk =====
function saveBulk() {
    const termsText = document.getElementById('bulk-terms').value;
    const meaningsText = document.getElementById('bulk-meanings').value;
    const msg = document.getElementById('bulk-msg');

    const termLines = termsText.split('\n').map(l => l.trim()).filter(Boolean);
    const meaningLines = meaningsText.split('\n').map(l => l.trim()).filter(Boolean);

    if (!termLines.length || !meaningLines.length) {
        msg.textContent = 'Заполните оба поля.';
        msg.className = 'message error';
        return;
    }

    if (termLines.length !== meaningLines.length) {
        msg.textContent = `Количество строк не совпадает: ${termLines.length} терминов и ${meaningLines.length} значений.`;
        msg.className = 'message error';
        return;
    }

    let count = 0;
    termLines.forEach((term, i) => {
        terms[term] = meaningLines[i];
        count += 1;
    });

    if (!saveTerms()) {
        msg.textContent = 'Не удалось сохранить: хранилище браузера недоступно.';
        msg.className = 'message error';
        return;
    }
    msg.textContent = `Сохранено ${count} термин(ов).`;
    msg.className = 'message success';
    document.getElementById('bulk-terms').value = '';
    document.getElementById('bulk-meanings').value = '';
}

// ===== All Terms =====
function loadAllTerms() {
    const list = document.getElementById('terms-list');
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
            <button class="term-delete" data-term="${escapeAttr(term)}" title="Удалить">
                <svg class="icon" viewBox="0 0 24 24"><use href="#icon-trash"/></svg>
            </button>
        </div>
    `).join('');
}

function deleteTerm(term) {
    if (!Object.prototype.hasOwnProperty.call(terms, term)) return;
    delete terms[term];
    if (!saveTerms()) {
        alert('Не удалось сохранить: хранилище браузера недоступно.');
    }
    if (session) {
        session.deck = session.deck.filter(t => t !== term);
        if (!session.deck.length) {
            session = null;
        } else {
            session.index = Math.min(session.index, session.deck.length - 1);
        }
        saveSession();
    }
    loadAllTerms();
}

document.getElementById('terms-list').addEventListener('click', (event) => {
    const button = event.target.closest('.term-delete');
    if (!button) return;
    deleteTerm(button.dataset.term);
});

function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}

function escapeAttr(str) {
    return escapeHtml(str).replace(/"/g, '&quot;');
}

// ===== Init =====
showCurrentCard();
