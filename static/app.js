// ===== Cart Utilities =====

function showToast(message) {
  const toast = document.getElementById('toast');
  toast.textContent = message;
  toast.classList.add('show');
  setTimeout(() => toast.classList.remove('show'), 2800);
}

function updateCartCount(count) {
  const badge = document.getElementById('cart-count');
  if (badge) {
    badge.textContent = count;
    badge.style.transform = 'scale(1.5)';
    setTimeout(() => { badge.style.transition = 'transform 0.2s'; badge.style.transform = 'scale(1)'; }, 200);
  }
}

// ===== Render helpers =====

function renderQtyCtrl(productId, qty) {
  return `<div class="qty-ctrl" id="qty-ctrl-${productId}">
    <button class="qty-btn qty-minus" onclick="changeQty(${productId}, -1)">−</button>
    <span class="qty-num" id="qty-num-${productId}">${qty}</span>
    <button class="qty-btn qty-plus" onclick="changeQty(${productId}, 1)">+</button>
  </div>`;
}

function renderAddBtn(productId) {
  return `<button class="add-btn" id="add-btn-${productId}" data-id="${productId}"
    onclick="addToCart(this.dataset.id, this)">Add to Bag</button>`;
}

function getFooter(productId) {
  // The product-footer div contains price + button/stepper
  const btn = document.getElementById(`add-btn-${productId}`);
  const ctrl = document.getElementById(`qty-ctrl-${productId}`);
  return (btn || ctrl)?.parentElement || null;
}

// ===== Add to Bag =====
async function addToCart(productId, btn) {
  btn.disabled = true;
  btn.textContent = '...';
  try {
    const res = await fetch(`/api/cart/add/${productId}`, { method: 'POST' });
    const data = await res.json();
    if (data.error) {
      showToast('❌ ' + data.error);
      btn.textContent = 'Add to Bag';
      btn.disabled = false;
    } else {
      showToast(`💎 "${data.product}" added to your bag!`);
      updateCartCount(data.cart_count);
      // Swap button → qty stepper
      const footer = getFooter(productId);
      if (footer) {
        const price = footer.querySelector('.product-price');
        footer.innerHTML = '';
        if (price) footer.appendChild(price);
        footer.insertAdjacentHTML('beforeend', renderQtyCtrl(productId, 1));
      }
    }
  } catch (e) {
    showToast('Something went wrong. Please try again.');
    btn.textContent = 'Add to Bag';
    btn.disabled = false;
  }
}

// ===== Increase / Decrease Quantity =====
async function changeQty(productId, delta) {
  try {
    const res = await fetch(`/api/cart/update/${productId}?delta=${delta}`, { method: 'PATCH' });
    const data = await res.json();
    updateCartCount(data.cart_count);

    const footer = document.getElementById(`qty-ctrl-${productId}`)?.parentElement;

    if (data.quantity === 0) {
      // Item removed — swap stepper → default button
      if (footer) {
        const price = footer.querySelector('.product-price');
        footer.innerHTML = '';
        if (price) footer.appendChild(price);
        footer.insertAdjacentHTML('beforeend', renderAddBtn(productId));
      }
      showToast('🗑️ Item removed from your bag');
    } else {
      // Update the displayed number
      const numEl = document.getElementById(`qty-num-${productId}`);
      if (numEl) numEl.textContent = data.quantity;
    }
  } catch (e) {
    showToast('Something went wrong.');
  }
}

// ===== Remove from Bag (cart page) =====
async function removeFromCart(productId) {
  try {
    const res = await fetch(`/api/cart/remove/${productId}`, { method: 'DELETE' });
    const data = await res.json();
    const card = document.getElementById(`cart-item-${productId}`);
    if (card) {
      card.style.transition = 'opacity 0.3s, transform 0.3s';
      card.style.opacity = '0';
      card.style.transform = 'translateX(40px)';
      setTimeout(() => {
        card.remove();
        const remaining = document.querySelectorAll('.cart-card');
        if (remaining.length === 0) location.reload();
      }, 300);
    }
    showToast('🗑️ Item removed from your bag');
    updateCartCount(data.cart_count);
  } catch (e) {
    showToast('Something went wrong.');
  }
}
