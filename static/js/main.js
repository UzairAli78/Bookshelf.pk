/* PageNest front-end interactivity: nav, search suggestions, cart AJAX,
   newsletter signup. Vanilla JS with a tiny jQuery touch where noted. */
(function () {
  "use strict";

  function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) return parts.pop().split(";").shift();
    return "";
  }
  const csrftoken = getCookie("csrftoken");

  function postForm(url, data) {
    return fetch(url, {
      method: "POST",
      headers: {
        "X-Requested-With": "XMLHttpRequest",
        "X-CSRFToken": csrftoken,
        "Content-Type": "application/x-www-form-urlencoded",
      },
      body: new URLSearchParams(data).toString(),
    }).then((r) => r.json().then((body) => ({ ok: r.ok, body })));
  }

  function toast(message, type) {
    let wrap = document.querySelector(".toast-wrap");
    if (!wrap) {
      wrap = document.createElement("div");
      wrap.className = "toast-wrap";
      wrap.style.cssText =
        "position:fixed;top:1rem;right:1rem;z-index:2000;display:flex;flex-direction:column;gap:.5rem;max-width:320px;";
      document.body.appendChild(wrap);
    }
    const el = document.createElement("div");
    el.textContent = message;
    el.style.cssText =
      "background:#fff;border-left:4px solid " +
      (type === "error" ? "#c0392b" : "#0f5c4a") +
      ";padding:.8rem 1rem;border-radius:8px;box-shadow:0 6px 20px rgba(0,0,0,.15);";
    wrap.appendChild(el);
    setTimeout(() => {
      el.style.transition = "opacity .4s";
      el.style.opacity = "0";
      setTimeout(() => el.remove(), 400);
    }, 3200);
  }

  function updateCartBadge(count) {
    const badge = document.querySelector("[data-cart-count]");
    if (badge) {
      badge.textContent = count;
      badge.style.display = count > 0 ? "" : "none";
    }
  }

  // ---- Mobile nav toggle ----
  const navToggle = document.querySelector(".nav-toggle");
  const nav = document.querySelector(".main-nav");
  if (navToggle && nav) {
    navToggle.addEventListener("click", () => {
      nav.classList.toggle("is-open");
      const expanded = nav.classList.contains("is-open");
      navToggle.setAttribute("aria-expanded", expanded);
    });
  }

  // ---- Live search suggestions ----
  const searchInput = document.querySelector("[data-search-input]");
  const suggestionsBox = document.querySelector("[data-search-suggestions]");
  if (searchInput && suggestionsBox) {
    let timer = null;
    const suggestUrl = searchInput.dataset.suggestUrl;
    searchInput.addEventListener("input", function () {
      const q = this.value.trim();
      clearTimeout(timer);
      if (q.length < 2) {
        suggestionsBox.classList.remove("is-open");
        suggestionsBox.innerHTML = "";
        return;
      }
      timer = setTimeout(() => {
        fetch(`${suggestUrl}?q=${encodeURIComponent(q)}`)
          .then((r) => r.json())
          .then((data) => {
            if (!data.results.length) {
              suggestionsBox.classList.remove("is-open");
              return;
            }
            suggestionsBox.innerHTML = data.results
              .map(
                (b) =>
                  `<a class="search-suggestion" href="${b.url}">` +
                  `<span><span class="s-title">${b.title}</span><br>` +
                  `<span class="s-author">${b.author}</span></span>` +
                  `<span class="s-price">Rs ${b.price}</span></a>`
              )
              .join("");
            suggestionsBox.classList.add("is-open");
          })
          .catch(() => suggestionsBox.classList.remove("is-open"));
      }, 220);
    });
    document.addEventListener("click", (e) => {
      if (!suggestionsBox.contains(e.target) && e.target !== searchInput) {
        suggestionsBox.classList.remove("is-open");
      }
    });
  }

  // ---- Add to cart (AJAX) ----
  document.querySelectorAll("[data-add-to-cart]").forEach((form) => {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      const url = form.action;
      const qtyField = form.querySelector('[name="quantity"]');
      const data = { quantity: qtyField ? qtyField.value : 1 };
      const btn = form.querySelector('[type="submit"]');
      if (btn) btn.disabled = true;
      postForm(url, data)
        .then(({ ok, body }) => {
          if (ok && body.ok) {
            updateCartBadge(body.count);
            toast(body.message, "success");
          } else {
            toast(body.message || "Could not add to cart.", "error");
          }
        })
        .catch(() => toast("Network error. Please try again.", "error"))
        .finally(() => {
          if (btn) btn.disabled = false;
        });
    });
  });

  // ---- Cart page: quantity update & remove (AJAX) ----
  function refreshCartTotals(body) {
    const map = {
      subtotal: body.subtotal,
      discount: body.discount,
      shipping: body.shipping,
      total: body.total,
    };
    Object.keys(map).forEach((k) => {
      const el = document.querySelector(`[data-cart-${k}]`);
      if (el) el.textContent = "Rs " + map[k];
    });
    updateCartBadge(body.count);
    body.items.forEach((item) => {
      const row = document.querySelector(`[data-cart-row="${item.id}"]`);
      if (row) {
        const lt = row.querySelector("[data-line-total]");
        if (lt) lt.textContent = "Rs " + item.total_price;
      }
    });
    if (body.count === 0) window.location.reload();
  }

  document.querySelectorAll("[data-cart-row]").forEach((row) => {
    const id = row.dataset.cartRow;
    const updateUrl = row.dataset.updateUrl;
    const removeUrl = row.dataset.removeUrl;
    const input = row.querySelector('input[name="quantity"]');

    row.querySelectorAll("[data-qty-step]").forEach((btn) => {
      btn.addEventListener("click", () => {
        let val = parseInt(input.value, 10) || 1;
        val += parseInt(btn.dataset.qtyStep, 10);
        if (val < 1) val = 1;
        input.value = val;
        postForm(updateUrl, { quantity: val }).then(({ body }) =>
          refreshCartTotals(body)
        );
      });
    });

    if (input) {
      input.addEventListener("change", () => {
        let val = parseInt(input.value, 10) || 1;
        if (val < 1) val = 1;
        postForm(updateUrl, { quantity: val }).then(({ body }) =>
          refreshCartTotals(body)
        );
      });
    }

    const removeBtn = row.querySelector("[data-remove]");
    if (removeBtn) {
      removeBtn.addEventListener("click", () => {
        postForm(removeUrl, {}).then(({ body }) => {
          row.remove();
          refreshCartTotals(body);
        });
      });
    }
  });

  // ---- Promo code (AJAX) ----
  const promoForm = document.querySelector("[data-promo-form]");
  if (promoForm) {
    promoForm.addEventListener("submit", function (e) {
      e.preventDefault();
      const code = promoForm.querySelector('[name="code"]').value;
      postForm(promoForm.action, { code }).then(({ body }) => {
        refreshCartTotals(body);
        toast(body.message, body.ok ? "success" : "error");
      });
    });
  }

  // ---- Newsletter signup (AJAX) ----
  document.querySelectorAll("[data-newsletter-form]").forEach((form) => {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      const email = form.querySelector('[name="email"]').value;
      postForm(form.action, { email }).then(({ ok, body }) => {
        toast(body.message, ok && body.ok ? "success" : "error");
        if (ok && body.ok) form.reset();
      });
    });
  });

  // ---- Product gallery thumbnail switching ----
  const mainImage = document.querySelector("[data-main-image]");
  if (mainImage) {
    document.querySelectorAll("[data-thumb]").forEach((thumb) => {
      thumb.addEventListener("click", () => {
        mainImage.src = thumb.dataset.thumb;
      });
    });
  }
})();
