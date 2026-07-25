/**
 * main.js
 * -------
 * Small, dependency-free UX enhancements used across every page:
 *  - Auto-initialize and auto-dismiss Bootstrap toast notifications
 *  - Show a loading spinner during page navigation (links + form submits)
 *  - Enable Bootstrap's built-in client-side validation styling
 *    (server-side validation in Flask/WTForms remains the source of truth)
 */

document.addEventListener("DOMContentLoaded", function () {
    initToasts();
    initPageLoader();
    initBootstrapValidationStyling();
});

/**
 * Initialize every Bootstrap toast on the page and auto-dismiss it after
 * a few seconds so flash messages don't linger forever.
 */
function initToasts() {
    var toastElements = document.querySelectorAll(".toast");
    toastElements.forEach(function (toastEl) {
        var toast = new bootstrap.Toast(toastEl, { delay: 4500 });
        toast.show();
    });
}

/**
 * Show a full-page spinner briefly while navigating between pages or
 * submitting a form, so the interface never feels unresponsive on a
 * slower connection.
 */
function initPageLoader() {
    var loader = document.getElementById("pageLoader");
    if (!loader) return;

    // Show the loader on any internal link click (skips anchors, modals,
    // and links that intentionally open in a new tab).
    document.querySelectorAll("a").forEach(function (link) {
        var href = link.getAttribute("href");
        var isInternal = href && !href.startsWith("#") && !href.startsWith("http") && link.target !== "_blank";
        var opensModal = link.hasAttribute("data-bs-toggle");

        if (isInternal && !opensModal) {
            link.addEventListener("click", function () {
                loader.classList.remove("d-none");
            });
        }
    });

    // Show the loader on regular (non-AJAX) form submissions.
    document.querySelectorAll("form").forEach(function (form) {
        form.addEventListener("submit", function () {
            if (form.checkValidity()) {
                loader.classList.remove("d-none");
            }
        });
    });

    // Hide the loader if the user navigates back via browser history.
    window.addEventListener("pageshow", function () {
        loader.classList.add("d-none");
    });
}

/**
 * Adds Bootstrap's `was-validated` class to forms on submit so built-in
 * `:invalid` / `:valid` field styling appears immediately for required
 * fields, alongside the authoritative server-side WTForms validation.
 */
function initBootstrapValidationStyling() {
    var forms = document.querySelectorAll("form[novalidate]");
    forms.forEach(function (form) {
        form.addEventListener("submit", function (event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add("was-validated");
        });
    });
}
