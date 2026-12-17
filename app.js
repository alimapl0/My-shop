/* STRIKER shop — theme toggle, login/register, catalogue */
(function () {
  "use strict";

  // ---------- Helpers ----------
  function esc(value) {
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function $(id) {
    return document.getElementById(id);
  }

  async function api(path, options) {
    const res = await fetch(path, {
      headers: { "Content-Type": "application/json" },
      ...options
    });
    let data = null;
    try {
      data = await res.json();
    } catch (e) {
      data = null;
    }
    return { ok: res.ok, status: res.status, data };
  }

  // ---------- Theme (dark / light) ----------
  const root = document.documentElement;
  const themeToggle = $("theme-toggle");
  if (themeToggle) {
    themeToggle.addEventListener("click", function () {
      const next = root.dataset.theme === "dark" ? "light" : "dark";
      if (next === "dark") {
        root.dataset.theme = "dark";
      } else {
        delete root.dataset.theme;
      }
      try {
        localStorage.setItem("striker-theme", next);
      } catch (e) {}
    });
  }

  // ---------- Login state (saved in the browser) ----------
  const USER_KEY = "striker-user";

  function getUser() {
    try {
      return JSON.parse(localStorage.getItem(USER_KEY));
    } catch (e) {
      return null;
    }
  }

  function setUser(user) {
    try {
      if (user) {
        localStorage.setItem(USER_KEY, JSON.stringify(user));
      } else {
        localStorage.removeItem(USER_KEY);
      }
    } catch (e) {}
  }

  const accountArea = $("account-area");
  function renderAccount() {
    if (!accountArea) return;
    const user = getUser();
    if (user && user.name) {
      accountArea.innerHTML =
        '<span class="account account--user" title="You are logged in">Hi, ' + esc(user.name) + "</span>" +
        '<button type="button" class="account__logout" id="logout-btn">Log out</button>';
      const logout = $("logout-btn");
      if (logout) {
        logout.addEventListener("click", function () {
          setUser(null);
          renderAccount();
          // If the user is on a page that needs login, go home.
          if (document.body.dataset.requiresAuth === "true") {
            window.location.href = "index.html";
          }
        });
      }
    } else {
      accountArea.innerHTML = '<a class="account" href="login.html">Login</a>';
    }
  }
  renderAccount();

  // ---------- Messages on forms ----------
  function showMessage(el, type, text) {
    if (!el) return;
    el.className = "form-msg " + (type === "ok" ? "is-ok" : "is-error");
    el.textContent = text;
  }

  // ---------- Login form ----------
  const loginForm = $("login-form");
  if (loginForm) {
    const msg = $("login-msg");
    const submit = $("login-submit");

    loginForm.addEventListener("submit", async function (event) {
      event.preventDefault();
      const email = $("login-email").value.trim();
      const password = $("login-password").value;

      if (!email || !password) {
        showMessage(msg, "error", "Please type your email and password.");
        return;
      }

      submit.disabled = true;
      submit.textContent = "Logging in…";
      try {
        const { ok, data } = await api("/api/login", {
          method: "POST",
          body: JSON.stringify({ email, password })
        });
        if (!ok) {
          showMessage(msg, "error", (data && data.error) || "Could not log in. Try again.");
          return;
        }
        setUser(data);
        showMessage(msg, "ok", "Welcome back, " + data.name + "! Going to the shop…");
        window.location.href = "index.html";
      } catch (e) {
        showMessage(msg, "error", "The server is not reachable. Is python app.py running?");
      } finally {
        submit.disabled = false;
        submit.textContent = "Log in";
      }
    });
  }

  // ---------- Register form ----------
  const registerForm = $("register-form");
  if (registerForm) {
    const msg = $("register-msg");
    const submit = $("register-submit");

    registerForm.addEventListener("submit", async function (event) {
      event.preventDefault();
      const name = $("reg-name").value.trim();
      const email = $("reg-email").value.trim();
      const password = $("reg-password").value;
      const confirm = $("reg-confirm").value;

      if (name.length < 2) {
        showMessage(msg, "error", "Please type your name.");
        return;
      }
      if (!/^\S+@\S+\.\S+$/.test(email)) {
        showMessage(msg, "error", "Please type a valid email, like you@example.com.");
        return;
      }
      if (password.length < 6) {
        showMessage(msg, "error", "The password needs at least 6 characters.");
        return;
      }
      if (password !== confirm) {
        showMessage(msg, "error", "The two passwords are not the same.");
        return;
      }

      submit.disabled = true;
      submit.textContent = "Creating account…";
      try {
        const { ok, data } = await api("/api/register", {
          method: "POST",
          body: JSON.stringify({ name, email, password })
        });
        if (!ok) {
          showMessage(msg, "error", (data && data.error) || "Could not make the account. Try again.");
          return;
        }
        setUser(data);
        showMessage(msg, "ok", "Account made. Welcome, " + data.name + "! Going to the shop…");
        window.location.href = "index.html";
      } catch (e) {
        showMessage(msg, "error", "The server is not reachable. Is python app.py running?");
      } finally {
        submit.disabled = false;
        submit.textContent = "Create account";
      }
    });
  }

  // ---------- Catalogue ----------
  const grid = $("catalogue-grid");
  if (grid) {
    // Extra shop details for each seeded jersey (id from the products table).
    const MEDIA = {
      1: { img: "assets/jersey-red.png", badge: "New", badgeClass: "pill--dark", old: 119.99, rating: "4.9 (214)" },
      2: { img: "assets/jersey-black.png", badge: "Hot", badgeClass: "pill--volt", old: null, rating: "5.0 (389)" },
      3: { img: "assets/jersey-navy.png", badge: "-20%", badgeClass: "pill--sale", old: 109.99, rating: "4.8 (156)" },
      4: { img: "assets/jersey-sky.png", badge: null, old: null, rating: "4.7 (98)" },
      5: { img: "assets/jersey-retro.png", badge: "Limited", badgeClass: "pill--dark", old: null, rating: "4.9 (127)" },
      6: { img: "assets/jersey-yellow.png", badge: "-15%", badgeClass: "pill--sale", old: 99.99, rating: "4.8 (203)" }
    };

    const searchInput = $("cat-search");
    const teamSelect = $("cat-team");
    const sortSelect = $("cat-sort");
    const countLine = $("cat-count");
    const emptyBox = $("cat-empty");

    let allProducts = [];

    function cardHtml(product, index) {
      const media = MEDIA[product.id] || {};
      const image = media.img || "assets/jersey-" + ["red", "black", "navy", "sky", "retro", "yellow"][index % 6] + ".png";
      const badge = media.badge
        ? '<span class="pill ' + media.badgeClass + " product__badge\">" + esc(media.badge) + "</span>"
        : "";
      const oldPrice = media.old
        ? '<span class="price price--old">$' + media.old.toFixed(2) + "</span>"
        : "";
      const rating = media.rating || "4.8 (100)";
      const outOfStock = product.stock <= 0;
      const meta = esc(product.team) + " · " + (outOfStock ? "Out of stock" : product.stock + " in stock");

      return (
        '<article class="product">' +
          '<div class="product__media">' +
            '<img src="' + image + '" alt="' + esc(product.name) + '" width="1184" height="880">' +
            badge +
            '<button type="button" class="product__fav" aria-label="Save ' + esc(product.name) + '">' +
              '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20s-7-4.6-7-9.6A4 4 0 0 1 12 7.7a4 4 0 0 1 7 2.7c0 5-7 9.6-7 9.6Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>' +
            "</button>" +
          "</div>" +
          '<div class="product__info">' +
            '<p class="product__meta">' + meta + "</p>" +
            '<h3 class="product__name">' + esc(product.name) + "</h3>" +
            '<div class="product__rating" aria-label="Rating ' + esc(rating) + '"><span class="stars" aria-hidden="true">★★★★★</span> <span>' + esc(rating) + "</span></div>" +
            '<div class="product__bottom">' +
              '<div class="product__price">' +
                '<span class="price">' + esc(product.price_usd) + "</span>" +
                oldPrice +
              "</div>" +
              '<button type="button" class="btn btn--cart"' + (outOfStock ? " disabled" : "") + ">" +
                (outOfStock ? "Out of stock" : "Add to cart") +
              "</button>" +
            "</div>" +
          "</div>" +
        "</article>"
      );
    }

    function render() {
      const search = searchInput.value.trim().toLowerCase();
      const team = teamSelect.value;
      const sort = sortSelect.value;

      let list = allProducts.filter(function (p) {
        const matchSearch =
          !search ||
          p.name.toLowerCase().includes(search) ||
          p.team.toLowerCase().includes(search);
        const matchTeam = !team || p.team === team;
        return matchSearch && matchTeam;
      });

      if (sort === "price-asc") list = list.slice().sort(function (a, b) { return a.price_cents - b.price_cents; });
      if (sort === "price-desc") list = list.slice().sort(function (a, b) { return b.price_cents - a.price_cents; });
      if (sort === "name") list = list.slice().sort(function (a, b) { return a.name.localeCompare(b.name); });

      grid.innerHTML = list.map(cardHtml).join("");
      countLine.textContent = list.length === 1 ? "1 jersey" : list.length + " jerseys";
      emptyBox.hidden = list.length !== 0;
    }

    async function loadCatalogue() {
      try {
        const { ok, data } = await api("/api/products");
        if (!ok || !Array.isArray(data)) throw new Error("Bad response");
        allProducts = data;

        const teams = [];
        allProducts.forEach(function (p) {
          if (!teams.includes(p.team)) teams.push(p.team);
        });
        teams.sort();
        teams.forEach(function (t) {
          const option = document.createElement("option");
          option.value = t;
          option.textContent = t;
          teamSelect.appendChild(option);
        });

        render();
      } catch (e) {
        countLine.textContent = "Could not load the catalogue";
        emptyBox.hidden = false;
        emptyBox.querySelector("strong").textContent = "CATALOGUE OFFLINE";
        emptyBox.lastChild.textContent = " Start the server with python app.py and reload this page.";
      }
    }

    searchInput.addEventListener("input", render);
    teamSelect.addEventListener("change", render);
    sortSelect.addEventListener("change", render);

    loadCatalogue();
  }
})();
