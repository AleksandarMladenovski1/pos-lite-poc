const API = "/api/v1";
let token = localStorage.getItem("pos_token");
let user = JSON.parse(localStorage.getItem("pos_user") || "null");
let cart = [];

const $ = (id) => document.getElementById(id);
async function api(path, opts = {}) {
  const h = { "Content-Type": "application/json", ...(opts.headers || {}) };
  if (token) h.Authorization = `Bearer ${token}`;
  const r = await fetch(API + path, { ...opts, headers: h });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(d.error || r.statusText);
  return d;
}

function showApp() {
  $("login").classList.add("hidden");
  $("app").classList.remove("hidden");
  $("user-lbl").textContent = `${user.name} (${user.role})`;
  if (user.role !== "ADMIN") {
    $("nav-dash").classList.add("hidden");
    document.querySelector('[data-v="pos"]').click();
  } else loadDash();
  loadProducts();
}

$("login-form").onsubmit = async (e) => {
  e.preventDefault();
  try {
    const d = await api("/auth/login", { method: "POST", body: JSON.stringify({ email: $("email").value, password: $("pass").value }) });
    token = d.access_token; user = d.user;
    localStorage.setItem("pos_token", token);
    localStorage.setItem("pos_user", JSON.stringify(user));
    showApp();
  } catch (err) { $("err").textContent = err.message; }
};

$("logout").onclick = () => { token = user = null; localStorage.clear(); location.reload(); };

document.querySelectorAll("[data-v]").forEach((el) => {
  el.onclick = () => {
    document.querySelectorAll("[data-v]").forEach((a) => a.classList.remove("active"));
    el.classList.add("active");
    document.querySelectorAll(".view").forEach((v) => v.classList.add("hidden"));
    $(`v-${el.dataset.v}`).classList.remove("hidden");
    if (el.dataset.v === "dash") loadDash();
    if (el.dataset.v === "pos") renderPos();
    if (el.dataset.v === "sales") loadSales();
  };
});

async function loadDash() {
  const s = await api("/dashboard/summary");
  $("s1").textContent = `$${s.sales_today}`;
  $("s2").textContent = s.transactions_today;
  $("s3").textContent = s.low_stock_count;
  $("s4").textContent = s.total_products;
  const low = await api("/dashboard/low-stock");
  $("low-table").innerHTML = low.map((p) => `<tr><td>${p.name}</td><td>${p.stock_quantity}</td><td>${p.low_stock_threshold}</td></tr>`).join("");
}

let products = [];
async function loadProducts() {
  products = await api("/products");
}

async function renderPos() {
  await loadProducts();
  $("pos-grid").innerHTML = products.map((p) =>
    `<div class="product-card ${p.low_stock ? "low" : ""}" data-id="${p.id}">
      <strong>${p.name}</strong><br>$${p.price} · stock ${p.stock_quantity}</div>`
  ).join("");
  $("pos-grid").querySelectorAll(".product-card").forEach((el) => {
    el.onclick = () => addCart(+el.dataset.id);
  });
  renderCart();
}

function addCart(id) {
  const p = products.find((x) => x.id === id);
  if (!p || p.stock_quantity < 1) return alert("Out of stock");
  const line = cart.find((c) => c.product_id === id);
  if (line) line.quantity++;
  else cart.push({ product_id: id, name: p.name, price: p.price, quantity: 1 });
  renderCart();
}

function renderCart() {
  let total = 0;
  $("cart-lines").innerHTML = cart.map((c, i) => {
    total += c.price * c.quantity;
    return `<div class="cart-item"><span>${c.name} x${c.quantity}</span>
      <button onclick="cart[${i}].quantity--;if(cart[${i}].quantity<=0)cart.splice(${i},1);renderCart()" style="width:auto">-</button></div>`;
  }).join("");
  $("cart-total").textContent = `$${total.toFixed(2)}`;
}

$("checkout").onclick = async () => {
  if (!cart.length) return;
  try {
    await api("/sales", { method: "POST", body: JSON.stringify({ items: cart.map((c) => ({ product_id: c.product_id, quantity: c.quantity })) }) });
    cart = []; alert("Sale complete!"); renderPos();
  } catch (e) { alert(e.message); }
};

async function loadSales() {
  const sales = await api("/sales");
  $("sales-tbl").innerHTML = sales.map((s) => `<tr><td>${s.date.slice(0,16)}</td><td>$${s.total_price}</td></tr>`).join("");
};

if (token && user) showApp();
