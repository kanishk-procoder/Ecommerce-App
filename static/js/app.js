const userRecommendationForm = document.querySelector("#user-recommendation-form");

if (userRecommendationForm) {
    userRecommendationForm.addEventListener("submit", (event) => {
        event.preventDefault();

        const userIdInput = document.querySelector("#user-id");
        const userId = userIdInput.value.trim();

        if (userId) {
            window.location.href = `/recommend/user/${userId}`;
        }
    });
}

const hybridRecommendationForm = document.querySelector("#hybrid-recommendation-form");

if (hybridRecommendationForm) {
    hybridRecommendationForm.addEventListener("submit", (event) => {
        event.preventDefault();

        const userId = document.querySelector("#hybrid-user-id").value.trim();
        const productId = document.querySelector("#hybrid-product-id").value.trim();
        const params = new URLSearchParams();

        if (userId) {
            params.set("user_id", userId);
        }

        if (productId) {
            params.set("product_id", productId);
        }

        window.location.href = `/recommend/hybrid?${params.toString()}`;
    });
}

const billingProduct = document.querySelector("#billing-product");
const billingProductSearch = document.querySelector("#billing-product-search");
const billingSearchCount = document.querySelector("#billing-search-count");
const billingQuantity = document.querySelector("#billing-quantity");
const addBillItemButton = document.querySelector("#add-bill-item");
const saveBillButton = document.querySelector("#save-bill");
const billItemsContainer = document.querySelector("#bill-items");
const billCount = document.querySelector("#bill-count");
const billSubtotal = document.querySelector("#bill-subtotal");
const billTax = document.querySelector("#bill-tax");
const billTotal = document.querySelector("#bill-total");
const billingMessage = document.querySelector("#billing-message");
const billingAddons = document.querySelector("#billing-addons");
let billItems = [];

const formatCurrency = (value) => `Rs. ${value.toFixed(2)}`;

function filterBillingProducts() {
    if (!billingProduct || !billingProductSearch) {
        return;
    }

    const query = billingProductSearch.value.trim().toLowerCase();
    let visibleCount = 0;
    let firstVisibleOption = null;

    Array.from(billingProduct.options).forEach((option) => {
        const searchableText = [
            option.dataset.name,
            option.dataset.category,
            option.dataset.brand,
            option.textContent,
        ].join(" ").toLowerCase();
        const isMatch = searchableText.includes(query);

        option.hidden = !isMatch;

        if (isMatch) {
            visibleCount += 1;
            firstVisibleOption = firstVisibleOption || option;
        }
    });

    if (firstVisibleOption) {
        billingProduct.value = firstVisibleOption.value;
    }

    if (billingSearchCount) {
        billingSearchCount.textContent = `${visibleCount} product${visibleCount === 1 ? "" : "s"} found`;
    }
}

function renderBill() {
    if (!billItemsContainer) {
        return;
    }

    if (billItems.length === 0) {
        billItemsContainer.innerHTML = '<p class="muted">No items added yet.</p>';
    } else {
        billItemsContainer.innerHTML = billItems.map((item, index) => `
            <div class="bill-line">
                <div>
                    <strong>${item.name}</strong>
                    <span>${item.quantity} x ${formatCurrency(item.price)}</span>
                </div>
                <div>
                    <strong>${formatCurrency(item.quantity * item.price)}</strong>
                    <button type="button" data-remove-index="${index}">Remove</button>
                </div>
            </div>
        `).join("");
    }

    const subtotal = billItems.reduce((total, item) => total + item.price * item.quantity, 0);
    const tax = subtotal * 0.05;
    const total = subtotal + tax;

    billCount.textContent = `${billItems.length} item${billItems.length === 1 ? "" : "s"}`;
    billSubtotal.textContent = formatCurrency(subtotal);
    billTax.textContent = formatCurrency(tax);
    billTotal.textContent = formatCurrency(total);
}

if (addBillItemButton && billingProduct && billingQuantity) {
    addBillItemButton.addEventListener("click", () => {
        const selected = billingProduct.selectedOptions[0];

        if (!selected || selected.hidden) {
            billingMessage.textContent = "Search did not match any product.";
            return;
        }

        const productId = Number(selected.value);
        const quantity = Number(billingQuantity.value);
        const stock = Number(selected.dataset.stock);
        const existing = billItems.find((item) => item.product_id === productId);

        if (!quantity || quantity < 1) {
            billingMessage.textContent = "Quantity must be at least 1.";
            return;
        }

        if (existing && existing.quantity + quantity > stock) {
            billingMessage.textContent = `Only ${stock} units available for ${selected.dataset.name}.`;
            return;
        }

        if (!existing && quantity > stock) {
            billingMessage.textContent = `Only ${stock} units available for ${selected.dataset.name}.`;
            return;
        }

        if (existing) {
            existing.quantity += quantity;
        } else {
            billItems.push({
                product_id: productId,
                name: selected.dataset.name,
                price: Number(selected.dataset.price),
                stock,
                quantity,
            });
        }

        billingMessage.textContent = "";
        renderBill();
    });
}

if (billingProductSearch) {
    billingProductSearch.addEventListener("input", filterBillingProducts);
}

async function loadBillingAddons() {
    if (!billingProduct || !billingAddons) {
        return;
    }

    const selected = billingProduct.selectedOptions[0];
    if (!selected || selected.hidden) {
        billingAddons.innerHTML = '<p class="muted">No product selected.</p>';
        return;
    }

    const response = await fetch(`/api/recommend/purchase/product/${selected.value}`);
    const addons = await response.json();

    if (!addons.length) {
        billingAddons.innerHTML = '<p class="muted">No add-ons found for this product yet.</p>';
        return;
    }

    billingAddons.innerHTML = addons.slice(0, 4).map((product) => `
        <button
            type="button"
            class="addon-button"
            data-addon-id="${product.product_id}"
            data-addon-name="${product.name}"
        >
            ${product.name}
        </button>
    `).join("");
}

if (billingProduct) {
    billingProduct.addEventListener("change", loadBillingAddons);
}

if (billingAddons) {
    billingAddons.addEventListener("click", (event) => {
        const addonId = event.target.dataset.addonId;

        if (!addonId || !billingProduct) {
            return;
        }

        const option = Array.from(billingProduct.options).find((item) => item.value === addonId);
        if (option) {
            billingProduct.value = option.value;
            billingQuantity.value = "1";
            billingProductSearch.value = option.dataset.name;
            filterBillingProducts();
            loadBillingAddons();
        }
    });
}

if (billItemsContainer) {
    billItemsContainer.addEventListener("click", (event) => {
        const removeIndex = event.target.dataset.removeIndex;

        if (removeIndex !== undefined) {
            billItems.splice(Number(removeIndex), 1);
            renderBill();
        }
    });
}

if (saveBillButton) {
    saveBillButton.addEventListener("click", async () => {
        if (billItems.length === 0) {
            billingMessage.textContent = "Add at least one product before saving.";
            return;
        }

        saveBillButton.disabled = true;
        billingMessage.textContent = "Saving bill...";

        const response = await fetch("/api/billing", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                customer_name: document.querySelector("#billing-customer-name").value,
                customer_phone: document.querySelector("#billing-customer-phone").value,
                customer_email: document.querySelector("#billing-customer-email").value,
                user_id: document.querySelector("#billing-user-id").value || 0,
                items: billItems.map((item) => ({
                    product_id: item.product_id,
                    quantity: item.quantity,
                })),
            }),
        });

        const result = await response.json();
        saveBillButton.disabled = false;

        if (!response.ok) {
            billingMessage.textContent = result.error || "Unable to save bill.";
            return;
        }

        billingMessage.innerHTML = `Bill #${result.bill.bill_id} saved. Total: ${formatCurrency(result.bill.grand_total)} <a href="/bill/${result.bill.bill_id}">View invoice</a>`;
        billItems = [];
        renderBill();
    });
}

renderBill();
filterBillingProducts();
loadBillingAddons();

const catalogSearch = document.querySelector("#catalog-search");
const catalogCategory = document.querySelector("#catalog-category");
const catalogBrand = document.querySelector("#catalog-brand");
const catalogCards = document.querySelectorAll(".catalog-card");

function filterCatalog() {
    const query = (catalogSearch?.value || "").toLowerCase();
    const category = (catalogCategory?.value || "").toLowerCase();
    const brand = (catalogBrand?.value || "").toLowerCase();

    catalogCards.forEach((card) => {
        const matchesQuery = [card.dataset.name, card.dataset.category, card.dataset.brand]
            .join(" ")
            .includes(query);
        const matchesCategory = !category || card.dataset.category === category;
        const matchesBrand = !brand || card.dataset.brand === brand;

        card.hidden = !(matchesQuery && matchesCategory && matchesBrand);
    });
}

[catalogSearch, catalogCategory, catalogBrand].forEach((control) => {
    if (control) {
        control.addEventListener("input", filterCatalog);
        control.addEventListener("change", filterCatalog);
    }
});

const syncDataButton = document.querySelector("#sync-data-button");
const syncMessage = document.querySelector("#sync-message");

if (syncDataButton) {
    syncDataButton.addEventListener("click", async () => {
        syncDataButton.disabled = true;
        syncMessage.textContent = "Updating recommendation dataset...";

        const response = await fetch("/sync-data", { method: "POST" });
        const result = await response.json();

        syncDataButton.disabled = false;
        syncMessage.textContent = result.message || "Dataset updated.";
    });
}
