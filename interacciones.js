(() => {
  const body = document.body;
  const headerSearch = document.querySelector("#buscar-cabecera");
  const catalog = document.querySelector("#catalogo");
  const catalogSearch = document.querySelector("#buscar-producto");
  const filterBar = document.querySelector("#filtros-categorias");
  const resultLabel = document.querySelector("#resultado-catalogo");
  const cards = [...document.querySelectorAll(".tarjeta")];

  if (cards.length && filterBar && resultLabel) {
    const categories = [...new Set(cards.map((card) => card.querySelector(".categoria")?.textContent.trim()).filter(Boolean))];
    let activeCategory = new URLSearchParams(location.search).get("categoria") || "Todas";
    const initialQuery = new URLSearchParams(location.search).get("q") || "";

    if (headerSearch) headerSearch.value = initialQuery;
    if (catalogSearch) catalogSearch.value = initialQuery;

    const filters = ["Todas", ...categories].map((category) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "filtro-categoria";
      button.textContent = category;
      button.dataset.filtro = category;
      filterBar.append(button);
      return button;
    });

    const updateCatalog = () => {
      const query = (catalogSearch?.value || headerSearch?.value || "").trim().toLocaleLowerCase("es");
      let visible = 0;
      cards.forEach((card) => {
        const category = card.querySelector(".categoria")?.textContent.trim() || "";
        const matchCategory = activeCategory === "Todas" || category === activeCategory;
        const matchQuery = card.textContent.toLocaleLowerCase("es").includes(query);
        const show = matchCategory && matchQuery;
        card.hidden = !show;
        if (show) visible += 1;
      });
      filters.forEach((button) => button.setAttribute("aria-pressed", String(button.dataset.filtro === activeCategory)));
      resultLabel.textContent = visible === 0
        ? "No hay productos con esos filtros."
        : visible === 1 ? "1 producto" : `${visible} productos`;
    };

    filters.forEach((button) => button.addEventListener("click", () => {
      activeCategory = button.dataset.filtro;
      updateCatalog();
    }));

    document.querySelectorAll("[data-categoria]").forEach((link) => link.addEventListener("click", (event) => {
      const requested = link.dataset.categoria;
      if (!requested || !catalog) return;
      event.preventDefault();
      activeCategory = requested;
      updateCatalog();
      catalog.scrollIntoView({ behavior: "smooth", block: "start" });
    }));

    if (headerSearch && catalogSearch) {
      headerSearch.addEventListener("input", () => {
        catalogSearch.value = headerSearch.value;
        updateCatalog();
      });
      catalogSearch.addEventListener("input", () => {
        headerSearch.value = catalogSearch.value;
        updateCatalog();
      });
    } else {
      catalogSearch?.addEventListener("input", updateCatalog);
    }

    if (!categories.includes(activeCategory)) activeCategory = "Todas";
    updateCatalog();
  }

  document.querySelectorAll(".selector-unidades").forEach((selector) => {
    const input = selector.querySelector("input[type=number]");
    selector.querySelectorAll("[data-cambio]").forEach((button) => button.addEventListener("click", () => {
      const min = Number(input.min || 1);
      const max = Number(input.max || 99);
      input.value = Math.max(min, Math.min(max, Number(input.value || min) + Number(button.dataset.cambio)));
      input.dispatchEvent(new Event("change", { bubbles: true }));
    }));
  });

  document.querySelectorAll(".favorito").forEach((button) => {
    const key = "umbral-favoritos";
    const readFavorites = () => {
      try { return JSON.parse(localStorage.getItem(key) || "[]"); }
      catch { return []; }
    };
    const drawState = () => {
      const active = readFavorites().includes(button.dataset.favorito);
      button.setAttribute("aria-pressed", String(active));
      button.textContent = active ? "♥" : "♡";
    };
    drawState();
    button.addEventListener("click", () => {
      const favorites = readFavorites();
      const id = button.dataset.favorito;
      const next = favorites.includes(id) ? favorites.filter((item) => item !== id) : [...favorites, id];
      localStorage.setItem(key, JSON.stringify(next));
      drawState();
    });
  });

  document.querySelectorAll(".aviso[role=status]").forEach((notice) => {
    if (notice.textContent.includes("Añadido al carrito")) {
      notice.classList.add("aviso-anadido");
      window.setTimeout(() => notice.classList.add("aviso-se-va"), 4200);
    }
  });

  body.classList.add("js-listo");
  if ("IntersectionObserver" in window) {
    const reveal = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("visible");
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });
    document.querySelectorAll("[data-reveal]").forEach((item) => reveal.observe(item));
  } else {
    document.querySelectorAll("[data-reveal]").forEach((item) => item.classList.add("visible"));
  }
})();
