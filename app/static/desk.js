for (const form of document.querySelectorAll("form[data-loading]")) {
  form.addEventListener("submit", () => {
    const button = form.querySelector("button[type=submit]");
    const feedback = form.querySelector(".loading");
    button.disabled = true;
    feedback.textContent = form.dataset.loading;
  });
}
