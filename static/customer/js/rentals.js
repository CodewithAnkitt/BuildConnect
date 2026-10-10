document.addEventListener("DOMContentLoaded", function () {

    const rentalCards =
        Array.from(
            document.querySelectorAll(".rental-card")
        );

    const statusTabs =
        document.querySelectorAll(".status-tab");

    const listSearch =
        document.getElementById("listSearch");

    const sortRentals =
        document.getElementById("sortRentals");

    const rentalList =
        document.getElementById("rentalList");

    const noFilterResults =
        document.getElementById("noFilterResults");


    let currentStatus = "all";
    let currentSearch = "";


    /* ================= SEARCH ================= */

    if (listSearch) {

        listSearch.addEventListener(
            "input",
            function () {

                currentSearch =
                    listSearch.value
                        .trim()
                        .toLowerCase();

                filterRentals();

            }
        );

    }


    /* ================= STATUS TABS ================= */

    statusTabs.forEach(function (tab) {

        tab.addEventListener(
            "click",
            function () {

                statusTabs.forEach(
                    function (item) {
                        item.classList.remove("active");
                    }
                );

                tab.classList.add("active");

                currentStatus =
                    tab.dataset.status;

                filterRentals();

            }
        );

    });


    /* ================= FILTER ================= */

    function filterRentals() {

        let visibleCount = 0;

        rentalCards.forEach(
            function (card) {

                const status =
                    card.dataset.status;

                const searchText =
                    (
                        card.dataset.search || ""
                    ).toLowerCase();

                const statusMatch =
                    currentStatus === "all" ||
                    status === currentStatus;

                const searchMatch =
                    currentSearch === "" ||
                    searchText.includes(currentSearch);

                const visible =
                    statusMatch &&
                    searchMatch;

                card.hidden = !visible;

                if (visible) {
                    visibleCount++;
                }

            }
        );


        if (noFilterResults) {

            noFilterResults.style.display =
                visibleCount === 0 &&
                rentalCards.length > 0
                    ? "block"
                    : "none";

        }

    }


    /* ================= SORT ================= */

    if (sortRentals) {

        sortRentals.addEventListener(
            "change",
            function () {

                const value =
                    sortRentals.value;

                const sorted =
                    [...rentalCards];

                sorted.sort(
                    function (a, b) {

                        if (value === "price-high") {

                            return (
                                Number(b.dataset.price) -
                                Number(a.dataset.price)
                            );

                        }

                        if (value === "price-low") {

                            return (
                                Number(a.dataset.price) -
                                Number(b.dataset.price)
                            );

                        }

                        if (value === "oldest") {

                            return (
                                Number(a.dataset.created) -
                                Number(b.dataset.created)
                            );

                        }

                        return (
                            Number(b.dataset.created) -
                            Number(a.dataset.created)
                        );

                    }
                );


                sorted.forEach(
                    function (card) {
                        rentalList.appendChild(card);
                    }
                );

            }
        );

    }


    /* ================= DETAILS MODAL ================= */

    const detailsModal =
        document.getElementById("detailsModal");

    const modalOverlay =
        document.getElementById("modalOverlay");

    const modalClose =
        document.getElementById("modalClose");


    function closeModal() {

        if (detailsModal) {
            detailsModal.classList.remove("show");
        }

        document.body.style.overflow = "";

    }


    document
        .querySelectorAll(".view-details-btn")
        .forEach(
            function (button) {

                button.addEventListener(
                    "click",
                    function () {

                        const card =
                            button.closest(".rental-card");

                        if (!card) {
                            return;
                        }

                        const data =
                            card.querySelector(
                                ".rental-detail-data"
                            );

                        if (!data) {
                            return;
                        }


                        document.getElementById(
                            "modalName"
                        ).textContent =
                            data.dataset.name.trim();


                        document.getElementById(
                            "modalModel"
                        ).textContent =
                            data.dataset.model;


                        document.getElementById(
                            "modalRegistration"
                        ).textContent =
                            data.dataset.registration;


                        document.getElementById(
                            "modalLocation"
                        ).textContent =
                            data.dataset.location;


                        document.getElementById(
                            "modalCapacity"
                        ).textContent =
                            data.dataset.capacity ||
                            "Not specified";


                        document.getElementById(
                            "modalFuel"
                        ).textContent =
                            data.dataset.fuel;


                        document.getElementById(
                            "modalStart"
                        ).textContent =
                            data.dataset.start;


                        document.getElementById(
                            "modalEnd"
                        ).textContent =
                            data.dataset.end;


                        document.getElementById(
                            "modalDays"
                        ).textContent =
                            data.dataset.days;


                        document.getElementById(
                            "modalTotal"
                        ).textContent =
                            data.dataset.total;


                        document.getElementById(
                            "modalStatus"
                        ).textContent =
                            data.dataset.status;


                        detailsModal.classList.add(
                            "show"
                        );

                        document.body.style.overflow =
                            "hidden";

                    }
                );

            }
        );


    if (modalClose) {
        modalClose.addEventListener(
            "click",
            closeModal
        );
    }


    if (modalOverlay) {
        modalOverlay.addEventListener(
            "click",
            closeModal
        );
    }


    document.addEventListener(
        "keydown",
        function (event) {

            if (
                event.key === "Escape" &&
                detailsModal &&
                detailsModal.classList.contains("show")
            ) {

                closeModal();

            }

        }
    );


    /* ================= CANCEL RENTAL ================= */

    function getCookie(name) {

        let cookieValue = null;

        if (document.cookie) {

            const cookies =
                document.cookie.split(";");

            cookies.forEach(
                function (cookie) {

                    cookie =
                        cookie.trim();

                    if (
                        cookie.startsWith(
                            name + "="
                        )
                    ) {

                        cookieValue =
                            decodeURIComponent(
                                cookie.substring(
                                    name.length + 1
                                )
                            );

                    }

                }
            );

        }

        return cookieValue;

    }


    document
        .querySelectorAll(".cancel-rental-btn")
        .forEach(
            function (button) {

                button.addEventListener(
                    "click",
                    async function () {

                        const rentalId =
                            button.dataset.rentalId;

                        if (!rentalId) {
                            return;
                        }


                        const confirmed =
                            window.confirm(
                                "Are you sure you want to cancel this rental?"
                            );


                        if (!confirmed) {
                            return;
                        }


                        const originalText =
                            button.innerHTML;

                        button.disabled = true;

                        button.innerHTML =
                            `
                            <i class="bi bi-hourglass-split"></i>
                            Cancelling...
                            `;


                        try {

                            const response =
                                await fetch(
                                    `/customer/rental/${rentalId}/cancel/`,
                                    {
                                        method: "POST",
                                        headers: {
                                            "X-CSRFToken":
                                                getCookie("csrftoken"),
                                            "X-Requested-With":
                                                "XMLHttpRequest"
                                        }
                                    }
                                );


                            const data =
                                await response.json();


                            if (data.success) {

                                alert(
                                    "Rental cancelled successfully."
                                );

                                window.location.reload();

                            } else {

                                alert(
                                    data.message ||
                                    "Unable to cancel rental."
                                );

                                button.disabled =
                                    false;

                                button.innerHTML =
                                    originalText;

                            }

                        } catch (error) {

                            console.error(
                                "Cancel Rental Error:",
                                error
                            );

                            alert(
                                "Something went wrong while cancelling the rental."
                            );

                            button.disabled =
                                false;

                            button.innerHTML =
                                originalText;

                        }

                    }
                );

            }
        );


    /* ================= MOBILE MENU ================= */

    const menuBtn =
        document.getElementById("menuBtn");

    if (menuBtn) {

        menuBtn.addEventListener(
            "click",
            function () {

                document.body.classList.toggle(
                    "sidebar-open"
                );

            }
        );

    }


    /* ================= LOGOUT ================= */

    const logoutLink =
        document.getElementById("logoutLink");

    if (logoutLink) {

        logoutLink.addEventListener(
            "click",
            function (event) {

                const confirmed =
                    window.confirm(
                        "Are you sure you want to logout?"
                    );

                if (!confirmed) {
                    event.preventDefault();
                }

            }
        );

    }


    /* ================= INITIAL ================= */

    filterRentals();

});