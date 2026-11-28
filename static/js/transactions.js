/**
 * Spendr - Transactions Management JavaScript
 */

const CATEGORY_MAP = {
  expense: [
    "Food", "Transport", "Shopping", "Bills", "Entertainment",
    "Education", "Health", "Rent", "Subscriptions", "Other"
  ],
  income: [
    "Pocket Money", "Salary", "Freelance", "Gift", "Other"
  ]
};

document.addEventListener('DOMContentLoaded', function () {
  // 1. Dynamic Category Sync for Add Transaction Modals and Forms
  function setupTypeCategorySync(container) {
    const typeRadios = container.querySelectorAll('input[name="type"]');
    const categorySelect = container.querySelector('select[name="category"]');

    if (!typeRadios.length || !categorySelect) return;

    function updateCategories(selectedType, selectedCategory = '') {
      categorySelect.innerHTML = '';
      const list = CATEGORY_MAP[selectedType] || CATEGORY_MAP.expense;

      list.forEach(cat => {
        const opt = document.createElement('option');
        opt.value = cat;
        opt.textContent = cat;
        if (cat === selectedCategory) {
          opt.selected = true;
        }
        categorySelect.appendChild(opt);
      });
    }

    typeRadios.forEach(radio => {
      radio.addEventListener('change', function () {
        if (this.checked) {
          updateCategories(this.value);
        }
      });
      if (radio.checked) {
        updateCategories(radio.value, categorySelect.value);
      }
    });
  }

  // Setup on all transaction forms
  document.querySelectorAll('.transaction-form-sync').forEach(form => {
    setupTypeCategorySync(form);
  });

  // 2. Edit Transaction Modal Handler
  const editModal = document.getElementById('editTransactionModal');
  if (editModal) {
    editModal.addEventListener('show.bs.modal', function (event) {
      const button = event.relatedTarget;
      if (!button) return;

      const id = button.getAttribute('data-id');
      const title = button.getAttribute('data-title');
      const amount = button.getAttribute('data-amount');
      const type = button.getAttribute('data-type');
      const category = button.getAttribute('data-category');
      const dateVal = button.getAttribute('data-date');
      const desc = button.getAttribute('data-desc');

      const form = editModal.querySelector('#editTransactionForm');
      form.action = `/transactions/edit/${id}`;

      editModal.querySelector('#editTitle').value = title;
      editModal.querySelector('#editAmount').value = amount;
      editModal.querySelector('#editDate').value = dateVal;
      editModal.querySelector('#editDescription').value = desc || '';

      const typeRadio = editModal.querySelector(`input[name="type"][value="${type}"]`);
      if (typeRadio) {
        typeRadio.checked = true;
      }

      // Populate categories according to type
      const catSelect = editModal.querySelector('#editCategory');
      catSelect.innerHTML = '';
      const list = CATEGORY_MAP[type] || CATEGORY_MAP.expense;
      list.forEach(c => {
        const opt = document.createElement('option');
        opt.value = c;
        opt.textContent = c;
        if (c === category) opt.selected = true;
        catSelect.appendChild(opt);
      });
    });

    // Handle type change inside edit modal
    const editTypeRadios = editModal.querySelectorAll('input[name="type"]');
    editTypeRadios.forEach(radio => {
      radio.addEventListener('change', function () {
        const catSelect = editModal.querySelector('#editCategory');
        catSelect.innerHTML = '';
        const list = CATEGORY_MAP[this.value] || CATEGORY_MAP.expense;
        list.forEach(c => {
          const opt = document.createElement('option');
          opt.value = c;
          opt.textContent = c;
          catSelect.appendChild(opt);
        });
      });
    });
  }
});

