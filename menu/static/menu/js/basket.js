/**
 * Basket Management JavaScript
 * Handles adding, updating, and removing items from the shopping basket
 */


/* ==============================
   ADD ITEM
============================== */
function addToBasket(itemId) {
    fetch(`/menu/basket/add/${itemId}/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCookie('csrftoken')
        }
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            showNotification('Item added to basket!', 'success');
            setTimeout(() => location.reload(), 400);
        } else {
            showNotification(data.message || 'Failed to add item', 'error');
        }
    })
    .catch(() => showNotification('An error occurred', 'error'));
}


/* ==============================
   UPDATE QUANTITY
============================== */
function updateBasketQuantity(itemId, action) {
    fetch('/menu/basket/update/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify({
            item_id: itemId,
            action: action
        })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            location.reload();
        } else {
            showNotification(data.message || 'Failed to update quantity', 'error');
        }
    })
    .catch(() => showNotification('An error occurred', 'error'));
}


/* ==============================
   REMOVE ITEM
============================== */
function removeBasketItem(itemId) {
    if (!confirm('Remove this item from your basket?')) return;

    fetch('/menu/basket/remove/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify({ item_id: itemId })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            showNotification('Item removed from basket', 'success');
            setTimeout(() => location.reload(), 400);
        } else {
            showNotification(data.message || 'Failed to remove item', 'error');
        }
    })
    .catch(() => showNotification('An error occurred', 'error'));
}


/* ==============================
   CSRF TOKEN
============================== */
function getCookie(name) {
    let cookieValue = null;

    if (document.cookie) {
        const cookies = document.cookie.split(';');

        for (let cookie of cookies) {
            cookie = cookie.trim();

            if (cookie.startsWith(name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }

    return cookieValue;
}


/* ==============================
   NOTIFICATIONS
============================== */
function showNotification(message, type) {
    const notification = document.createElement('div');

    notification.className = `notification notification-${type}`;
    notification.textContent = message;

    document.body.appendChild(notification);

    setTimeout(() => notification.classList.add('show'), 10);

    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}


/* ==============================
   INITIALISE EVENTS
============================== */
document.addEventListener('DOMContentLoaded', () => {

    /* ⭐ THIS WAS MISSING (IMPORTANT FIX) */
    // Add-to-basket buttons
    document.querySelectorAll('.add-basket-button').forEach(button => {
        button.addEventListener('click', function () {
            const itemId = this.dataset.itemId;
            addToBasket(itemId);
        });
    });

    // Increase quantity
    document.querySelectorAll('.btn-increase').forEach(button => {
        button.addEventListener('click', function () {
            updateBasketQuantity(this.dataset.itemId, 'increase');
        });
    });

    // Decrease quantity
    document.querySelectorAll('.btn-decrease').forEach(button => {
        button.addEventListener('click', function () {
            updateBasketQuantity(this.dataset.itemId, 'decrease');
        });
    });

    // Remove item
    document.querySelectorAll('.btn-remove').forEach(button => {
        button.addEventListener('click', function () {
            removeBasketItem(this.dataset.itemId);
        });
    });

});