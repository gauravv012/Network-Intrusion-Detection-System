const fileInput = document.getElementById("file");
const fileName = document.getElementById("file-name");
const fileMeta = document.getElementById("file-meta");
const selectedFile = document.getElementById("selected-file");
const dropZone = document.getElementById("drop-zone");
const analyzeButton = document.getElementById("analyze-button");
const processing = document.getElementById("processing");
const processingBar = document.getElementById("processing-bar");
const processingStage = document.getElementById("processing-stage");

const menuButton = document.querySelector(".menu-button");
const topbar = document.querySelector(".topbar");
if (menuButton && topbar) {
  const mobileNav = document.createElement("div");
  mobileNav.className = "mobile-nav";
  mobileNav.innerHTML =
    '<a href="/">Overview</a><a href="/#analyze">Analyze</a><a href="/#pipeline">How it works</a><a href="/about">About</a>';
  topbar.appendChild(mobileNav);
  menuButton.addEventListener("click", () =>
    mobileNav.classList.toggle("open"),
  );
  mobileNav.addEventListener("click", () => mobileNav.classList.remove("open"));
}

const revealItems = document.querySelectorAll(
  ".pipeline-strip, .analysis-section, .explain-grid, .panel, .technical-grid",
);
if ("IntersectionObserver" in window) {
  const revealObserver = new IntersectionObserver(
    (entries, observer) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("reveal-on-scroll", "is-visible");
        observer.unobserve(entry.target);
      });
    },
    { threshold: 0.12 },
  );
  revealItems.forEach((item) => revealObserver.observe(item));
} else {
  revealItems.forEach((item) => item.classList.add("is-visible"));
}

function formatBytes(bytes) {
  if (!bytes) return "0 KB";
  return `${(bytes / 1024 / 1024).toFixed(2)} MB`;
}

function updateFile(file) {
  if (!file) {
    analyzeButton.disabled = true;
    fileName.textContent = "Drop CSV here";
    fileMeta.textContent = "or browse files";
    selectedFile.textContent = "No file selected";
    return;
  }
  const valid =
    file.name.toLowerCase().endsWith(".csv") && file.size <= 50 * 1024 * 1024;
  analyzeButton.disabled = !valid;
  fileName.textContent = file.name;
  fileMeta.textContent = valid
    ? "Ready for analysis"
    : "Choose a CSV under 50 MB";
  selectedFile.textContent = `${file.name}  /  ${formatBytes(file.size)}`;
}

if (fileInput && dropZone) {
  fileInput.addEventListener("change", () => updateFile(fileInput.files[0]));
  ["dragenter", "dragover"].forEach((eventName) =>
    dropZone.addEventListener(eventName, (event) => {
      event.preventDefault();
      dropZone.classList.add("dragover");
    }),
  );
  ["dragleave", "drop"].forEach((eventName) =>
    dropZone.addEventListener(eventName, (event) => {
      event.preventDefault();
      dropZone.classList.remove("dragover");
    }),
  );
  dropZone.addEventListener("drop", (event) => {
    const file = event.dataTransfer.files[0];
    if (!file) return;
    const transfer = new DataTransfer();
    transfer.items.add(file);
    fileInput.files = transfer.files;
    updateFile(file);
  });
}

const form = document.querySelector(".upload-form");
if (form) {
  form.addEventListener("submit", () => {
    analyzeButton.disabled = true;
    analyzeButton.innerHTML = 'Analyzing... <span class="spinner"></span>';
    processing.classList.add("active");
    const stages = [
      "Uploading file",
      "Reading records",
      "Filtering HTTP traffic",
      "Preparing features",
      "Scaling and PCA",
      "Building windows",
      "LSTM reconstruction",
      "Applying threshold",
    ];
    let index = 0;
    const timer = setInterval(() => {
      index += 1;
      if (index >= stages.length) {
        clearInterval(timer);
        return;
      }
      processingStage.textContent = stages[index];
      processingBar.style.width = `${Math.min(94, ((index + 1) / stages.length) * 100)}%`;
    }, 650);
  });
}
