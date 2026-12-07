const select = document.querySelector("#workspace-select");
const form = document.querySelector("#scan-form");
const scanButton = document.querySelector("#scan-button");
const healthDot = document.querySelector("#health-dot");
const healthLabel = document.querySelector("#health-label");
const help = document.querySelector("#workspace-help");
const emptyWorkspace = document.querySelector("#empty-workspace");
const resultsSection = document.querySelector("#results-section");
const metricGrid = document.querySelector("#metric-grid");
const fileList = document.querySelector("#file-list");
const fileFilter = document.querySelector("#file-filter");
const fileEmpty = document.querySelector("#file-empty");
const toast = document.querySelector("#toast");
const reloadButton = document.querySelector("#reload-button");
let lastFiles = [];
let toastHandle;

async function requestJson(url, options = {}) {
  const response = await fetch(url, {
    ...options,
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
  });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(payload.detail || payload.error || `Falha HTTP ${response.status}`);
  }
  return payload;
}

function showToast(message, isError = false) {
  window.clearTimeout(toastHandle);
  toast.textContent = message;
  toast.classList.toggle("error", isError);
  toast.hidden = false;
  toastHandle = window.setTimeout(() => { toast.hidden = true; }, 4500);
}

function setHealth(online) {
  healthDot.classList.toggle("online", online);
  healthDot.classList.toggle("offline", !online);
  healthLabel.textContent = online ? "API local conectada" : "API indisponível";
}

async function loadHealth() {
  try {
    await requestJson("/health");
    setHealth(true);
  } catch {
    setHealth(false);
  }
}

async function loadWorkspaces() {
  select.disabled = true;
  select.replaceChildren(new Option("Carregando projetos…", ""));
  try {
    const data = await requestJson("/api/v1/workspaces");
    select.replaceChildren(new Option("Selecione um projeto…", ""));
    for (const item of data.items || []) {
      select.add(new Option(item.name, item.name));
    }
    const isEmpty = !data.items || data.items.length === 0;
    emptyWorkspace.hidden = !isEmpty;
    select.disabled = isEmpty;
    help.textContent = isEmpty
      ? "Nenhuma pasta de projeto foi encontrada no workspace configurado."
      : `${data.items.length} projeto(s) disponível(is) para análise.`;
  } catch (error) {
    select.replaceChildren(new Option("Não foi possível carregar projetos", ""));
    help.textContent = error.message;
    showToast(error.message, true);
  } finally {
    select.disabled = select.options.length <= 1;
  }
}

function createMetric(label, value) {
  const card = document.createElement("article");
  card.className = "metric";
  const caption = document.createElement("span");
  caption.textContent = label;
  const number = document.createElement("strong");
  number.textContent = String(value);
  card.append(caption, number);
  return card;
}

function renderFiles() {
  const term = fileFilter.value.trim().toLocaleLowerCase();
  const visible = lastFiles.filter((file) => file.path.toLocaleLowerCase().includes(term));
  fileList.replaceChildren();
  for (const file of visible.slice(0, 100)) {
    const item = document.createElement("li");
    item.className = "file-item";
    const name = document.createElement("span");
    name.className = "file-name";
    name.textContent = file.path;
    const symbols = Array.isArray(file.symbols) ? file.symbols.length : 0;
    const meta = document.createElement("span");
    meta.className = "file-meta";
    meta.textContent = `${symbols} símbolo(s) · ${file.size_bytes || 0} bytes`;
    item.append(name, meta);
    fileList.append(item);
  }
  fileEmpty.hidden = visible.length !== 0;
  if (visible.length > 100) {
    const note = document.createElement("li");
    note.className = "file-item file-meta";
    note.textContent = `Exibindo 100 de ${visible.length} arquivos correspondentes.`;
    fileList.append(note);
  }
}

function renderResult(result) {
  const files = Array.isArray(result.files) ? result.files : [];
  const symbolCount = files.reduce((sum, file) => sum + (Array.isArray(file.symbols) ? file.symbols.length : 0), 0);
  resultsSection.hidden = false;
  document.querySelector("#result-title").textContent = `Projeto: ${result.repository || select.value}`;
  document.querySelector("#scan-status").textContent = result.truncated ? "LIMITE ATINGIDO" : "CONCLUÍDO";
  metricGrid.replaceChildren(
    createMetric("Arquivos percorridos", result.files_scanned || 0),
    createMetric("Arquivos Python", result.python_files || 0),
    createMetric("Símbolos encontrados", symbolCount),
  );
  document.querySelector("#file-caption").textContent = result.truncated
    ? "A análise atingiu o limite configurado de arquivos."
    : "Classes e funções identificadas pelo parser AST.";
  lastFiles = files;
  renderFiles();
  resultsSection.scrollIntoView({ behavior: "smooth", block: "start" });
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!select.value) return;
  scanButton.disabled = true;
  scanButton.querySelector(".button-label").textContent = "Analisando…";
  try {
    const result = await requestJson("/api/v1/repositories/scan", {
      method: "POST",
      body: JSON.stringify({ path: select.value }),
    });
    renderResult(result);
    showToast("Análise concluída com sucesso.");
  } catch (error) {
    showToast(error.message, true);
  } finally {
    scanButton.disabled = false;
    scanButton.querySelector(".button-label").textContent = "Analisar projeto";
  }
});

fileFilter.addEventListener("input", renderFiles);
reloadButton.addEventListener("click", loadWorkspaces);

loadHealth();
loadWorkspaces();
