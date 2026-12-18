
document.addEventListener("DOMContentLoaded", () => {
    /* =========================
       MOBILE SIDEBAR
    ========================== */

    const menuBtn = document.querySelector(".mobile-menu-btn");
    const sidebar = document.querySelector(".sidebar");
    const mainContent = document.querySelector(".main-content");

    if (menuBtn && sidebar) {
        menuBtn.setAttribute("aria-expanded", "false");

        menuBtn.addEventListener("click", () => {
            const isOpen = sidebar.classList.toggle("mobile-open");
            menuBtn.setAttribute("aria-expanded", String(isOpen));
        });

        document.addEventListener("click", event => {
            if (
                window.innerWidth <= 1000 &&
                sidebar.classList.contains("mobile-open") &&
                !sidebar.contains(event.target) &&
                !menuBtn.contains(event.target)
            ) {
                sidebar.classList.remove("mobile-open");
                menuBtn.setAttribute("aria-expanded", "false");
            }
        });

        sidebar.querySelectorAll("a").forEach(link => {
            link.addEventListener("click", () => {
                sidebar.classList.remove("mobile-open");
                menuBtn.setAttribute("aria-expanded", "false");
            });
        });
    }

    /* =========================
       TOAST
    ========================== */

    let toastTimer;

    function showToast(message) {
        document.querySelector(".toast")?.remove();
        clearTimeout(toastTimer);

        const toast = document.createElement("div");
        toast.className = "toast";
        toast.setAttribute("role", "status");
        toast.setAttribute("aria-live", "polite");
        toast.textContent = message;

        document.body.appendChild(toast);

        requestAnimationFrame(() => {
            toast.classList.add("show");
        });

        toastTimer = setTimeout(() => {
            toast.classList.remove("show");

            setTimeout(() => toast.remove(), 300);
        }, 2800);
    }

    /* =========================
       SEARCH ORDERS + MATERIALS
    ========================== */

    const searchInput = document.getElementById("searchInput");

    if (searchInput) {
        const searchableRows = Array.from(
            document.querySelectorAll(".searchable-row")
        );

        const materialsList = document.querySelector(".materials-list");
        const originalEmptyMessage = materialsList
            ? materialsList.querySelector("p")
            : null;

        const noResults = document.createElement("p");
        noResults.className = "search-no-results";
        noResults.textContent = "No matching orders or materials found.";
        noResults.hidden = true;

        if (materialsList) {
            materialsList.appendChild(noResults);
        }

        function filterDashboard() {
            const query = searchInput.value.trim().toLowerCase();
            let matches = 0;

            searchableRows.forEach(row => {
                const text = row.textContent.toLowerCase();
                const isMatch = !query || text.includes(query);

                row.hidden = !isMatch;

                row.classList.toggle(
                    "search-match",
                    Boolean(query && isMatch)
                );

                if (isMatch) {
                    matches++;
                }
            });

            noResults.hidden = !(query && matches === 0);

            if (originalEmptyMessage) {
                originalEmptyMessage.hidden = Boolean(query);
            }
        }

        searchInput.addEventListener("input", filterDashboard);

        searchInput.addEventListener("keydown", event => {
            if (event.key === "Escape") {
                searchInput.value = "";
                filterDashboard();
                searchInput.blur();
            }
        });
    }

    /* =========================
       CTRL + K SEARCH SHORTCUT
    ========================== */

    document.addEventListener("keydown", event => {
        if (
            (event.ctrlKey || event.metaKey) &&
            event.key.toLowerCase() === "k"
        ) {
            event.preventDefault();
            searchInput?.focus();
        }
    });

    /* =========================
       REMOVE DEMO INTERACTIONS
    ========================== */

    // Only attach notifications to a real notification button.
    // Do not display a hardcoded pending-order count.
    const notificationBtn = document.querySelector(".notification-btn");

    if (notificationBtn) {
        notificationBtn.addEventListener("click", () => {
            showToast("Open Orders to review your pending requests.");
        });
    }

    // Avoid fake order actions. Real order management belongs
    // on the Seller Orders page.
    document.querySelectorAll(".more-btn").forEach(button => {
        button.addEventListener("click", event => {
            event.preventDefault();
            showToast("Manage this order from the Orders page.");
        });
    });

    /* =========================
       PROFILE NAVIGATION
    ========================== */

    const profile = document.querySelector(".nav-profile");

    if (profile) {
        profile.style.cursor = "pointer";
        profile.setAttribute("role", "link");
        profile.setAttribute("tabindex", "0");
        profile.setAttribute("aria-label", "Open seller profile");

        function openProfile() {
            const profileLink = document.querySelector(
                '.sidebar-nav a[href*="seller/profile"]'
            );

            if (profileLink) {
                window.location.href = profileLink.href;
            }
        }

        profile.addEventListener("click", openProfile);

        profile.addEventListener("keydown", event => {
            if (event.key === "Enter" || event.key === " ") {
                event.preventDefault();
                openProfile();
            }
        });
    }

    /* =========================
       STAT CARD ANIMATION
    ========================== */

    const reduceMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    if (!reduceMotion) {
        document.querySelectorAll(".stat-card").forEach((card, index) => {
            card.style.opacity = "0";
            card.style.transform = "translateY(12px)";

            setTimeout(() => {
                card.style.transition =
                    "opacity .4s ease, transform .4s ease";
                card.style.opacity = "1";
                card.style.transform = "translateY(0)";
            }, 70 + index * 80);
        });

        /* =========================
           BAR ANIMATION
        ========================== */

        document.querySelectorAll(".bar").forEach((bar, index) => {
            const finalHeight = bar.style.height;

            bar.style.height = "0";

            setTimeout(() => {
                bar.style.transition =
                    "height .7s cubic-bezier(.2,.8,.2,1)";
                bar.style.height = finalHeight;
            }, 300 + index * 80);
        });
    }

    /* =========================
       MATERIAL ROW HOVER
    ========================== */

    document.querySelectorAll(".material-row").forEach(row => {
        row.addEventListener("mouseenter", () => {
            row.style.background = "#fffaf4";
        });

        row.addEventListener("mouseleave", () => {
            row.style.background = "";
        });
    });
});
