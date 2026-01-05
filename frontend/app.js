/**
 * Kampanya Cüzdanı - Modern Frontend
 * @version 2.0.0
 */

// ============================================
// CONFIGURATION
// ============================================
const CONFIG = {
    API_URL: 'http://127.0.0.1:8000',
    ITEMS_PER_PAGE: 24,
    SEARCH_DEBOUNCE: 300,
    TOAST_DURATION: 4000,
};

// Category Icons Map
const CATEGORY_ICONS = {
    'Market': '🛒',
    'Akaryakıt': '⛽',
    'Giyim': '👕',
    'Elektronik': '📱',
    'Restoran': '🍽️',
    'Seyahat': '✈️',
    'E-Ticaret': '🛍️',
    'Kozmetik': '💄',
    'Sağlık': '🏥',
    'Eğitim': '📚',
    'Eğlence': '🎬',
    'Ev & Yaşam': '🏠',
    'Otomotiv': '🚗',
    'Finans': '💰',
    'Telekomünikasyon': '📞',
    'Spor': '⚽',
    'Çocuk & Bebek': '👶',
    'Kitap & Kırtasiye': '📖',
    'Pet Shop': '🐾',
    'Diğer': '📦',
};

// ============================================
// STATE MANAGEMENT
// ============================================
const state = {
    token: localStorage.getItem('token'),
    user: null,
    currentPage: 1,
    totalPages: 1,
    activeTab: 'wallet',
    campaigns: [],
    walletCards: [],
    allCards: [],
    banks: [],
    categories: [],
    isLoading: false,
    searchQuery: '',
};

// ============================================
// DOM ELEMENTS
// ============================================
const DOM = {};

function cacheDOMElements() {
    DOM.loginSection = document.getElementById('login-section');
    DOM.dashboardSection = document.getElementById('dashboard-section');
    DOM.searchBox = document.getElementById('search-box');
    DOM.searchInput = document.getElementById('search-input');
    DOM.userMenu = document.getElementById('user-menu');
    DOM.userEmailText = document.getElementById('user-email-text');
    DOM.themeToggle = document.getElementById('theme-toggle');
    DOM.themeIcon = document.getElementById('theme-icon');
    
    DOM.statTotal = document.getElementById('stat-total');
    DOM.statCards = document.getElementById('stat-cards');
    DOM.statWallet = document.getElementById('stat-wallet');
    
    DOM.addCardPanel = document.getElementById('add-card-panel');
    DOM.cardSelect = document.getElementById('card-select');
    DOM.walletCards = document.getElementById('my-wallet-cards');
    
    DOM.filterBank = document.getElementById('filter-bank');
    DOM.filterCategory = document.getElementById('filter-category');
    DOM.filterSort = document.getElementById('filter-sort');
    
    DOM.tabWallet = document.getElementById('tab-wallet');
    DOM.tabAll = document.getElementById('tab-all');
    DOM.tabWalletCount = document.getElementById('tab-wallet-count');
    DOM.tabAllCount = document.getElementById('tab-all-count');
    
    DOM.campaignGrid = document.getElementById('campaign-grid');
    DOM.emptyState = document.getElementById('empty-state');
    DOM.loadingState = document.getElementById('loading-state');
    DOM.pagination = document.getElementById('pagination');
    DOM.btnPrev = document.getElementById('btn-prev');
    DOM.btnNext = document.getElementById('btn-next');
    DOM.pageCurrent = document.getElementById('page-current');
    DOM.pageTotal = document.getElementById('page-total');
    
    DOM.toastContainer = document.getElementById('toast-container');
    DOM.modal = document.getElementById('campaign-modal');
    DOM.modalBody = document.getElementById('modal-body');
}

// ============================================
// INITIALIZATION
// ============================================
document.addEventListener('DOMContentLoaded', init);

function init() {
    cacheDOMElements();
    initTheme();
    initEventListeners();
    
    if (state.token) {
        showDashboard();
    } else {
        showLogin();
    }
}

function initEventListeners() {
    // Theme toggle
    DOM.themeToggle.addEventListener('click', toggleTheme);
    
    // Search
    if (DOM.searchInput) {
        DOM.searchInput.addEventListener('input', debounce(handleSearch, CONFIG.SEARCH_DEBOUNCE));
        
        // Keyboard shortcut (Cmd/Ctrl + K)
        document.addEventListener('keydown', (e) => {
            if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
                e.preventDefault();
                DOM.searchInput.focus();
            }
            // ESC to close modal
            if (e.key === 'Escape') {
                closeModal();
            }
        });
    }
    
    // User dropdown
    document.getElementById('user-btn')?.addEventListener('click', (e) => {
        e.stopPropagation();
        document.getElementById('user-dropdown').classList.toggle('show');
    });
    
    document.addEventListener('click', () => {
        document.getElementById('user-dropdown')?.classList.remove('show');
    });
}

// ============================================
// THEME
// ============================================
function initTheme() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
    updateThemeIcon(savedTheme);
}

function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'light' ? 'dark' : 'light';
    
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    updateThemeIcon(newTheme);
}

function updateThemeIcon(theme) {
    if (DOM.themeIcon) {
        DOM.themeIcon.className = theme === 'light' ? 'fas fa-moon' : 'fas fa-sun';
    }
}

// ============================================
// AUTHENTICATION
// ============================================
async function login(event) {
    event.preventDefault();
    
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    const loginBtn = document.getElementById('login-btn');
    
    if (!email || !password) {
        showToast('Lütfen tüm alanları doldurun', 'warning');
        return;
    }
    
    // Button loading state
    loginBtn.disabled = true;
    loginBtn.innerHTML = '<span class="spinner" style="width:20px;height:20px;border-width:2px;"></span>';
    
    try {
        const formData = new URLSearchParams();
        formData.append('username', email);
        formData.append('password', password);
        
        const response = await fetch(`${CONFIG.API_URL}/token`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: formData
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Giriş başarısız');
        }
        
        const data = await response.json();
        state.token = data.access_token;
        localStorage.setItem('token', state.token);
        
        showToast('Giriş başarılı!', 'success');
        showDashboard();
        
    } catch (error) {
        showToast(error.message, 'error');
    } finally {
        loginBtn.disabled = false;
        loginBtn.innerHTML = '<span>Giriş Yap</span><i class="fas fa-arrow-right"></i>';
    }
}

function logout() {
    state.token = null;
    localStorage.removeItem('token');
    showToast('Çıkış yapıldı', 'info');
    showLogin();
}

function togglePassword() {
    const passwordInput = document.getElementById('password');
    const icon = document.getElementById('password-toggle-icon');
    
    if (passwordInput.type === 'password') {
        passwordInput.type = 'text';
        icon.className = 'fas fa-eye-slash';
    } else {
        passwordInput.type = 'password';
        icon.className = 'fas fa-eye';
    }
}

// ============================================
// VIEW MANAGEMENT
// ============================================
function showLogin() {
    DOM.loginSection.classList.remove('hidden');
    DOM.dashboardSection.classList.add('hidden');
    DOM.searchBox.classList.add('hidden');
    DOM.userMenu.classList.add('hidden');
}

async function showDashboard() {
    DOM.loginSection.classList.add('hidden');
    DOM.dashboardSection.classList.remove('hidden');
    DOM.searchBox.classList.remove('hidden');
    DOM.userMenu.classList.remove('hidden');
    
    // Set user email
    const token = state.token;
    if (token) {
        try {
            const payload = JSON.parse(atob(token.split('.')[1]));
            DOM.userEmailText.textContent = payload.sub || 'Kullanıcı';
        } catch {
            DOM.userEmailText.textContent = 'Kullanıcı';
        }
    }
    
    // Load initial data
    await Promise.all([
        loadBanks(),
        loadCategories(),
        loadCards(),
        loadWalletCards(),
    ]);
    
    // Load campaigns
    await loadCampaigns();
    
    // Update stats
    updateStats();
}

// ============================================
// DATA LOADING
// ============================================
async function loadBanks() {
    try {
        const response = await fetch(`${CONFIG.API_URL}/banks/sorted`);
        const banks = await response.json();
        state.banks = banks;
        
        DOM.filterBank.innerHTML = '<option value="">Tüm Bankalar</option>';
        banks.forEach(bank => {
            const option = document.createElement('option');
            option.value = bank.slug;
            option.textContent = `${bank.name} (${bank.campaign_count})`;
            DOM.filterBank.appendChild(option);
        });
    } catch (error) {
        console.error('Banks load error:', error);
    }
}

async function loadCategories() {
    try {
        const response = await fetch(`${CONFIG.API_URL}/categories`);
        const categories = await response.json();
        state.categories = categories;
        
        DOM.filterCategory.innerHTML = '<option value="">Tüm Kategoriler</option>';
        categories.forEach(cat => {
            const icon = CATEGORY_ICONS[cat.name] || '📦';
            const option = document.createElement('option');
            option.value = cat.name;
            option.textContent = `${icon} ${cat.name}`;
            DOM.filterCategory.appendChild(option);
        });
    } catch (error) {
        console.error('Categories load error:', error);
    }
}

async function loadCards() {
    try {
        const response = await fetch(`${CONFIG.API_URL}/cards`);
        const cards = await response.json();
        state.allCards = cards;
        
        DOM.cardSelect.innerHTML = '<option value="">Kart seçin...</option>';
        cards.forEach(card => {
            const option = document.createElement('option');
            option.value = card.id;
            option.textContent = card.name;
            DOM.cardSelect.appendChild(option);
        });
    } catch (error) {
        console.error('Cards load error:', error);
    }
}

async function loadWalletCards() {
    try {
        const response = await fetch(`${CONFIG.API_URL}/wallet/cards`, {
            headers: { 'Authorization': `Bearer ${state.token}` }
        });
        const cards = await response.json();
        state.walletCards = cards;
        
        renderWalletCards();
        DOM.statCards.textContent = cards.length;
    } catch (error) {
        console.error('Wallet cards load error:', error);
    }
}

function renderWalletCards() {
    if (state.walletCards.length === 0) {
        DOM.walletCards.innerHTML = `
            <div class="wallet-empty">
                <i class="fas fa-credit-card"></i>
                <p>Henüz kart eklemediniz</p>
            </div>
        `;
        return;
    }
    
    DOM.walletCards.innerHTML = state.walletCards.map(card => `
        <div class="wallet-card">
            <i class="fas fa-credit-card"></i>
            <span>${card.name}</span>
            <span class="remove-btn" onclick="removeCard(${card.id})">
                <i class="fas fa-times"></i>
            </span>
        </div>
    `).join('');
}

// ============================================
// CAMPAIGN LOADING
// ============================================
async function loadCampaigns() {
    if (state.isLoading) return;
    state.isLoading = true;
    
    showLoadingState();
    
    try {
        const bankSlug = DOM.filterBank.value;
        const category = DOM.filterCategory.value;
        const sort = DOM.filterSort.value;
        const skip = (state.currentPage - 1) * CONFIG.ITEMS_PER_PAGE;
        
        let endpoint;
        if (state.activeTab === 'wallet') {
            endpoint = `${CONFIG.API_URL}/wallet/my-campaigns?skip=${skip}&limit=${CONFIG.ITEMS_PER_PAGE}`;
        } else {
            endpoint = `${CONFIG.API_URL}/campaigns?skip=${skip}&limit=${CONFIG.ITEMS_PER_PAGE}`;
        }
        
        if (bankSlug) endpoint += `&bank_slug=${bankSlug}`;
        if (category) endpoint += `&category=${category}`;
        if (state.searchQuery) endpoint += `&search=${encodeURIComponent(state.searchQuery)}`;
        
        const response = await fetch(endpoint, {
            headers: { 'Authorization': `Bearer ${state.token}` }
        });
        
        if (!response.ok) throw new Error('Kampanyalar yüklenemedi');
        
        const campaigns = await response.json();
        state.campaigns = campaigns;
        
        // Sort client-side if needed
        if (sort) {
            state.campaigns = sortCampaigns(campaigns, sort);
        }
        
        renderCampaigns();
        updatePagination(campaigns.length);
        updateTabCounts();
        
    } catch (error) {
        showToast(error.message, 'error');
        showEmptyState();
    } finally {
        state.isLoading = false;
        hideLoadingState();
    }
}

function sortCampaigns(campaigns, sort) {
    const sorted = [...campaigns];
    switch (sort) {
        case 'newest':
            return sorted.sort((a, b) => new Date(b.created_at || 0) - new Date(a.created_at || 0));
        case 'oldest':
            return sorted.sort((a, b) => new Date(a.created_at || 0) - new Date(b.created_at || 0));
        case 'az':
            return sorted.sort((a, b) => a.title.localeCompare(b.title, 'tr'));
        case 'za':
            return sorted.sort((a, b) => b.title.localeCompare(a.title, 'tr'));
        default:
            return sorted;
    }
}

function renderCampaigns() {
    if (state.campaigns.length === 0) {
        showEmptyState();
        return;
    }
    
    DOM.emptyState.classList.add('hidden');
    DOM.campaignGrid.innerHTML = state.campaigns.map(camp => {
        const imgUrl = camp.image_url || 'https://via.placeholder.com/400x200?text=Kampanya';
        const catName = camp.category?.name || 'Diğer';
        const catIcon = CATEGORY_ICONS[catName] || '📦';
        
        return `
            <article class="campaign-card" onclick="openCampaignModal(${camp.id})">
                <div class="campaign-image">
                    <img src="${imgUrl}" alt="${escapeHtml(camp.title)}" 
                         onerror="this.src='https://via.placeholder.com/400x200?text=Resim+Yüklenemedi'">
                    <span class="campaign-bank">${escapeHtml(camp.bank?.name || 'Banka')}</span>
                    <span class="campaign-category">${catIcon} ${catName}</span>
                </div>
                <div class="campaign-body">
                    <h3 class="campaign-title">${escapeHtml(camp.title)}</h3>
                    <p class="campaign-desc">${escapeHtml(camp.description || camp.title)}</p>
                </div>
                <div class="campaign-footer">
                    <a href="${camp.url}" target="_blank" class="btn btn-primary" 
                       onclick="event.stopPropagation()">
                        <i class="fas fa-external-link-alt"></i>
                        Fırsata Git
                    </a>
                </div>
            </article>
        `;
    }).join('');
}

// ============================================
// PAGINATION
// ============================================
function updatePagination(itemCount) {
    if (itemCount === 0) {
        DOM.pagination.classList.add('hidden');
        return;
    }
    
    DOM.pagination.classList.remove('hidden');
    
    // Estimate total pages (API should ideally return total count)
    const hasMore = itemCount >= CONFIG.ITEMS_PER_PAGE;
    state.totalPages = hasMore ? state.currentPage + 1 : state.currentPage;
    
    DOM.pageCurrent.textContent = state.currentPage;
    DOM.pageTotal.textContent = state.totalPages;
    
    DOM.btnPrev.disabled = state.currentPage <= 1;
    DOM.btnNext.disabled = !hasMore;
}

function changePage(direction) {
    const newPage = state.currentPage + direction;
    if (newPage < 1) return;
    
    state.currentPage = newPage;
    loadCampaigns();
    
    // Scroll to top
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

function resetAndLoad() {
    state.currentPage = 1;
    loadCampaigns();
}

// ============================================
// TAB MANAGEMENT
// ============================================
function switchTab(tabName) {
    state.activeTab = tabName;
    state.currentPage = 1;
    
    DOM.tabWallet.classList.toggle('active', tabName === 'wallet');
    DOM.tabAll.classList.toggle('active', tabName === 'all');
    
    loadCampaigns();
}

async function updateTabCounts() {
    try {
        // Wallet count
        const walletRes = await fetch(`${CONFIG.API_URL}/wallet/my-campaigns?limit=1000`, {
            headers: { 'Authorization': `Bearer ${state.token}` }
        });
        const walletCamps = await walletRes.json();
        DOM.tabWalletCount.textContent = walletCamps.length;
        DOM.statWallet.textContent = walletCamps.length;
        
        // Total count
        const totalRes = await fetch(`${CONFIG.API_URL}/campaigns?limit=1`);
        // Use a separate call to get count, or estimate
        const allRes = await fetch(`${CONFIG.API_URL}/campaigns/count`);
        if (allRes.ok) {
            const countData = await allRes.json();
            DOM.tabAllCount.textContent = countData.count || 0;
            DOM.statTotal.textContent = countData.count || 0;
        } else {
            // Fallback
            const allCamps = await fetch(`${CONFIG.API_URL}/campaigns?limit=1000`);
            const allData = await allCamps.json();
            DOM.tabAllCount.textContent = allData.length;
            DOM.statTotal.textContent = allData.length;
        }
    } catch (error) {
        console.error('Count update error:', error);
    }
}

function updateStats() {
    DOM.statCards.textContent = state.walletCards.length;
}

// ============================================
// WALLET MANAGEMENT
// ============================================
function toggleWalletPanel() {
    DOM.addCardPanel.classList.toggle('hidden');
}

async function addCardToWallet() {
    const cardId = DOM.cardSelect.value;
    if (!cardId) {
        showToast('Lütfen bir kart seçin', 'warning');
        return;
    }
    
    try {
        const response = await fetch(`${CONFIG.API_URL}/wallet/add`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${state.token}`
            },
            body: JSON.stringify({ card_id: parseInt(cardId) })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Kart eklenemedi');
        }
        
        showToast('Kart eklendi!', 'success');
        DOM.addCardPanel.classList.add('hidden');
        DOM.cardSelect.value = '';
        
        await loadWalletCards();
        if (state.activeTab === 'wallet') {
            await loadCampaigns();
        }
        updateTabCounts();
        
    } catch (error) {
        showToast(error.message, 'error');
    }
}

async function removeCard(cardId) {
    if (!confirm('Bu kartı cüzdanınızdan kaldırmak istediğinize emin misiniz?')) return;
    
    try {
        const response = await fetch(`${CONFIG.API_URL}/wallet/remove`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${state.token}`
            },
            body: JSON.stringify({ card_id: cardId })
        });
        
        if (!response.ok) throw new Error('Kart kaldırılamadı');
        
        showToast('Kart kaldırıldı', 'info');
        
        await loadWalletCards();
        if (state.activeTab === 'wallet') {
            await loadCampaigns();
        }
        updateTabCounts();
        
    } catch (error) {
        showToast(error.message, 'error');
    }
}

// ============================================
// FILTERS
// ============================================
function clearFilters() {
    DOM.filterBank.value = '';
    DOM.filterCategory.value = '';
    DOM.filterSort.value = 'newest';
    DOM.searchInput.value = '';
    state.searchQuery = '';
    resetAndLoad();
}

function handleSearch() {
    state.searchQuery = DOM.searchInput.value.trim();
    state.currentPage = 1;
    loadCampaigns();
}

// ============================================
// MODAL
// ============================================
function openCampaignModal(campaignId) {
    const campaign = state.campaigns.find(c => c.id === campaignId);
    if (!campaign) return;
    
    const imgUrl = campaign.image_url || 'https://via.placeholder.com/600x300?text=Kampanya';
    const catName = campaign.category?.name || 'Diğer';
    const catIcon = CATEGORY_ICONS[catName] || '📦';
    
    DOM.modalBody.innerHTML = `
        <img src="${imgUrl}" alt="${escapeHtml(campaign.title)}" class="modal-image"
             onerror="this.src='https://via.placeholder.com/600x300?text=Resim+Yüklenemedi'">
        <div class="modal-body-content">
            <div class="modal-meta">
                <span class="modal-meta-item">
                    <i class="fas fa-university"></i>
                    ${escapeHtml(campaign.bank?.name || 'Banka')}
                </span>
                <span class="modal-meta-item">
                    <i class="fas fa-tag"></i>
                    ${catIcon} ${catName}
                </span>
            </div>
            <h2>${escapeHtml(campaign.title)}</h2>
            <p>${escapeHtml(campaign.description || 'Kampanya detayı için banka sayfasını ziyaret edin.')}</p>
            <a href="${campaign.url}" target="_blank" class="btn btn-primary btn-block">
                <i class="fas fa-external-link-alt"></i>
                Kampanyaya Git
            </a>
        </div>
    `;
    
    DOM.modal.classList.remove('hidden');
    document.body.style.overflow = 'hidden';
}

function closeModal() {
    DOM.modal.classList.add('hidden');
    document.body.style.overflow = '';
}

// ============================================
// UI STATES
// ============================================
function showLoadingState() {
    DOM.campaignGrid.classList.add('hidden');
    DOM.emptyState.classList.add('hidden');
    DOM.loadingState.classList.remove('hidden');
}

function hideLoadingState() {
    DOM.loadingState.classList.add('hidden');
    DOM.campaignGrid.classList.remove('hidden');
}

function showEmptyState() {
    DOM.campaignGrid.innerHTML = '';
    DOM.emptyState.classList.remove('hidden');
    DOM.pagination.classList.add('hidden');
}

// ============================================
// TOAST NOTIFICATIONS
// ============================================
function showToast(message, type = 'info') {
    const icons = {
        success: 'fa-check',
        error: 'fa-times',
        warning: 'fa-exclamation',
        info: 'fa-info'
    };
    
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `
        <div class="toast-icon">
            <i class="fas ${icons[type]}"></i>
        </div>
        <span class="toast-message">${escapeHtml(message)}</span>
        <button class="toast-close" onclick="this.parentElement.remove()">
            <i class="fas fa-times"></i>
        </button>
    `;
    
    DOM.toastContainer.appendChild(toast);
    
    // Auto remove
    setTimeout(() => {
        toast.classList.add('toast-out');
        setTimeout(() => toast.remove(), 300);
    }, CONFIG.TOAST_DURATION);
}

// ============================================
// UTILITY FUNCTIONS
// ============================================
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// ============================================
// EXPORTS (for inline handlers)
// ============================================
window.login = login;
window.logout = logout;
window.togglePassword = togglePassword;
window.toggleWalletPanel = toggleWalletPanel;
window.addCardToWallet = addCardToWallet;
window.removeCard = removeCard;
window.switchTab = switchTab;
window.resetAndLoad = resetAndLoad;
window.clearFilters = clearFilters;
window.changePage = changePage;
window.openCampaignModal = openCampaignModal;
window.closeModal = closeModal;
window.showToast = showToast;
