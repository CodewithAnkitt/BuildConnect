document.addEventListener("DOMContentLoaded", () => {
    // ========================================
    // MOBILE SIDEBAR
    // ========================================

    const menuBtn = document.getElementById("menuBtn");
    const sidebar = document.getElementById("sidebar");

    if (menuBtn && sidebar) {
        menuBtn.addEventListener("click", () => {
            sidebar.classList.toggle("open");
        });

        document.addEventListener("click", (event) => {
            if (
                window.innerWidth <= 760 &&
                sidebar.classList.contains("open") &&
                !sidebar.contains(event.target) &&
                !menuBtn.contains(event.target)
            ) {
                sidebar.classList.remove("open");
            }
        });
    }

    // ========================================
    // QUICK ACTIONS
    // ========================================

    document.querySelectorAll("[data-scroll]").forEach((button) => {
        button.addEventListener("click", () => {
            const target = document.querySelector(button.dataset.scroll);

            if (!target) return;

            target.scrollIntoView({
                behavior: "smooth",
                block: "center"
            });

            setTimeout(() => {
                const input =
                    button.dataset.scroll === "#passwordSection"
                        ? document.getElementById("currentPassword")
                        : document.getElementById("firstName");

                if (input) {
                    input.focus();
                }
            }, 350);
        });
    });

    // ========================================
    // SHOW / HIDE PASSWORD
    // ========================================

    document.querySelectorAll(".password-eye").forEach((button) => {
        button.addEventListener("click", () => {
            const input = document.getElementById(
                button.dataset.target
            );

            const icon = button.querySelector("i");

            if (!input || !icon) return;

            const showPassword = input.type === "password";

            input.type = showPassword ? "text" : "password";

            icon.classList.toggle(
                "fa-eye",
                !showPassword
            );

            icon.classList.toggle(
                "fa-eye-slash",
                showPassword
            );

            button.setAttribute(
                "aria-label",
                showPassword
                    ? "Hide password"
                    : "Show password"
            );
        });
    });

    // ========================================
    // PROFILE FORM VALIDATION
    // ========================================

    const profileForm = document.getElementById("profileForm");
    const saveButton = document.getElementById("saveProfileBtn");

    if (profileForm && saveButton) {
        profileForm.addEventListener("submit", (event) => {
            if (!profileForm.checkValidity()) {
                event.preventDefault();
                profileForm.reportValidity();
                return;
            }

            // Allow Django to receive the actual form submission.
            saveButton.disabled = true;

            saveButton.innerHTML = `
                <i class="fa-solid fa-spinner fa-spin"></i>
                Saving...
            `;
        });
    }

    // ========================================
    // PASSWORD CONFIRMATION
    // ========================================

    const passwordForm = document.getElementById("passwordForm");
    const newPassword = document.getElementById("newPassword");
    const confirmPassword = document.getElementById("confirmPassword");

    if (passwordForm && newPassword && confirmPassword) {
        passwordForm.addEventListener("submit", (event) => {
            if (newPassword.value !== confirmPassword.value) {
                event.preventDefault();

                confirmPassword.setCustomValidity(
                    "The new passwords do not match."
                );

                confirmPassword.reportValidity();
                confirmPassword.focus();

                return;
            }

            confirmPassword.setCustomValidity("");
        });

        confirmPassword.addEventListener("input", () => {
            confirmPassword.setCustomValidity("");
        });

        newPassword.addEventListener("input", () => {
            confirmPassword.setCustomValidity("");
        });
    }
});