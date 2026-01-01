// Modal Functions
function openModal(modalId) {
    document.getElementById(modalId).classList.add('active');
    document.body.style.overflow = 'hidden';
}

function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
    document.body.style.overflow = 'auto';
}

function openEditModal(id, website, username) {
    document.getElementById('edit-website').value = website;
    document.getElementById('edit-username').value = username;
    document.getElementById('editForm').action = `/edit_password/${id}`;
    openModal('editModal');
}

// Close modal when clicking outside
window.onclick = function (event) {
    if (event.target.classList.contains('modal')) {
        event.target.classList.remove('active');
        document.body.style.overflow = 'auto';
    }
}

// Close modal with Escape key
document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') {
        const activeModal = document.querySelector('.modal.active');
        if (activeModal) {
            activeModal.classList.remove('active');
            document.body.style.overflow = 'auto';
        }
    }
});

// Flash message auto-dismiss
setTimeout(() => {
    const alerts = document.querySelectorAll('.flash-msg');
    alerts.forEach(alert => {
        alert.style.animation = 'slideInRight 0.5s ease reverse';
        setTimeout(() => alert.remove(), 500);
    });
}, 5000);

// Password Visibility Toggle (Fetch Decrypted)
async function togglePassword(id) {
    const span = document.getElementById(`pwd-${id}`);
    const icon = document.getElementById(`eye-${id}`);

    if (span.innerText.includes('•')) {
        // Fetch decrypted password
        try {
            const response = await fetch(`/get_password/${id}`);
            const data = await response.json();

            if (data.password) {
                span.innerText = data.password;
                icon.classList.remove('fa-eye');
                icon.classList.add('fa-eye-slash');
            } else {
                showToast('Error retrieving password', 'error');
            }
        } catch (err) {
            console.error(err);
            showToast('Failed to decrypt password', 'error');
        }
    } else {
        span.innerText = '••••••••••••';
        icon.classList.remove('fa-eye-slash');
        icon.classList.add('fa-eye');
    }
}

// Password Generator
async function generatePassword() {
    const length = document.getElementById('gen-length').value;
    const upper = document.getElementById('gen-upper').checked;
    const numbers = document.getElementById('gen-numbers').checked;
    const symbols = document.getElementById('gen-symbols').checked;

    // Check if at least one option is selected
    if (!upper && !numbers && !symbols) {
        showToast('Please select at least one character type', 'error');
        return;
    }

    try {
        const response = await fetch(`/generate_password?length=${length}&upper=${upper}&numbers=${numbers}&symbols=${symbols}`);
        const data = await response.json();

        document.getElementById('generated-result').innerText = data.password;
    } catch (err) {
        console.error(err);
        showToast('Failed to generate password', 'error');
    }
}

// Fill Input with Generated Password (for Add Modal)
async function fillGeneratedPassword(inputId) {
    try {
        const response = await fetch(`/generate_password?length=16&upper=true&numbers=true&symbols=true`);
        const data = await response.json();
        document.getElementById(inputId).value = data.password;
        showToast('Password generated!', 'success');
    } catch (err) {
        console.error(err);
        showToast('Failed to generate password', 'error');
    }
}

// Copy to Clipboard - Enhanced version
async function copyToClipboard(text, passwordId = null) {
    if (!text) {
        showToast('Nothing to copy', 'error');
        return;
    }

    let textToCopy = text;

    // If passwordId is provided, fetch the actual decrypted password
    if (passwordId) {
        try {
            const response = await fetch(`/get_password/${passwordId}`);
            const data = await response.json();

            if (data.password) {
                textToCopy = data.password;
            } else {
                showToast('Error retrieving password', 'error');
                return;
            }
        } catch (err) {
            console.error(err);
            showToast('Failed to retrieve password', 'error');
            return;
        }
    }

    try {
        await navigator.clipboard.writeText(textToCopy);
        showToast('Copied to clipboard!', 'success');
    } catch (err) {
        console.error(err);
        showToast('Failed to copy', 'error');
    }
}

// Toast Notification System
function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = 'toast-notification';

    const icon = type === 'success' ? 'fa-check-circle' : 'fa-exclamation-circle';
    const color = type === 'success' ? 'var(--success)' : 'var(--danger)';

    toast.innerHTML = `
        <i class="fas ${icon}" style="color: ${color}; font-size: 1.2rem;"></i>
        <span>${message}</span>
    `;

    toast.style.cssText = `
        position: fixed;
        bottom: 30px;
        right: 30px;
        background: var(--card-bg);
        color: white;
        padding: 16px 24px;
        border-radius: 12px;
        box-shadow: var(--shadow-lg);
        z-index: 3000;
        display: flex;
        align-items: center;
        gap: 12px;
        border-left: 4px solid ${color};
        animation: slideInRight 0.3s ease;
        min-width: 250px;
    `;

    document.body.appendChild(toast);

    setTimeout(() => {
        toast.style.animation = 'slideInRight 0.3s ease reverse';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// Search Passwords
function searchPasswords() {
    const input = document.getElementById('searchInput');
    const filter = input.value.toLowerCase();
    const cards = document.querySelectorAll('.password-card');
    let visibleCount = 0;

    cards.forEach(card => {
        const website = card.getAttribute('data-website') || '';
        const username = card.getAttribute('data-username') || '';

        if (website.includes(filter) || username.includes(filter)) {
            card.style.display = '';
            visibleCount++;
        } else {
            card.style.display = 'none';
        }
    });

    // Show "no results" message if nothing found
    const grid = document.getElementById('passwordGrid');
    let noResults = grid.querySelector('.no-results');

    if (visibleCount === 0 && filter !== '') {
        if (!noResults) {
            noResults = document.createElement('div');
            noResults.className = 'empty-state no-results';
            noResults.innerHTML = `
                <div class="empty-icon">
                    <i class="fas fa-search"></i>
                </div>
                <h3>No passwords found</h3>
                <p>Try a different search term</p>
            `;
            grid.appendChild(noResults);
        }
    } else if (noResults) {
        noResults.remove();
    }
}

// Update length value display for password generator
function updateLengthValue(value) {
    document.getElementById('length-value').innerText = value;
}

// Auto-generate password when generator modal opens
const generateModalObserver = new MutationObserver((mutations) => {
    mutations.forEach((mutation) => {
        if (mutation.target.id === 'generateModal' && mutation.target.classList.contains('active')) {
            generatePassword();
        }
    });
});

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    // Generate initial password if modal exists
    if (document.getElementById('generated-result')) {
        generatePassword();
    }

    // Setup observer for generator modal
    const generateModal = document.getElementById('generateModal');
    if (generateModal) {
        generateModalObserver.observe(generateModal, {
            attributes: true,
            attributeFilter: ['class']
        });
    }

    // Add enter key support for search
    const searchInput = document.getElementById('searchInput');
    if (searchInput) {
        searchInput.addEventListener('keyup', searchPasswords);
    }

    // Smooth scroll behavior
    document.documentElement.style.scrollBehavior = 'smooth';
});

// Password strength indicator (optional - can be added to add/edit modals)
function checkPasswordStrength(password) {
    let strength = 0;

    if (password.length >= 8) strength++;
    if (password.length >= 12) strength++;
    if (/[a-z]/.test(password) && /[A-Z]/.test(password)) strength++;
    if (/\d/.test(password)) strength++;
    if (/[^a-zA-Z\d]/.test(password)) strength++;

    const levels = ['Very Weak', 'Weak', 'Fair', 'Good', 'Strong'];
    const colors = ['#ef4444', '#f59e0b', '#eab308', '#10b981', '#059669'];

    return {
        level: levels[Math.min(strength, 4)],
        color: colors[Math.min(strength, 4)],
        strength: strength
    };
}