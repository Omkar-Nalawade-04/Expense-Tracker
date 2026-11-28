/**
 * Spendr - Main Application JavaScript
 */

document.addEventListener('DOMContentLoaded', function () {
  // 1. Theme Management
  const themeToggleBtn = document.getElementById('themeToggleBtn');
  const htmlEl = document.documentElement;

  // Initialize theme from localStorage or document default
  const savedTheme = localStorage.getItem('spendr-theme');
  if (savedTheme) {
    htmlEl.setAttribute('data-theme', savedTheme);
    updateThemeIcon(savedTheme);
  }

  if (themeToggleBtn) {
    themeToggleBtn.addEventListener('click', function () {
      const currentTheme = htmlEl.getAttribute('data-theme') || 'dark';
      const newTheme = currentTheme === 'dark' ? 'light' : 'dark';

      htmlEl.setAttribute('data-theme', newTheme);
      localStorage.setItem('spendr-theme', newTheme);
      updateThemeIcon(newTheme);

      // Dispatch event for charts to re-color
      window.dispatchEvent(new CustomEvent('spendrThemeChanged', { detail: { theme: newTheme } }));

      // Send background update to server if csrf token exists
      const csrfMeta = document.querySelector('meta[name="csrf-token"]');
      if (csrfMeta) {
        fetch('/settings/theme', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfMeta.getAttribute('content')
          },
          body: JSON.stringify({ theme: newTheme })
        }).catch(err => console.log('Theme sync notice:', err));
      }
    });
  }

  function updateThemeIcon(theme) {
    if (!themeToggleBtn) return;
    const icon = themeToggleBtn.querySelector('i');
    if (icon) {
      if (theme === 'light') {
        icon.className = 'bi bi-moon-stars-fill';
      } else {
        icon.className = 'bi bi-sun-fill';
      }
    }
  }

  // 2. Mobile Sidebar Toggle
  const sidebarToggleBtn = document.getElementById('sidebarToggleBtn');
  const sidebar = document.getElementById('sidebar');
  const sidebarBackdrop = document.getElementById('sidebarBackdrop');

  if (sidebarToggleBtn && sidebar && sidebarBackdrop) {
    sidebarToggleBtn.addEventListener('click', function () {
      sidebar.classList.toggle('show');
      sidebarBackdrop.classList.toggle('show');
    });

    sidebarBackdrop.addEventListener('click', function () {
      sidebar.classList.remove('show');
      sidebarBackdrop.classList.remove('show');
    });
  }

  // 3. Auto-dismiss alerts after 5 seconds
  const flashAlerts = document.querySelectorAll('.alert-dismissible');
  flashAlerts.forEach(alert => {
    setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      if (bsAlert) bsAlert.close();
    }, 5000);
  });

  // 4. Delete Confirmation Modal Global Handler
  const deleteModal = document.getElementById('deleteConfirmModal');
  if (deleteModal) {
    deleteModal.addEventListener('show.bs.modal', function (event) {
      const button = event.relatedTarget;
      if (!button) return;
      const actionUrl = button.getAttribute('data-action');
      const itemName = button.getAttribute('data-name') || 'this record';

      const form = deleteModal.querySelector('#deleteConfirmForm');
      const textSpan = deleteModal.querySelector('#deleteItemName');

      if (form && actionUrl) form.setAttribute('action', actionUrl);
      if (textSpan) textSpan.textContent = itemName;
    });
  }
});

// Format currency helper for client-side display if needed
function formatINR(val) {
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 2
  }).format(val);
}

