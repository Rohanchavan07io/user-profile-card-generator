(function () {
  "use strict";

  const NAME_MAX = 50;
  const BIO_MAX = 300;

  const form = document.getElementById("profile-form");
  const nameInput = document.getElementById("name-input");
  const bioInput = document.getElementById("bio-input");
  const imageUrlInput = document.getElementById("image-url-input");
  const submitBtn = document.getElementById("submit-btn");
  const resetBtn = document.getElementById("reset-btn");
  const loadSampleBtn = document.getElementById("load-sample-btn");

  const nameCounter = document.getElementById("name-counter");
  const bioCounter = document.getElementById("bio-counter");
  const nameError = document.getElementById("name-error");
  const bioError = document.getElementById("bio-error");
  const imageUrlError = document.getElementById("image-url-error");
  const feedbackBanner = document.getElementById("feedback-banner");

  const emptyState = document.getElementById("empty-state");
  const cardContainer = document.getElementById("card-container");

  function isSafeHttpUrl(rawUrl) {
    try {
      const parsed = new URL(rawUrl);
      return parsed.protocol === "http:" || parsed.protocol === "https:";
    } catch (_err) {
      return false;
    }
  }

  function getInitials(name) {
    const parts = name.trim().split(/\s+/).filter(Boolean);
    if (parts.length === 0) return "?";
    if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
    return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
  }

  function updateCounters() {
    const nameLen = nameInput.value.trim().length;
    nameCounter.textContent = `${nameLen} / ${NAME_MAX}`;
    nameCounter.classList.toggle("over", nameLen > NAME_MAX);

    const bioLen = bioInput.value.trim().length;
    bioCounter.textContent = `${bioLen} / ${BIO_MAX}`;
    bioCounter.classList.toggle("over", bioLen > BIO_MAX);
  }

  function clearFieldErrors() {
    [nameError, bioError, imageUrlError].forEach((el) => {
      el.textContent = "";
      el.classList.add("hidden");
    });
  }

  function showFieldErrors(errors) {
    if (!errors || typeof errors !== "object") return;
    if (errors.name) {
      nameError.textContent = errors.name;
      nameError.classList.remove("hidden");
    }
    if (errors.bio) {
      bioError.textContent = errors.bio;
      bioError.classList.remove("hidden");
    }
    if (errors.image_url) {
      imageUrlError.textContent = errors.image_url;
      imageUrlError.classList.remove("hidden");
    }
  }

  function showFeedback(type, message) {
    feedbackBanner.className = `feedback-banner ${type}`;
    feedbackBanner.setAttribute("role", type === "error" ? "alert" : "status");
    feedbackBanner.textContent = `${type === "success" ? "Success: " : "Validation Error: "}${message}`;
    feedbackBanner.classList.remove("hidden");
  }

  function hideFeedback() {
    feedbackBanner.textContent = "";
    feedbackBanner.classList.add("hidden");
  }

  function renderProfileCard(profile) {
    while (cardContainer.firstChild) {
      cardContainer.removeChild(cardContainer.firstChild);
    }

    const article = document.createElement("article");
    article.className = "profile-card";

    const banner = document.createElement("div");
    banner.className = "profile-banner";
    article.appendChild(banner);

    const body = document.createElement("div");
    body.className = "profile-body";

    const header = document.createElement("div");
    header.className = "profile-header";

    const avatarFrame = document.createElement("div");
    avatarFrame.className = "avatar-frame";

    const fallbackNote = document.createElement("div");
    fallbackNote.className = "image-fallback-note hidden";
    fallbackNote.textContent =
      "The image URL could not be loaded in the browser; displaying initials fallback.";

    const showFallbackAvatar = () => {
      while (avatarFrame.firstChild) {
        avatarFrame.removeChild(avatarFrame.firstChild);
      }
      const initialsSpan = document.createElement("span");
      initialsSpan.className = "avatar-initials";
      initialsSpan.textContent = getInitials(profile.name);
      avatarFrame.appendChild(initialsSpan);
      fallbackNote.classList.remove("hidden");
    };

    if (isSafeHttpUrl(profile.image_url)) {
      const img = document.createElement("img");
      img.src = profile.image_url;
      img.alt = `${profile.name}'s profile photo`;
      img.referrerPolicy = "no-referrer";
      img.addEventListener("error", showFallbackAvatar);
      avatarFrame.appendChild(img);
    } else {
      showFallbackAvatar();
    }

    const identity = document.createElement("div");
    const nameEl = document.createElement("h3");
    nameEl.className = "profile-name";
    nameEl.textContent = profile.name;

    const metaEl = document.createElement("p");
    metaEl.className = "profile-meta";
    metaEl.textContent = "Verified Profile · Ready to Share";

    identity.appendChild(nameEl);
    identity.appendChild(metaEl);

    header.appendChild(avatarFrame);
    header.appendChild(identity);
    body.appendChild(header);

    const bioSection = document.createElement("div");
    bioSection.className = "profile-bio-section";

    const bioLabel = document.createElement("h4");
    bioLabel.className = "profile-bio-label";
    bioLabel.textContent = "About";

    const bioText = document.createElement("p");
    bioText.className = "profile-bio-text";
    bioText.textContent = profile.bio;

    bioSection.appendChild(bioLabel);
    bioSection.appendChild(bioText);
    body.appendChild(bioSection);
    body.appendChild(fallbackNote);

    article.appendChild(body);
    cardContainer.appendChild(article);

    emptyState.classList.add("hidden");
    cardContainer.classList.remove("hidden");
  }

  nameInput.addEventListener("input", updateCounters);
  bioInput.addEventListener("input", updateCounters);

  loadSampleBtn.addEventListener("click", function () {
    nameInput.value = "Rohan Chavan";
    bioInput.value =
      "Third-year IT student passionate about software development.";
    imageUrlInput.value = "https://avatars.githubusercontent.com/u/9919?v=4";
    clearFieldErrors();
    hideFeedback();
    updateCounters();
  });

  resetBtn.addEventListener("click", function () {
    form.reset();
    clearFieldErrors();
    hideFeedback();
    updateCounters();
    cardContainer.classList.add("hidden");
    emptyState.classList.remove("hidden");
  });

  form.addEventListener("submit", async function (event) {
    event.preventDefault();
    clearFieldErrors();
    hideFeedback();
    submitBtn.disabled = true;
    submitBtn.textContent = "Generating...";

    try {
      const response = await fetch("/profile", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: nameInput.value,
          bio: bioInput.value,
          image_url: imageUrlInput.value,
        }),
      });

      let data;
      try {
        data = await response.json();
      } catch (_parseErr) {
        showFeedback("error", "Received an invalid JSON response from the server.");
        return;
      }

      if (!response.ok || !data.success) {
        showFieldErrors(data.errors);
        showFeedback(
          "error",
          data.message || `Request failed with status ${response.status}.`
        );
        return;
      }

      renderProfileCard(data.profile);
      showFeedback("success", data.message || "Profile created successfully");
    } catch (_networkErr) {
      showFeedback(
        "error",
        "Unable to reach the server. Please check your connection and try again."
      );
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = "Generate Profile";
    }
  });

  updateCounters();
})();
