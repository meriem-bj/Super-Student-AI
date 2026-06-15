// script.js
// Petites interactions côté frontend pour Super Student AI

document.addEventListener("DOMContentLoaded", () => {
    const form = document.querySelector(".card-form");
    const submitBtn = document.getElementById("submit-btn");

    if (form && submitBtn) {
        form.addEventListener("submit", (e) => {
            const nomProjet = form.querySelector("#nom_projet");
            const description = form.querySelector("#description");

            // Vérification basique côté client avant envoi
            if (!nomProjet.value.trim() || !description.value.trim()) {
                return; // laisser le navigateur afficher "required"
            }

            // Affiche un indicateur de chargement pendant l'appel à Claude
            const btnText = submitBtn.querySelector(".btn-text");
            const btnSpinner = submitBtn.querySelector(".btn-spinner");

            if (btnText && btnSpinner) {
                btnText.textContent = "Analyse en cours avec Claude...";
                btnSpinner.hidden = false;
            }

            submitBtn.disabled = true;
        });
    }

    // Auto-masquage des messages flash après quelques secondes
    const flashes = document.querySelectorAll(".flash");
    flashes.forEach((flash) => {
        setTimeout(() => {
            flash.style.transition = "opacity 0.5s ease";
            flash.style.opacity = "0";
            setTimeout(() => flash.remove(), 500);
        }, 6000);
    });
});
