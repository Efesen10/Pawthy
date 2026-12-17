import { apiFetch } from "./api.js";
import { requireRole, logout, initTheme } from "./auth.js";

const session = requireRole("PET_OWNER");
initTheme("theme-toggle");

if (session?.user?.full_name) {
  document.getElementById("owner-name-label").textContent = session.user.full_name;
}

document.getElementById("logout-btn").addEventListener("click", logout);

const alertBox = document.getElementById("dash-alert");
let pets = [];
let selectedPet = null;
let editingObservationId = null;
const ownerId = sessionStorage.getItem("pawthy_owner_id");

const draftKey = ownerId
  ? `pawthy_health_draft_${ownerId}`
  : null;

function saveObservationDraft() {
  if (!draftKey || !selectedPet) return;

  const symptoms = Array.from(
    document.querySelectorAll(".symptom-checkbox:checked")
  ).map((cb) => ({
    code: cb.value,
    description:
      document.querySelector(
        `.other-desc-input[data-for-code="${CSS.escape(cb.value)}"]`
      )?.value || "",
  }));

  const draft = {
    petId: selectedPet.id,
    editingObservationId: editingObservationId,
    observedAt: document.getElementById("observed_at").value,
    normalNoConcerns: document.getElementById("normal_no_concerns").checked,
    notes: document.getElementById("obs_notes").value,
    symptoms: symptoms,
  };

  sessionStorage.setItem(draftKey, JSON.stringify(draft));
}

function clearObservationDraft() {
  if (draftKey) {
    sessionStorage.removeItem(draftKey);
  }
}
async function restoreObservationDraft() {
  if (!draftKey) return;

  const rawDraft = sessionStorage.getItem(draftKey);
  if (!rawDraft) return;

  try {
    const draft = JSON.parse(rawDraft);

    const pet = pets.find(
      (p) => String(p.id) === String(draft.petId)
    );

    if (!pet) return;

    selectedPet = pet;
    renderPetPills();

    populateObservationForEdit({
      id: draft.editingObservationId,
      observed_at: draft.observedAt,
      normal_no_concerns: draft.normalNoConcerns,
      notes: draft.notes,
      observations: draft.symptoms.map((symptom) => ({
        symptom_code: symptom.code,
        custom_description: symptom.description,
      })),
    });

    if (!draft.editingObservationId) {
      editingObservationId = null;

      document.getElementById("obs-submit-btn").textContent =
        "Save Entry";

      document.getElementById("obs-cancel-edit-btn")
        .classList.add("hidden");

      document.getElementById("obs-form-title").textContent =
        "Log Daily Health Observation";
    }

    document.getElementById("observed_at").value =
      draft.observedAt;

    await loadAllSelectedPetData();
    await loadAllSelectedPetData();

document.querySelector('[data-tab="tab-journal"]')?.click();

showAlert(
  "Your unsaved health entry has been restored.",
  "success"
);

  } catch (err) {
    console.error("Could not restore draft.", err);
  }
}

function escapeHtml(value) {
  if (value === null || value === undefined) return "";
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

async function allItems(path) {
  let cursor = null;
  const items = [];
  do {
    const separator = path.includes("?") ? "&" : "?";
    const page = await apiFetch(path + separator + "limit=100" + (cursor ? "&cursor=" + encodeURIComponent(cursor) : ""));
    if (Array.isArray(page)) return page;
    items.push(...page.items);
    cursor = page.next_cursor;
  } while (cursor);
  return items;
}


function getSpeciesAvatarSvg(speciesCode, size = 18) {
  const code = (speciesCode || "").toUpperCase();
  if (code === "CAT") {
    return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 5c.67 0 1.35.09 2 .26 1.78-2 5.03-2.84 6.42-2.26 1.4.58-.42 7-.42 7 .57 1.07 1 2.24 1 3.44C21 17.9 16.97 21 12 21s-9-3-9-7.56c0-1.25.5-2.4 1-3.44 0 0-1.89-6.42-.5-7 1.39-.58 4.72.23 6.5 2.23A9.04 9.04 0 0 1 12 5Z"/><path d="M8 14v.5"/><path d="M16 14v.5"/><path d="M11.25 16.25h1.5L12 17l-.75-.75Z"/></svg>`;
  }
  if (code === "DOG") {
    return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M10 5.172C10 3.782 8.423 2.679 6.5 3c-2.823.47-4.113 6.006-4 7 .08.703 1.725 1.722 3.656 1 1.261-.472 1.96-1.45 2.344-2.5"/><path d="M14.267 5.172c0-1.39 1.577-2.493 3.5-2.172 2.823.47 4.113 6.006 4 7-.08.703-1.725 1.722-3.656 1-1.261-.472-1.855-1.45-2.239-2.5"/><path d="M8 14v.5"/><path d="M16 14v.5"/><path d="M11.25 16.25h1.5L12 17l-.75-.75Z"/><path d="M4.42 11.247A13.152 13.152 0 0 0 4 14.556C4 18.728 7.582 21 12 21s8-2.272 8-6.444c0-1.061-.162-2.2-.493-3.309m-9.243-6.082A8.801 8.801 0 0 1 12 5c.78 0 1.5.108 2.161.306"/></svg>`;
  }
  if (code === "BIRD") {
    return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M16 7h.01"/><path d="M3.4 18H12a8 8 0 0 0 8-8V7a4 4 0 0 0-7.28-2.3L2 20"/><path d="m20 7 2 .5-2 .5"/><path d="M10 18v3"/><path d="M14 17.75V21"/><path d="M7 18a6 6 0 0 0 3.84-10.61"/></svg>`;
  }
  return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="4" r="2"/><circle cx="18" cy="8" r="2"/><circle cx="20" cy="16" r="2"/><path d="M9 10a5 5 0 0 1 5 5v3.5a3.5 3.5 0 0 1-6.84 1.045Q6.52 17.48 4.46 16.84A3.5 3.5 0 0 1 5.5 10Z"/></svg>`;
}

function emptyStateHtml(text) {
  return `<div class="empty-state-box">
    <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="4" r="2"/><circle cx="18" cy="8" r="2"/><circle cx="20" cy="16" r="2"/><path d="M9 10a5 5 0 0 1 5 5v3.5a3.5 3.5 0 0 1-6.84 1.045Q6.52 17.48 4.46 16.84A3.5 3.5 0 0 1 5.5 10Z"/></svg>
    <p>${escapeHtml(text)}</p>
  </div>`;
}

function errorStateHtml(text) {
  return `<div class="empty-state-box" style="border-color: var(--danger); color: var(--danger);">
    <p>${escapeHtml(text)}</p>
  </div>`;
}

function showAlert(msg, type = "error") {
  alertBox.textContent = msg;
  alertBox.className = `alert alert-${type} show`;
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function clearAlert() {
  alertBox.className = "alert";
}

function toIsoWithLocalOffset(localDateTimeValue) {
  if (!localDateTimeValue) return null;
  const dateObj = new Date(localDateTimeValue);
  if (Number.isNaN(dateObj.getTime())) return null;

  const tzOffsetMinutes = -dateObj.getTimezoneOffset();
  const sign = tzOffsetMinutes >= 0 ? "+" : "-";
  const absOffset = Math.abs(tzOffsetMinutes);
  const pad = (n) => String(n).padStart(2, "0");

  const year = dateObj.getFullYear();
  const month = pad(dateObj.getMonth() + 1);
  const day = pad(dateObj.getDate());
  const hours = pad(dateObj.getHours());
  const minutes = pad(dateObj.getMinutes());
  const seconds = pad(dateObj.getSeconds());
  const offsetHours = pad(Math.floor(absOffset / 60));
  const offsetMins = pad(absOffset % 60);

  return `${year}-${month}-${day}T${hours}:${minutes}:${seconds}${sign}${offsetHours}:${offsetMins}`;
}

function toDatetimeLocalValue(isoString) {
  if (!isoString) return "";
  const d = new Date(isoString);
  if (Number.isNaN(d.getTime())) return "";
  d.setMinutes(d.getMinutes() - d.getTimezoneOffset());
  return d.toISOString().slice(0, 16);
}

async function fetchAllPaginated(basePath, queryParams = {}) {
  const allItems = [];
  let cursor = null;

  do {
    const params = new URLSearchParams();
    Object.entries(queryParams).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== "") {
        params.set(k, String(v));
      }
    });
    if (cursor) {
      params.set("cursor", cursor);
    }
    const qs = params.toString();
    const url = qs ? `${basePath}?${qs}` : basePath;
    const data = await apiFetch(url);

    if (Array.isArray(data)) {
      allItems.push(...data);
      break;
    }

    const pageItems = data?.items || [];
    allItems.push(...pageItems);
    cursor = data?.next_cursor || null;
  } while (cursor);

  return allItems;
}

document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    clearAlert();
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.add("hidden"));
    btn.classList.add("active");
    document.getElementById(btn.dataset.tab).classList.remove("hidden");
  });
});

async function loadPets() {
  const includeArchived = document.getElementById("include-archived-toggle").checked;
  const pillsContainer = document.getElementById("pet-pills");

  try {
    pets = await allItems(`/pets?include_archived=${includeArchived}`);

    if (pets.length === 0) {
      pillsContainer.innerHTML = "";
      document.getElementById("no-pet-msg").classList.remove("hidden");
      document.getElementById("pet-profile-content").classList.add("hidden");
      selectedPet = null;
      return;
    }

    document.getElementById("no-pet-msg").classList.add("hidden");
    document.getElementById("pet-profile-content").classList.remove("hidden");

    if (!selectedPet || !pets.some((p) => String(p.id) === String(selectedPet.id))) {
      selectedPet = pets[0];
    } else {
      selectedPet = pets.find((p) => String(p.id) === String(selectedPet.id));
    }

    renderPetPills();
    await loadAllSelectedPetData();
  } catch (err) {
    pillsContainer.innerHTML = "";
    document.getElementById("pet-profile-content").classList.add("hidden");
    showAlert(err?.detail || "Could not load your pets from the server.");
  }
}

function renderPetPills() {
  const pillsContainer = document.getElementById("pet-pills");
  pillsContainer.innerHTML = pets
    .map((pet) => {
      const isActive = selectedPet && pet.id === selectedPet.id;
      const isArchived = pet.archived_by_owner;
      return `
        <button type="button"
          class="pet-pill ${isActive ? "active" : ""} ${isArchived ? "archived" : ""}"
          data-pet-id="${pet.id}">
          <span class="pet-avatar-sm">${getSpeciesAvatarSvg(pet.species_code, 16)}</span><span>${escapeHtml(pet.name)} ${isArchived ? "(Archived)" : ""}</span>
        </button>
      `;
    })
    .join("");

  pillsContainer.querySelectorAll(".pet-pill").forEach((btn) => {
  btn.addEventListener("click", async () => {
  if (String(selectedPet?.id) === btn.dataset.petId) return;

  if (draftKey && sessionStorage.getItem(draftKey)) {
    const confirmed = window.confirm(
      "You have an unsaved health entry. " +
      "Switching pets will discard this draft. Continue?"
    );

    if (!confirmed) return;

    clearObservationDraft();
  }

  selectedPet = pets.find(
    (p) => String(p.id) === btn.dataset.petId
  );

  resetObservationForm();
  renderPetPills();
  await loadAllSelectedPetData();
});
  });
}

document.getElementById("include-archived-toggle").addEventListener("change", loadPets);

async function loadAllSelectedPetData() {
  if (!selectedPet) return;
  renderPetProfile();
  await Promise.all([
    loadObservations(),
    loadMedicalRecords(),
    loadVaccinations(),
  ]);
}

function renderPetProfile() {
  const p = selectedPet;
  const isArchived = p.archived_by_owner;

  document.getElementById("pet-title-name").textContent = p.name || "Pet Details";
  const avatarLg = document.getElementById("pet-avatar-lg");
  if (avatarLg) avatarLg.innerHTML = getSpeciesAvatarSvg(p.species_code, 26);

  const subBreed = document.getElementById("pet-subtitle-breed");
  if (subBreed) {
    const speciesLabel =
      p.species_code === "OTHER" && p.other_species_name
        ? `OTHER (${p.other_species_name})`
        : p.species_code;
    subBreed.textContent = [speciesLabel, p.breed].filter(Boolean).join(" • ");
  }

  const badge = document.getElementById("pet-status-badge");
  badge.textContent = isArchived ? "ARCHIVED" : p.clinical_status || "—";
  badge.className = `badge ${isArchived ? "badge-warning" : "badge-success"}`;

  document.getElementById("pet-species").textContent =
    p.species_code === "OTHER" && p.other_species_name
      ? `OTHER (${p.other_species_name})`
      : p.species_code || "—";
  document.getElementById("pet-breed").textContent = p.breed || "—";
  document.getElementById("pet-sex").textContent = p.sex || "—";

  const accuracyTag = p.birth_date_accuracy === "ESTIMATED" ? " (Estimated)" : "";
  document.getElementById("pet-birth").textContent = p.date_of_birth
    ? `${p.date_of_birth}${accuracyTag}`
    : "—";

  document.getElementById("pet-lifestage").textContent = p.life_stage || "—";
  document.getElementById("pet-microchip").textContent =
    p.microchip_status === "YES" ? p.microchip_number || "Yes" : "No";

  document.getElementById("toggle-archive-btn").disabled = true;
  document.getElementById("toggle-archive-btn").title = "Not available in this sprint";
  document.getElementById("toggle-archive-btn").textContent = isArchived
    ? "Restore Pet from Archive"
    : "Archive Pet";
}

document.getElementById("toggle-archive-btn").addEventListener("click", async () => {
  if (!selectedPet) return;
  const isArchived = selectedPet.archived_by_owner;
  try {
    await apiFetch(`/pets/${selectedPet.id}/archive`, {
      method: "PATCH",
      body: { archived: !isArchived },
    });
    showAlert(isArchived ? "Pet restored." : "Pet archived.", "success");
    await loadPets();
  } catch (err) {
    showAlert(err?.detail || "Could not update archive status.");
  }
});

async function loadSymptoms() {
  const container = document.getElementById("symptoms-container");
  try {
    const data = await apiFetch("/symptoms");
    const catalog = Array.isArray(data) ? data : data?.items || [];

    if (catalog.length === 0) {
      container.innerHTML = emptyStateHtml("No symptom categories returned by server.");
      return;
    }

    const grouped = catalog.reduce((acc, item) => {
      const cat = item.category || "OTHER";
      acc[cat] = acc[cat] || [];
      acc[cat].push(item);
      return acc;
    }, {});

    container.innerHTML = Object.entries(grouped)
      .map(([category, items]) => {
        const safeCat = escapeHtml(category);
        return `
        <div class="symptom-category">
          <h4>${escapeHtml(category.replaceAll("_", " "))}</h4>
          <div class="symptom-options">
            ${items
              .map((s) => {
                const safeCode = escapeHtml(s.code);
                const isOther = String(s.code || "").endsWith("_OTHER");
                const displayName = escapeHtml(s.display_name || s.label || s.name || s.code);
                return `
                  <div>
                    <label class="symptom-check">
                      <input type="checkbox" class="symptom-checkbox" value="${s.code}" data-category="${category}" data-is-other="${isOther}" />
                      <span>${escapeHtml(s.display_name || s.code)}</span>
                    </label>
                    ${
                      isOther
                        ? `<input type="text" class="form-control other-desc-input hidden" data-for-code="${safeCode}" placeholder="Describe symptom..." style="margin-top:6px; font-size:0.85rem;" />`
                        : ""
                    }
                  </div>
                `;
              })
              .join("")}
          </div>
        </div>
      `;
      })
      .join("");

    container.querySelectorAll(".symptom-checkbox").forEach((cb) => {
      cb.addEventListener("change", () => {
        if (cb.dataset.isOther === "true") {
          const input = container.querySelector(
            `.other-desc-input[data-for-code="${CSS.escape(cb.value)}"]`
          );
          if (input) {
            input.classList.toggle("hidden", !cb.checked);
            if (!cb.checked) input.value = "";
          }
        }
      });
    });
  } catch (err) {
    container.innerHTML = errorStateHtml(
      err?.detail || "Could not load symptom catalog from server."
    );
  }
}

document.getElementById("normal_no_concerns").addEventListener("change", (e) => {
  const checked = e.target.checked;
  document.querySelectorAll(".symptom-checkbox").forEach((cb) => {
    if (checked) cb.checked = false;
    cb.disabled = checked;
  });
  document.querySelectorAll(".other-desc-input").forEach((inp) => {
    if (checked) {
      inp.value = "";
      inp.classList.add("hidden");
    }
  });
});
const observationForm = document.getElementById("observation-form");

observationForm.addEventListener("input", saveObservationDraft);
observationForm.addEventListener("change", saveObservationDraft);

function setDefaultObservedAt() {
  const now = new Date();
  now.setMinutes(now.getMinutes() - now.getTimezoneOffset());
  document.getElementById("observed_at").value = now.toISOString().slice(0, 16);
}

function resetObservationForm() {
  editingObservationId = null;
  const submitBtn = document.getElementById("obs-submit-btn");
  const cancelBtn = document.getElementById("obs-cancel-edit-btn");
  const formTitle = document.getElementById("obs-form-title");
  if (submitBtn) submitBtn.textContent = "Save Entry";
  if (cancelBtn) cancelBtn.classList.add("hidden");
  if (formTitle) formTitle.textContent = "Log Daily Health Observation";

  document.getElementById("normal_no_concerns").checked = false;
  document.getElementById("obs_notes").value = "";
  document.querySelectorAll(".symptom-checkbox").forEach((cb) => {
    cb.checked = false;
    cb.disabled = false;
  });
  document.querySelectorAll(".other-desc-input").forEach((inp) => {
    inp.value = "";
    inp.classList.add("hidden");
  });
  setDefaultObservedAt();
}

const cancelEditBtn = document.getElementById("obs-cancel-edit-btn");
if (cancelEditBtn) {
  cancelEditBtn.addEventListener("click", () => {
    clearAlert();
    clearObservationDraft();
    resetObservationForm();
  });
}

function populateObservationForEdit(obs) {
  resetObservationForm();
  editingObservationId = obs.id;

  const submitBtn = document.getElementById("obs-submit-btn");
  const cancelBtn = document.getElementById("obs-cancel-edit-btn");
  const formTitle = document.getElementById("obs-form-title");
  if (submitBtn) submitBtn.textContent = "Update Entry";
  if (cancelBtn) cancelBtn.classList.remove("hidden");
  if (formTitle) formTitle.textContent = "Edit Health Observation";

  document.getElementById("observed_at").value = toDatetimeLocalValue(obs.observed_at);
  document.getElementById("obs_notes").value = obs.notes || "";

  if (obs.normal_no_concerns) {
    const normalCb = document.getElementById("normal_no_concerns");
    normalCb.checked = true;
    normalCb.dispatchEvent(new Event("change"));
  } else {
    (obs.observations || []).forEach((item) => {
      const cb = document.querySelector(
        `.symptom-checkbox[value="${CSS.escape(item.symptom_code)}"]`
      );
      if (cb) {
        cb.checked = true;
        cb.dispatchEvent(new Event("change"));
        if (cb.dataset.isOther === "true" && item.custom_description) {
          const inp = document.querySelector(
            `.other-desc-input[data-for-code="${CSS.escape(item.symptom_code)}"]`
          );
          if (inp) inp.value = item.custom_description;
        }
      }
    });
  }
  saveObservationDraft();

  document.getElementById("observation-form").scrollIntoView({ behavior: "smooth" });
}

document.getElementById("observation-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  clearAlert();

  if (!selectedPet) {
    showAlert("Please select a pet first.");
    return;
  }

  const rawDate = document.getElementById("observed_at").value.trim();
  const normalNoConcerns = document.getElementById("normal_no_concerns").checked;
  const notes = document.getElementById("obs_notes").value.trim();

  const observations = [];
 if (!normalNoConcerns) {
  for (const cb of document.querySelectorAll(".symptom-checkbox:checked")) {
    const entry = {
      category: cb.dataset.category,
      symptom_code: cb.value
    };

    if (cb.dataset.isOther === "true") {
      const descInput = document.querySelector(
        `.other-desc-input[data-for-code="${CSS.escape(cb.value)}"]`
      );

      const customDesc = descInput ? descInput.value.trim() : "";

      if (!customDesc) {
        showAlert("Please enter a custom description for selected 'Other' symptom.");
        descInput?.focus();
        return;
      }

      entry.custom_description = customDesc;
    }

    observations.push(entry);
  }
}

  if (!normalNoConcerns && observations.length === 0 && !notes) {
    showAlert("Please select a symptom, check 'Normal / No Concerns', or enter a note.");
    return;
  }

  const isoObservedAt = toIsoWithLocalOffset(rawDate);
  const payload = {
    ...(isoObservedAt ? { observed_at: isoObservedAt } : {}),
    normal_no_concerns: normalNoConcerns,
    observations,
    ...(notes ? { notes } : editingObservationId ? { notes: "" } : {}),
  };

  try {
    if (!selectedPet) return;
   const isEditing = Boolean(editingObservationId);

const endpoint = isEditing
  ? `/pets/${selectedPet.id}/observations/${editingObservationId}`
  : `/pets/${selectedPet.id}/observations`;

await apiFetch(endpoint, {
  method: isEditing ? "PATCH" : "POST",
  body: payload,
});
clearObservationDraft();
    showAlert(
  isEditing
    ? "Daily health entry updated."
    : "Daily health entry saved.",
  "success"
);

resetObservationForm();
await loadObservations();
  } catch (err) {
    showAlert(err?.detail || err?.errors?.[0]?.message || "Could not save observation.");
  }
});

async function loadObservations() {
  const listEl = document.getElementById("observations-list");
  try {
    const petId = selectedPet.id;
    const items = await allItems(`/pets/${petId}/observations`);
    if (selectedPet?.id !== petId) return;

    if (items.length === 0) {
      listEl.innerHTML = emptyStateHtml("No health observations logged yet.");
      return;
    }

    listEl.innerHTML = items
      .map((obs) => {
        const tags = obs.normal_no_concerns
          ? `<span class="badge badge-success">Normal / No Concerns</span>`
          : (obs.observations || [])
              .map(
                (o) =>
                  `<span class="badge badge-warning">${escapeHtml(o.symptom_code)}${
                    o.custom_description ? `: ${escapeHtml(o.custom_description)}` : ""
                  }</span>`
              )
              .join(" ");

        return `
          <div class="record-item">
            <div class="record-header">
              <strong>${escapeHtml(new Date(obs.observed_at).toLocaleString("tr-TR"))}</strong>
              <div style="display:flex; gap:6px;">
                <button type="button" class="btn btn-secondary edit-obs-btn" data-obs-id="${escapeHtml(obs.id)}" style="padding:4px 10px; font-size:0.8rem;">Edit</button>
                <button type="button" class="btn btn-danger del-obs-btn" data-obs-id="${escapeHtml(obs.id)}" style="padding:4px 10px; font-size:0.8rem;">Delete</button>
              </div>
            </div>
            <div style="display:flex; flex-wrap:wrap; gap:6px; margin-bottom:6px;">${tags}</div>
            ${obs.notes ? `<p style="font-size:0.88rem; color:var(--muted);">${escapeHtml(obs.notes)}</p>` : ""}
          </div>
        `;
      })
      .join("");

    listEl.querySelectorAll(".edit-obs-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = items.find((item) => String(item.id) === btn.dataset.obsId);
        if (target) populateObservationForEdit(target);
      });
    });

    listEl.querySelectorAll(".del-obs-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          await apiFetch(`/pets/${selectedPet.id}/observations/${btn.dataset.obsId}`, {
            method: "DELETE",
          });
          if (String(editingObservationId) === btn.dataset.obsId) {
            resetObservationForm();
          }
          showAlert("Observation entry deleted.", "success");
          await loadObservations();
        } catch (err) {
          showAlert(err?.detail || "Could not delete entry.");
        }
      });
    });
  } catch (err) {
    listEl.innerHTML = errorStateHtml(
      err?.detail || "Failed to load health observations from server."
    );
  }
}

async function loadMedicalRecords() {
  const listEl = document.getElementById("medical-records-list");
  try {
    const petId = selectedPet.id;
    const records = await allItems(`/pets/${petId}/medical-records`);
    if (selectedPet?.id !== petId) return;

    listEl.innerHTML =
      records.length === 0
        ? emptyStateHtml("No clinical medical records available for this pet.")
        : records
            .map(
              (r) => `
              <div class="record-item">
                <div class="record-header">
                  <strong>${escapeHtml(r.visit_date)}</strong>
                  <span class="badge badge-info">${escapeHtml(r.visit_type)}</span>
                </div>
                ${r.reason_for_visit ? `<p><strong>Reason:</strong> ${escapeHtml(r.reason_for_visit)}</p>` : ""}
                ${r.clinical_findings ? `<p><strong>Findings:</strong> ${escapeHtml(r.clinical_findings)}</p>` : ""}
                ${r.diagnosis ? `<p><strong>Diagnosis:</strong> ${escapeHtml(r.diagnosis)}</p>` : ""}
                ${r.treatment ? `<p><strong>Treatment:</strong> ${escapeHtml(r.treatment)}</p>` : ""}
                ${r.prescribed_medication ? `<p><strong>Medication:</strong> ${escapeHtml(r.prescribed_medication)}</p>` : ""}
                ${r.additional_clinical_notes ? `<p><strong>Notes:</strong> ${escapeHtml(r.additional_clinical_notes)}</p>` : ""}
              </div>
            `
            )
            .join("");
  } catch {
    listEl.innerHTML = `<p style="color:var(--muted);">Could not load medical records.</p>`;
  }
}

async function loadVaccinations() {
  const histEl = document.getElementById("vaccine-history-list");
  try {
    const petId = selectedPet.id;
    const list = await allItems(`/pets/${petId}/vaccinations`);
    if (selectedPet?.id !== petId) return;

    histEl.innerHTML =
      list.length === 0
        ? emptyStateHtml("No vaccination records yet.")
        : list
            .map(
              (v) => `
              <div class="record-item">
                <div class="record-header">
                  <strong>${escapeHtml(v.vaccine_name)}</strong>
                  <span class="badge badge-success">${escapeHtml(v.administration_date)}</span>
                </div>
                ${v.next_due_date ? `<p style="font-size:0.86rem;">Next Due: <strong>${escapeHtml(v.next_due_date)}</strong></p>` : ""}
                ${v.additional_notes ? `<p style="font-size:0.85rem; color:var(--muted);">${escapeHtml(v.additional_notes)}</p>` : ""}
              </div>
            `
            )
            .join("");
  } catch {
    histEl.textContent = "Could not load vaccination records.";
  }
}

async function loadVaccinationReminders() {
  const remEl = document.getElementById("vaccine-reminders-list");
  try {
    const reminders = await allItems("/vaccination-reminders");

    remEl.innerHTML =
      reminders.length === 0
        ? emptyStateHtml("No upcoming or overdue vaccination reminders.")
        : reminders
            .map((rem) => {
              const badgeCls =
                rem.status === "OVERDUE"
                  ? "badge-danger"
                  : rem.status === "DUE_TODAY"
                  ? "badge-warning"
                  : "badge-info";
              return `
                <div class="record-item">
                  <div class="record-header">
                    <strong>${escapeHtml(rem.pet_name || "")} — ${escapeHtml(rem.vaccine_name)}</strong>
                    <span class="badge ${badgeCls}">${escapeHtml(rem.status)}</span>
                  </div>
                  <p style="font-size:0.88rem;">Due Date: <strong>${escapeHtml(rem.due_date || rem.next_due_date)}</strong></p>
                </div>
              `;
            })
            .join("");
  } catch {
    remEl.innerHTML = `<p style="color:var(--muted);">Could not load reminders.</p>`;
  }
}

async function loadAppointments() {
  const appEl = document.getElementById("appointments-list");
  try {
    const apps = await allItems("/appointments");

    appEl.innerHTML =
      apps.length === 0
        ? emptyStateHtml("You have no scheduled appointments.")
        : apps
            .map((a) => {
              const badgeCls = a.status === "CANCELLED" ? "badge-danger" : "badge-success";
              const petNames = (a.pets || []).map((p) => p.pet_name || p.pet_id).join(", ");
              return `
                <div class="record-item">
                  <div class="record-header">
                    <strong>${new Date(a.starts_at).toLocaleString("tr-TR")}</strong>
                    <span class="badge ${badgeCls}">${escapeHtml(a.status)}</span>
                  </div>
                  ${petNames ? `<p style="font-size:0.88rem;">Pets: ${escapeHtml(petNames)}</p>` : ""}
                  ${a.visit_reason ? `<p style="font-size:0.86rem; color:var(--muted);">${escapeHtml(a.visit_reason)}</p>` : ""}
                </div>
              `;
            })
            .join("");
  } catch {
    appEl.innerHTML = `<p style="color:var(--muted);">Could not load appointments.</p>`;
  }
}

for (const formId of ["personal-details-form", "photo-upload-form"]) {
  const form = document.getElementById(formId);
  for (const control of form.elements) control.disabled = true;
  const message = document.createElement("p");
  message.textContent = "Not implemented in this sprint.";
  form.appendChild(message);
}
setDefaultObservedAt();
await Promise.all([loadSymptoms(), loadPets()]);
await restoreObservationDraft();
