const catalogueCards = [...document.querySelectorAll("[data-product-category]")];
const catalogueFilters = [...document.querySelectorAll("[data-category]")];
const catalogueSearch = document.querySelector("[data-catalogue-search]");
const catalogueCount = document.querySelector("[data-catalogue-count]");
const catalogueEmpty = document.querySelector("[data-catalogue-empty]");
const catalogueItalian = document.documentElement.lang === "it";
const catalogueCategories = new Set(["all", "panels", "inverters", "batteries", "mounting", "cables", "monitoring"]);
const categoryParam = new URLSearchParams(location.search).get("category");
let catalogueCategory = catalogueCategories.has(categoryParam) ? categoryParam : "all";

function filterCatalogue() {
  const query = (catalogueSearch?.value || "").trim().toLocaleLowerCase();
  let visible = 0;
  catalogueCards.forEach((card) => {
    const matchesCategory = catalogueCategory === "all" || card.dataset.productCategory === catalogueCategory;
    const matchesSearch = card.dataset.productSearch.toLocaleLowerCase().includes(query);
    card.hidden = !matchesCategory || !matchesSearch;
    if (!card.hidden) visible += 1;
  });
  catalogueFilters.forEach((button) => {
    const active = button.dataset.category === catalogueCategory;
    button.classList.toggle("active", active);
    button.setAttribute("aria-pressed", String(active));
  });
  if (catalogueCount) catalogueCount.textContent = catalogueItalian
    ? `${visible} ${visible === 1 ? "prodotto" : "prodotti"}`
    : `${visible} ${visible === 1 ? "product" : "products"}`;
  if (catalogueEmpty) catalogueEmpty.hidden = visible !== 0;
}

catalogueFilters.forEach((button) => button.addEventListener("click", () => {
  catalogueCategory = button.dataset.category;
  filterCatalogue();
}));
catalogueSearch?.addEventListener("input", filterCatalogue);
document.querySelector("[data-catalogue-reset]")?.addEventListener("click", () => {
  catalogueCategory = "all";
  if (catalogueSearch) catalogueSearch.value = "";
  filterCatalogue();
  catalogueFilters[0]?.focus();
});
if (catalogueCards.length) filterCatalogue();
