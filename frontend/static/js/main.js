/* ==========================================================================
   CaptureMoments - Interactive Frontend JavaScript
   ========================================================================== */

document.addEventListener("DOMContentLoaded", function () {
  // 1. Mobile Navigation Menu Toggle
  const navToggle = document.getElementById("navToggle");
  const primaryNav = document.getElementById("primaryNav");

  if (navToggle && primaryNav) {
    navToggle.addEventListener("click", function () {
      const isOpen = primaryNav.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", String(isOpen));
    });

    // Close menu when clicking a link on mobile
    primaryNav.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", function () {
        primaryNav.classList.remove("open");
        navToggle.setAttribute("aria-expanded", "false");
      });
    });
  }

  // 2. Dismissible Flash Messages
  document.querySelectorAll(".flash-close").forEach(function (btn) {
    btn.addEventListener("click", function () {
      const alertBox = btn.closest(".flash-alert");
      if (alertBox) {
        alertBox.remove();
      }
    });
  });

  // 3. Lightbox Modal for Gallery & Home Showcase Photos
  const lightbox = document.getElementById("lightboxModal");
  const lightboxImg = document.getElementById("lightboxImage");
  const lightboxTitle = document.getElementById("lightboxTitle");
  const lightboxMeta = document.getElementById("lightboxMeta");
  const lightboxClose = document.getElementById("lightboxClose");
  const lightboxBackdrop = document.getElementById("lightboxBackdrop");

  function openLightbox(trigger) {
    if (!lightbox) return;
    lightboxImg.src = trigger.dataset.image || "";
    lightboxImg.alt = trigger.dataset.title || "Gallery preview";
    lightboxTitle.textContent = trigger.dataset.title || "";
    lightboxMeta.textContent = trigger.dataset.meta || "";
    lightbox.classList.add("open");
    lightbox.setAttribute("aria-hidden", "false");
  }

  function closeLightbox() {
    if (!lightbox) return;
    lightbox.classList.remove("open");
    lightbox.setAttribute("aria-hidden", "true");
  }

  document.querySelectorAll(".js-lightbox-trigger").forEach(function (card) {
    card.addEventListener("click", function () {
      openLightbox(card);
    });
    card.addEventListener("keydown", function (event) {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        openLightbox(card);
      }
    });
  });

  if (lightboxClose) lightboxClose.addEventListener("click", closeLightbox);
  if (lightboxBackdrop) lightboxBackdrop.addEventListener("click", closeLightbox);
  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") closeLightbox();
  });

  // 4. Instant Gallery Filtering on /gallery
  const filterButtons = document.querySelectorAll(".js-gallery-filter");
  const galleryGrid = document.getElementById("galleryGrid");
  const galleryEmpty = document.getElementById("galleryEmpty");

  if (filterButtons.length && galleryGrid) {
    const cards = galleryGrid.querySelectorAll(".gallery-card");

    filterButtons.forEach(function (btn) {
      btn.addEventListener("click", function (event) {
        // Keep filtering smooth on the client when all cards are loaded
        const selected = btn.dataset.filter;
        const hasAllCategories = Array.from(cards).some(
          (c) => c.dataset.category !== selected
        );

        // If user arrived via a filtered server URL (?category=events), let link reload all
        if (selected === "all" && window.location.search.includes("category=")) {
          return;
        }

        if (hasAllCategories || selected === "all") {
          event.preventDefault();
          filterButtons.forEach((b) => b.classList.remove("active"));
          btn.classList.add("active");

          let visibleCount = 0;
          cards.forEach(function (card) {
            const matches =
              selected === "all" || card.dataset.category === selected;
            card.classList.toggle("hidden", !matches);
            if (matches) visibleCount += 1;
          });

          if (galleryEmpty) {
            galleryEmpty.classList.toggle("hidden", visibleCount > 0);
          }
        }
      });
    });
  }

  // 5. Photographer Live Search on /photographers
  const searchInput = document.getElementById("photographerSearch");
  const profilesList = document.getElementById("profilesList");
  const profilesEmpty = document.getElementById("profilesEmpty");

  if (searchInput && profilesList) {
    const profileCards = profilesList.querySelectorAll(".profile-detail-card");
    searchInput.addEventListener("input", function () {
      const query = searchInput.value.trim().toLowerCase();
      let matchesCount = 0;

      profileCards.forEach(function (card) {
        const haystack = card.dataset.search || "";
        const isMatch = haystack.includes(query);
        card.classList.toggle("hidden", !isMatch);
        if (isMatch) matchesCount += 1;
      });

      if (profilesEmpty) {
        profilesEmpty.classList.toggle("hidden", matchesCount > 0);
      }
    });
  }

  // 6. Booking Form Live Price Estimator on /booking
  const photographerSelect = document.getElementById("photographer_id");
  const durationSelect = document.getElementById("duration_hours");
  const summaryPhotographer = document.getElementById("summaryPhotographer");
  const summaryRate = document.getElementById("summaryRate");
  const summaryHours = document.getElementById("summaryHours");
  const summaryTotal = document.getElementById("summaryTotal");

  function updateBookingEstimate() {
    if (!photographerSelect || !durationSelect) return;

    const selectedOption =
      photographerSelect.options[photographerSelect.selectedIndex];
    const rate = Number(selectedOption?.dataset.rate || 0);
    const hours = Number(durationSelect.value || 2);
    const name = selectedOption && selectedOption.value
      ? selectedOption.text.split(" (")[0]
      : "Not selected";

    if (summaryPhotographer) summaryPhotographer.textContent = name;
    if (summaryRate) summaryRate.textContent = `$${rate}/hr`;
    if (summaryHours) {
      summaryHours.textContent = `${hours} ${hours === 1 ? "hour" : "hours"}`;
    }
    if (summaryTotal) summaryTotal.textContent = `$${rate * hours}`;
  }

  if (photographerSelect && durationSelect) {
    photographerSelect.addEventListener("change", updateBookingEstimate);
    durationSelect.addEventListener("change", updateBookingEstimate);
    updateBookingEstimate();
  }

  // 7. Login / Register Tab Switcher on /auth
  const authTabs = document.querySelectorAll(".js-auth-tab");
  const loginPanel = document.getElementById("panel-login");
  const registerPanel = document.getElementById("panel-register");

  if (authTabs.length && loginPanel && registerPanel) {
    authTabs.forEach(function (tab) {
      tab.addEventListener("click", function () {
        const target = tab.dataset.tab;
        authTabs.forEach(function (t) {
          const isActive = t.dataset.tab === target;
          t.classList.toggle("active", isActive);
          t.setAttribute("aria-selected", String(isActive));
        });

        loginPanel.classList.toggle("hidden", target !== "login");
        registerPanel.classList.toggle("hidden", target !== "register");
      });
    });
  }

  // Client-side password match check for smoother UX
  const registerForm = document.getElementById("registerForm");
  if (registerForm) {
    registerForm.addEventListener("submit", function (event) {
      const pw = document.getElementById("reg_password")?.value || "";
      const confirmPw = document.getElementById("reg_confirm")?.value || "";
      if (pw !== confirmPw) {
        event.preventDefault();
        alert("Passwords do not match. Please re-enter them.");
      }
    });
  }

  // 8. FAQ Accordion on /contact
  document.querySelectorAll(".js-faq-toggle").forEach(function (btn) {
    btn.addEventListener("click", function () {
      const item = btn.closest(".faq-item");
      if (item) {
        item.classList.toggle("open");
      }
    });
  });
});
