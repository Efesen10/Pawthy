const API_BASE = "/api/v1";

const loginForm = document.getElementById("loginForm");
const loginButton = document.getElementById("loginButton");
const loginError = document.getElementById("loginError");

if (loginForm) {
    loginButton.disabled = false;

    loginForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        loginError.textContent = "";
        loginButton.disabled = true;
        loginButton.textContent = "Signing in...";

        const email = document.getElementById("email").value.trim();
        const password = document.getElementById("password").value;

        try {
            const response = await fetch(`${API_BASE}/auth/login`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ email, password })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.detail || "Login failed. Please try again."
                );
            }

            if (data.role !== "VETERINARIAN" ||
                data.must_change_password) {

                await fetch(`${API_BASE}/auth/logout`, {
                    method: "POST",
                    headers: {
                        Authorization: `Bearer ${data.access_token}`
                    }
                });

                throw new Error(
                    data.role !== "VETERINARIAN"
                        ? "Veterinarian access only."
                        : "Password change is required."
                );
            }

            sessionStorage.setItem("pawthy_token", data.access_token);
            sessionStorage.setItem("pawthy_role", data.role);

            window.location.href = "vet-dashboard.html";

        } catch (error) {
            loginError.textContent = error.message;
        } finally {
            loginButton.disabled = false;
            loginButton.textContent = "Sign In";
        }
    });
}

if (document.body.classList.contains("vet-page")) {
    const token = sessionStorage.getItem("pawthy_token");
    const role = sessionStorage.getItem("pawthy_role");

    if (!token || role !== "VETERINARIAN") {
        window.location.replace("login.html");
    }
}
/* VETERINARIAN NAVIGATION */

if (document.body.classList.contains("vet-page")) {
    const token = sessionStorage.getItem("pawthy_token");

    const ownersButton = document.querySelector(
        '[data-page="owners"]'
    );

    const createButton = document.querySelector(
        '[data-page="create-owner"]'
    );

    if (ownersButton && token) {
        ownersButton.disabled = false;
        ownersButton.onclick = () => {
            window.location.href = "vet-owners.html";
        };
    }

    if (createButton && token) {
        createButton.disabled = false;
        createButton.onclick = () => {
            window.location.href = "vet-owners.html?create=1";
        };
    }

    const logout = document.getElementById("logoutButton") ||
        document.getElementById("signOutButton");

    if (logout && token) {
        logout.disabled = false;

        logout.onclick = async () => {
            try {
                await fetch(`${API_BASE}/auth/logout`, {
                    method: "POST",
                    headers: {
                        Authorization: `Bearer ${token}`
                    }
                });
            } finally {
                sessionStorage.removeItem("pawthy_token");
                sessionStorage.removeItem("pawthy_role");
                window.location.replace("login.html");
            }
        };
    }
}

/* AUTHENTICATED API REQUESTS */

async function apiRequest(path, options = {}) {
    const token = sessionStorage.getItem("pawthy_token");

    const response = await fetch(`${API_BASE}${path}`, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
            ...options.headers
        }
    });

    if (response.status === 401) {
        sessionStorage.removeItem("pawthy_token");
        sessionStorage.removeItem("pawthy_role");
        window.location.replace("login.html");
        throw new Error("Session expired.");
    }

    const data = response.status === 204
        ? null
        : await response.json();

    if (!response.ok) {
        throw new Error(
            data?.detail || "The request could not be completed."
        );
    }

    return data;
}

/* PET OWNER MANAGEMENT */

const ownersTable = document.getElementById("ownersTableBody");

if (
    ownersTable &&
    sessionStorage.getItem("pawthy_token") &&
    sessionStorage.getItem("pawthy_role") === "VETERINARIAN"
) {
    const search = document.getElementById("ownerSearch");
    const message = document.getElementById("ownersMessage");
    const loadMore = document.getElementById("loadMoreOwners");

    const createModal = document.getElementById("createOwnerModal");
    const passwordModal = document.getElementById("temporaryPasswordModal");
    const createForm = document.getElementById("createOwnerForm");

    const createOwner = document.getElementById("createOwnerButton");
    const saveOwner = document.getElementById("saveOwnerButton");
    const createError = document.getElementById("createOwnerError");

    let nextCursor = null;
    let searchTimer;
    let requestNumber = 0;

    function showPassword(data) {
        document.getElementById("generatedOwnerId").textContent =
            data.owner.id;

        document.getElementById("generatedPassword").textContent =
            data.temporary_password;

        passwordModal.showModal();
    }

    passwordModal.addEventListener("close", () => {
        document.getElementById("generatedOwnerId").textContent = "";
        document.getElementById("generatedPassword").textContent = "";
    });

    document.getElementById("closePasswordModal").onclick = () => {
        passwordModal.close();
    };

    function renderOwner(owner) {
        const row = document.createElement("tr");

        const values = [
            owner.id,
            owner.full_name,
            owner.phone_number,
            owner.email || "—"
        ];

        values.forEach(value => {
            const cell = document.createElement("td");
            cell.textContent = value;
            row.appendChild(cell);
        });

        const actionCell = document.createElement("td");
        const resetButton = document.createElement("button");

        resetButton.textContent = "Reset Password";

        resetButton.onclick = async () => {
            const confirmed = window.confirm(
                "Generate a new temporary password for this owner?"
            );

            if (!confirmed) return;

            resetButton.disabled = true;

            try {
                const data = await apiRequest(
                    `/pet-owners/${encodeURIComponent(owner.id)}/temporary-password`,
                    { method: "POST" }
                );

                showPassword(data);

            } catch (error) {
                message.textContent = error.message;
            } finally {
                resetButton.disabled = false;
            }
        };

        actionCell.appendChild(resetButton);
        row.appendChild(actionCell);
        ownersTable.appendChild(row);
    }

    async function loadOwners(append = false) {
        const currentRequest = ++requestNumber;

        loadMore.disabled = true;
        message.textContent = "Loading pet owners...";

        if (!append) {
            ownersTable.replaceChildren();
            nextCursor = null;
        }

        const params = new URLSearchParams({
            limit: "20"
        });

        if (search.value.trim()) {
            params.set("q", search.value.trim());
        }

        if (append && nextCursor) {
            params.set("cursor", nextCursor);
        }

        try {
            const data = await apiRequest(
                `/pet-owners?${params.toString()}`
            );

            if (currentRequest !== requestNumber) return;

            data.items.forEach(renderOwner);

            nextCursor = data.next_cursor;
            loadMore.hidden = !nextCursor;

            message.textContent = ownersTable.children.length
                ? `${ownersTable.children.length} owner(s) displayed.`
                : "No pet owners found.";

        } catch (error) {
            if (currentRequest === requestNumber) {
                message.textContent = error.message;
            }
        } finally {
            if (currentRequest === requestNumber) {
                loadMore.disabled = false;
            }
        }
    }

    search.addEventListener("input", () => {
        clearTimeout(searchTimer);
        requestNumber++;
        loadMore.hidden = true;

        searchTimer = setTimeout(() => {
            loadOwners();
        }, 300);
    });

    loadMore.onclick = () => loadOwners(true);

    createOwner.disabled = false;

    createOwner.onclick = () => {
        createForm.reset();
        createError.textContent = "";
        createModal.showModal();
    };

    document.getElementById("cancelOwnerButton").onclick = () => {
        createModal.close();
    };

    createForm.addEventListener("submit", async event => {
        event.preventDefault();

        saveOwner.disabled = true;
        createError.textContent = "";

        const payload = {
            full_name: document.getElementById("ownerFullName").value.trim(),
            phone_number: document.getElementById("ownerPhone").value.trim()
        };

        const email = document.getElementById("ownerEmail").value.trim();

        if (email) {
            payload.email = email;
        }

        try {
            const data = await apiRequest("/pet-owners", {
                method: "POST",
                body: JSON.stringify(payload)
            });

            createModal.close();
            createForm.reset();

            showPassword(data);
            loadOwners();

        } catch (error) {
            createError.textContent = error.message;
        } finally {
            saveOwner.disabled = false;
        }
    });

    loadOwners();

    if (new URLSearchParams(window.location.search).get("create") === "1") {
        createOwner.click();
        history.replaceState(null, "", "vet-owners.html");
    }
}
/* PET PROFILE REGISTRATION */

const petForm = document.getElementById("createPetForm");

if (
    petForm &&
    sessionStorage.getItem("pawthy_token") &&
    sessionStorage.getItem("pawthy_role") === "VETERINARIAN"
) {
    const petModal = document.getElementById("createPetModal");
    const petOwner = document.getElementById("petOwner");
    const species = document.getElementById("petSpecies");
    const otherSpecies = document.getElementById("otherSpecies");
    const otherGroup = document.getElementById("otherSpeciesGroup");
    const lifeStage = document.getElementById("petLifeStage");
    const birthDate = document.getElementById("petBirthDate");
    const microchipStatus = document.getElementById("microchipStatus");
    const microchipNumber = document.getElementById("microchipNumber");
    const microchipGroup = document.getElementById("microchipNumberGroup");
    const petError = document.getElementById("createPetError");

    /* Birth date validation */

    const today = new Date();

    birthDate.max = [
        today.getFullYear(),
        String(today.getMonth() + 1).padStart(2, "0"),
        String(today.getDate()).padStart(2, "0")
    ].join("-");

    /* Load existing pet owners */

    async function loadPetOwners() {
        petOwner.replaceChildren(
            new Option("Loading owners...", "")
        );

        petOwner.disabled = true;

        try {
            let cursor = null;
            const owners = [];

            do {
                const params = new URLSearchParams({
                    limit: "100"
                });

                if (cursor) {
                    params.set("cursor", cursor);
                }

                const data = await apiRequest(
                    `/pet-owners?${params.toString()}`
                );

                owners.push(...data.items);
                cursor = data.next_cursor;

            } while (cursor);

            petOwner.replaceChildren(
                new Option("Select pet owner", "")
            );

            owners.forEach(owner => {
                petOwner.add(
                    new Option(
                        `${owner.full_name} (${owner.id})`,
                        owner.id
                    )
                );
            });

            if (owners.length === 0) {
                petError.textContent =
                    "Create a pet owner account first.";
            }

        } catch (error) {
            petOwner.replaceChildren(
                new Option("Unable to load owners", "")
            );

            petError.textContent = error.message;

        } finally {
            petOwner.disabled = false;
        }
    }

    /* Species and life stage */

   const lifeStages = {
    cat: ["Kitten", "Young Adult", "Mature Adult", "Senior"],
    dog: ["Puppy", "Young Adult", "Mature Adult", "Senior"],
    other: ["Juvenile", "Young Adult", "Adult", "Senior"]
};

    function updateSpecies() {
        const isOther = species.value === "other";

        otherGroup.hidden = !isOther;
        otherSpecies.required = isOther;

        if (!isOther) {
            otherSpecies.value = "";
        }

        lifeStage.replaceChildren(
            new Option("Select life stage", "")
        );

        const stages = lifeStages[species.value] || [];

        stages.forEach(stage => {
            lifeStage.add(
                new Option(stage, stage.toUpperCase().replaceAll(" ", "_"))
            );
        });

        lifeStage.disabled = stages.length === 0;
    }

    species.addEventListener("change", updateSpecies);

    /* Conditional microchip number */

    function updateMicrochip() {
        const hasMicrochip = microchipStatus.value === "yes";

        microchipGroup.hidden = !hasMicrochip;
        microchipNumber.required = hasMicrochip;

        if (!hasMicrochip) {
            microchipNumber.value = "";
        }
    }

    microchipStatus.addEventListener(
        "change",
        updateMicrochip
    );

    /* Open registration form */

    document.getElementById("createPetButton").onclick = () => {
        petForm.reset();
        petError.textContent = "";

        updateSpecies();
        updateMicrochip();

        petModal.showModal();
        loadPetOwners();
    };

    /* Close registration form */

    document.getElementById("cancelPetButton").onclick = () => {
        petModal.close();
    };

    /* Pet Registration API */

const savePetButton = document.getElementById("savePetButton");

savePetButton.disabled = false;

petForm.addEventListener("submit", async event => {
    event.preventDefault();

    petError.textContent = "";
    savePetButton.disabled = true;

    const payload = {
        name: document.getElementById("petName").value.trim(),
        species_code: species.value.toUpperCase(),
        sex: document.getElementById("petSex").value.toUpperCase(),
        date_of_birth: birthDate.value,
        birth_date_accuracy: document.getElementById("birthDateType").value.toUpperCase(),
        life_stage: lifeStage.value,
        microchip_status: microchipStatus.value.toUpperCase()
    };

    const breed = document.getElementById("petBreed").value.trim();

    if (breed) {
        payload.breed = breed;
    }

    if (payload.species_code === "OTHER") {
        payload.other_species_name = otherSpecies.value.trim();
    }

    if (payload.microchip_status === "YES") {
        payload.microchip_number = microchipNumber.value.trim();
    }

    try {
        await apiRequest(
            `/pet-owners/${encodeURIComponent(petOwner.value)}/pets`,
            {
                method: "POST",
                body: JSON.stringify(payload)
            }
        );

        petModal.close();
        petForm.reset();

        alert("Pet profile created successfully.");
        window.location.reload();
    } catch (error) {
        petError.textContent = error.message;
    } finally {
        savePetButton.disabled = false;
    }
});
}
/* CLINICAL RECORD MANAGEMENT */

const clinicalForm = document.getElementById("createClinicalForm");

if (
    clinicalForm &&
    sessionStorage.getItem("pawthy_token") &&
    sessionStorage.getItem("pawthy_role") === "VETERINARIAN"
) {
    const clinicalModal = document.getElementById("createClinicalModal");
    const clinicalError = document.getElementById("createClinicalError");
    const visitDate = document.getElementById("visitDate");
    const clinicalDetails = document.getElementById("clinicalDetailsModal");

    function getLocalDate() {
        const today = new Date();

        return [
            today.getFullYear(),
            String(today.getMonth() + 1).padStart(2, "0"),
            String(today.getDate()).padStart(2, "0")
        ].join("-");
    }

    /* Open clinical record form */

    document.getElementById("createClinicalButton").onclick = () => {
        clinicalForm.reset();
        clinicalError.textContent = "";

        visitDate.value = getLocalDate();
        visitDate.max = getLocalDate();

        clinicalModal.showModal();
    };

    /* Close clinical record form */

    document.getElementById("cancelClinicalButton").onclick = () => {
        clinicalModal.close();
    };

    /* Close record details */

    document.getElementById("closeClinicalDetails").onclick = () => {
        clinicalDetails.close();
    };

/* Clinical Record API */

const clinicalPet = document.getElementById("clinicalPet");
const saveClinicalButton = document.getElementById("saveClinicalButton");

async function loadClinicalPets() {
    clinicalPet.disabled = true;
    saveClinicalButton.disabled = true;
    clinicalPet.replaceChildren(new Option("Select a pet", ""));

    try {
        let cursor = null;

        do {
            const query = cursor
                ? `?limit=100&cursor=${encodeURIComponent(cursor)}`
                : "?limit=100";

            const data = await apiRequest(`/pets${query}`);

            for (const pet of data.items) {
                clinicalPet.add(
                    new Option(`${pet.name} (${pet.owner_id})`, pet.id)
                );
            }

            cursor = data.next_cursor;
        } while (cursor);

        clinicalPet.disabled = false;
        saveClinicalButton.disabled = clinicalPet.options.length <= 1;

    } catch (error) {
        clinicalError.textContent = error.message;
    }
}

document.getElementById("createClinicalButton")
    .addEventListener("click", loadClinicalPets);

clinicalForm.addEventListener("submit", async event => {
    event.preventDefault();
    clinicalError.textContent = "";

    if (!clinicalPet.value) {
        clinicalError.textContent = "Please select a pet.";
        return;
    }

    saveClinicalButton.disabled = true;

    const payload = {
        visit_date: visitDate.value,
        visit_type: document.getElementById("visitType").value.toUpperCase(),
        reason_for_visit: document.getElementById("clinicalReason").value.trim(),
        clinical_findings: document.getElementById("clinicalFindings").value.trim(),
        diagnosis: document.getElementById("clinicalDiagnosis").value.trim(),
        treatment: document.getElementById("clinicalTreatment").value.trim(),
        prescribed_medication: document.getElementById("clinicalMedication").value.trim(),
        additional_clinical_notes: document.getElementById("clinicalNotes").value.trim()
    };

    try {
        await apiRequest(
            `/pets/${encodeURIComponent(clinicalPet.value)}/medical-records`,
            {
                method: "POST",
                body: JSON.stringify(payload)
            }
        );

        clinicalModal.close();
        alert("Clinical record created successfully.");
        window.location.reload();

    } catch (error) {
        clinicalError.textContent = error.message;
    } finally {
        saveClinicalButton.disabled = false;
    }
});
   
}
// P1 API helpers: use DOM text rather than untrusted HTML.
async function p1All(path, filters = {}) {
    let cursor = null;
    const rows = [];
    do {
        const params = new URLSearchParams({ ...filters, limit: "100" });
        if (cursor) params.set("cursor", cursor);
        const page = await apiRequest(path + "?" + params);
        rows.push(...page.items);
        cursor = page.next_cursor;
    } while (cursor);
    return rows;
}
const p1Field = id => document.getElementById(id);
const p1Stamp = (date, clock) => date + "T" + clock + ":00+03:00";
const p1Date = stamp => {
    const parts = new Intl.DateTimeFormat("en-GB", {timeZone:"Europe/Istanbul",year:"numeric",month:"2-digit",day:"2-digit"}).formatToParts(new Date(stamp));
    const v = Object.fromEntries(parts.map(p=>[p.type,p.value]));
    return v.year+"-"+v.month+"-"+v.day;
};
const p1Time = stamp => new Date(stamp).toLocaleTimeString("en-GB", { timeZone: "Europe/Istanbul", hour: "2-digit", minute: "2-digit" });
function p1Cell(row, text) { row.insertCell().textContent = text ?? "—"; }
function p1Button(cell, label, action) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = label;
    button.addEventListener("click", action);
    cell.appendChild(button);
    return button;
}
function p1Option(select, value, text, selected = false) {
    const option = document.createElement("option");
    option.value = value;
    option.textContent = text;
    option.selected = selected;
    select.appendChild(option);
}

const vaccinationForm = document.getElementById("createVaccinationForm");

if (vaccinationForm) {
    const modal = p1Field("createVaccinationModal");
    const petSelect = p1Field("vaccinationPet");
    const vaccine = p1Field("vaccineSelection");
    const manual = p1Field("manualVaccineName");
    const manualGroup = p1Field("manualVaccineGroup");
    const administered = p1Field("administrationDate");
    const due = p1Field("nextDueDate");
    const notes = p1Field("vaccinationNotes");
    const error = p1Field("createVaccinationError");
    const save = p1Field("saveVaccinationButton");
    const table = p1Field("vaccinationsTableBody");
    const message = p1Field("vaccinationsMessage");
    let pets = [], records = [], editing = null, previous = null;
    const today = () => p1Date(new Date());
    p1Field("vaccinationSearch").disabled = false;
    p1Field("createVaccinationButton").disabled = true;
    function toggleManual() {
        manualGroup.hidden = vaccine.value !== "manual";
        manual.required = !manualGroup.hidden;
    }
    async function loadCatalogue() {
        vaccine.replaceChildren();
        p1Option(vaccine, "", "Select a vaccine");
        p1Option(vaccine, "manual", "Enter vaccine manually");
        const pet = pets.find(p => p.id === petSelect.value);
        if (pet) {
            try {
                const names = await apiRequest("/species/" + encodeURIComponent(pet.species_code) + "/vaccines");
                if (petSelect.value === pet.id) names.forEach(v => p1Option(vaccine, v.name, v.name));
            } catch (err) {
                error.textContent = "Catalogue unavailable; manual vaccine name is allowed.";
            }
        }
        toggleManual();
    }
    function render() {
        const query = p1Field("vaccinationSearch").value.toLowerCase();
        table.replaceChildren();
        const filtered = records.filter(v => [v.id, v.pet_name, v.vaccine_name].join(" ").toLowerCase().includes(query));
        filtered.forEach(v => {
            const row = table.insertRow();
            [v.id, v.pet_name, v.vaccine_name, v.administration_date, v.next_due_date].forEach(x => p1Cell(row, x));
            const cell = row.insertCell();
            p1Button(cell, "Details", () => {
                const values = {Id: v.id, Pet: v.pet_name, Name: v.vaccine_name, Date: v.administration_date,
                    Due: v.next_due_date, Notes: v.additional_notes};
                Object.entries(values).forEach(([k, x]) => p1Field("vaccinationDetail" + k).textContent = x || "—");
                p1Field("vaccinationDetailsModal").showModal();
            });
            p1Button(cell, "Edit", () => open(v));
        });
        message.textContent = filtered.length ? "" : "No vaccination records.";
    }
    async function load() {
        message.textContent = "Loading vaccination records…";
        try {
            pets = await p1All("/pets", { include_archived: "true" });
            const groups = await Promise.all(pets.map(async p => (await p1All("/pets/" + p.id + "/vaccinations")).map(v => ({...v, pet_name:p.name}))));
            records = groups.flat().sort((a,b) => b.administration_date.localeCompare(a.administration_date));
            render();
            p1Field("createVaccinationButton").disabled = false;
        } catch (err) { message.textContent = err.message || "Could not load vaccinations."; }
    }
    async function open(v = null, prior = null) {
        editing = v;
        previous = prior;
        vaccinationForm.reset();
        error.textContent = "";
        administered.max = today();
        administered.value = v?.administration_date || today();
        due.value = v?.next_due_date || "";
        due.min = administered.value;
        notes.value = v?.additional_notes || "";
        petSelect.replaceChildren();
        p1Option(petSelect, "", "Select a pet");
        const fixed = v || prior;
        pets.filter(p => fixed ? p.id === fixed.pet_id : p.clinical_status === "ACTIVE").forEach(p => p1Option(petSelect,p.id,p.name,p.id === fixed?.pet_id));
        petSelect.disabled = !!fixed;
        save.disabled = true;
        modal.showModal();
        await loadCatalogue();
        if (v || prior) { vaccine.value = "manual"; manual.value = (v || prior).vaccine_name; toggleManual(); }
        save.disabled = false;
    }
    p1Field("createVaccinationButton").addEventListener("click", () => open());
    p1Field("cancelVaccinationButton").addEventListener("click", () => modal.close());
    p1Field("closeVaccinationDetails").addEventListener("click", () => p1Field("vaccinationDetailsModal").close());
    p1Field("vaccinationSearch").addEventListener("input", render);
    petSelect.addEventListener("change", loadCatalogue);
    vaccine.addEventListener("change", toggleManual);
    administered.addEventListener("change", () => { due.min = administered.value; });
    vaccinationForm.addEventListener("submit", async event => {
        event.preventDefault();
        if (!petSelect.value || !vaccinationForm.reportValidity()) return;
        save.disabled = true;
        try {
            const body = { vaccine_name: vaccine.value === "manual" ? manual.value.trim() : vaccine.value,
                administration_date: administered.value, next_due_date: due.value || null, additional_notes: notes.value };
            if (editing && body.next_due_date === (editing.next_due_date || null)) delete body.next_due_date;
            if (previous) body.previous_vaccination_id = previous.id;
            await apiRequest("/pets/" + petSelect.value + "/vaccinations" + (editing ? "/" + editing.id : ""),
                { method: editing ? "PATCH" : "POST", body: JSON.stringify(body) });
            modal.close();
            await load();
        } catch (err) { error.textContent = err.message; }
        finally { save.disabled = false; }
    });
    (async()=>{
        await load();
        const query = new URLSearchParams(window.location.search);
        if (query.get("previous")) {
            const prior=records.find(v=>v.id===query.get("previous") && v.pet_id===query.get("pet"));
            if (prior) await open(null,prior);
            else message.textContent="Previous vaccination not found.";
        } else if (query.get("create")==="1" && !p1Field("createVaccinationButton").disabled) await open();
    })();
}
const availabilityForm = document.getElementById("availabilityForm");

if (availabilityForm) {
    const calendar = document.getElementById("availabilityCalendar");
    const modal = document.getElementById("availabilityModal");
    const dateInput = document.getElementById("availabilityDate");
    const startInput = document.getElementById("availabilityStart");
    const endInput = document.getElementById("availabilityEnd");
    const error = document.getElementById("availabilityError");

    let selectedDate = new Date();
    let calendarView = "week";

    function formatDate(date) {
        const local = new Date(
            date.getTime() - date.getTimezoneOffset() * 60000
        );
        return local.toISOString().split("T")[0];
    }

    function addDays(date, days) {
        const result = new Date(date);
        result.setDate(result.getDate() + days);
        return result;
    }

    function getMonday(date) {
        return addDays(date, -((date.getDay() + 6) % 7));
    }

    function openAvailabilityModal(date, hour) {
        availabilityForm.reset();
        editingBlock = null;
        p1Field("availabilityModalTitle").textContent = "Add Time Block";
        error.textContent = "";
        dateInput.value = formatDate(date);

        startInput.value = String(hour).padStart(2, "0") + ":00";
        endInput.value = String(hour + 1).padStart(2, "0") + ":00";

        endInput.setCustomValidity("");
        modal.showModal();
    }

    let calendarGeneration = 0;
    let editingBlock = null;
    async function renderCalendar() {
        const generation = ++calendarGeneration;
        calendar.innerHTML = "";

        const firstDay = calendarView === "week"
            ? getMonday(selectedDate)
            : selectedDate;

        const dayCount = calendarView === "week" ? 7 : 1;
        const message = p1Field("availabilityMessage");
        message.textContent = "Loading calendar…";
        let data, legacyIds;
        try {
            data = await apiRequest("/veterinarian/calendar?" + new URLSearchParams({view: calendarView, date: formatDate(selectedDate)}));
            legacyIds = new Set((await p1All("/busy-times",{from:data.from,to:data.to})).map(b=>b.id));
        } catch (err) {
            if (generation === calendarGeneration) message.textContent = err.message;
            return;
        }
        if (generation !== calendarGeneration) return;
        message.textContent = "";

        const days = Array.from(
            { length: dayCount },
            (_, index) => addDays(firstDay, index)
        );

        const period = document.getElementById("calendarPeriod");

        period.textContent = dayCount === 7
            ? days[0].toLocaleDateString("en-GB") +
              " – " +
              days[6].toLocaleDateString("en-GB")
            : firstDay.toLocaleDateString("en-GB", {
                weekday: "long",
                day: "numeric",
                month: "long",
                year: "numeric"
            });

        const table = document.createElement("table");
        table.className = "availability-table";

        const header = table.createTHead().insertRow();

        const timeHeading = document.createElement("th");
        timeHeading.textContent = "Time";
        header.appendChild(timeHeading);

        days.forEach(day => {
            const th = document.createElement("th");

            th.textContent = day.toLocaleDateString("en-GB", {
                weekday: "short",
                day: "numeric",
                month: "short"
            });

            header.appendChild(th);
        });

        const tbody = table.createTBody();

        for (let hour = 0; hour < 24; hour++) {
            const row = tbody.insertRow();

            row.insertCell().textContent =
                String(hour).padStart(2, "0") + ":00";

            days.forEach(day => {
                const cell = row.insertCell();

                const button = document.createElement("button");
                button.type = "button";
                button.className = "calendar-slot";
                const start = new Date(p1Stamp(formatDate(day), String(hour).padStart(2, "0") + ":00"));
                const end = new Date(start.getTime() + 3600000);
                const statuses = [...new Set(data.intervals.filter(i => new Date(i.starts_at) < end && new Date(i.ends_at) > start).map(i => i.status))];
                button.textContent = statuses.join("/") || "CLOSED";

                button.setAttribute(
                    "aria-label",
                    "Add time block on " + formatDate(day) +
                    " at " + hour + ":00"
                );

                button.addEventListener("click", () => {
                    openAvailabilityModal(day, hour);

                    if (hour === 23) {
                        endInput.value = "23:59";
                    }
                });

                cell.appendChild(button);
                if (hour < 23) p1Button(cell, "Appointment", () => {
                    window.location.href = "vet-appointments.html?" + new URLSearchParams({date:formatDate(day),start:String(hour).padStart(2,"0")+":00"});
                });
            });
        }

        calendar.appendChild(table);
        const events = document.createElement("div");
        data.events.forEach(item => {
            const line = document.createElement("p");
            line.textContent = formatDate(new Date(item.starts_at)) + " " + p1Time(item.starts_at) + "–" + p1Time(item.ends_at)
                + " " + item.status + (item.appointment ? " — " + item.appointment.owner_name : "");
            if (item.kind === "AVAILABILITY_BLOCK") {
                const route=legacyIds.has(item.id)?"/busy-times/":"/availability/blocks/";
                if (!legacyIds.has(item.id) && p1Date(item.starts_at)===p1Date(item.ends_at)) {
                    p1Button(line,"Edit block",()=>{
                        openAvailabilityModal(new Date(item.starts_at),9);
                        editingBlock=item;
                        p1Field("availabilityModalTitle").textContent="Edit Time Block";
                        dateInput.value=p1Date(item.starts_at);
                        startInput.value=p1Time(item.starts_at);
                        endInput.value=p1Time(item.ends_at);
                        p1Field("availabilityStatus").value=item.status.toLowerCase();
                    });
                }
                p1Button(line, "Remove block", async () => {
                    if (!confirm("Remove this time block? Existing appointments are preserved.")) return;
                    try { await apiRequest(route + item.id, {method:"DELETE"}); await renderCalendar(); }
                    catch (err) { message.textContent = err.message; }
                });
            }
            events.appendChild(line);
        });
        calendar.appendChild(events);

        document.getElementById("dayViewButton")
            .classList.toggle("active", calendarView === "day");

        document.getElementById("weekViewButton")
            .classList.toggle("active", calendarView === "week");
    }

    document.getElementById("previousPeriod")
        .addEventListener("click", () => {
            selectedDate = addDays(
                selectedDate,
                calendarView === "week" ? -7 : -1
            );
            renderCalendar();
        });

    document.getElementById("nextPeriod")
        .addEventListener("click", () => {
            selectedDate = addDays(
                selectedDate,
                calendarView === "week" ? 7 : 1
            );
            renderCalendar();
        });

    document.getElementById("todayButton")
        .addEventListener("click", () => {
            selectedDate = new Date();
            renderCalendar();
        });

    document.getElementById("dayViewButton")
        .addEventListener("click", () => {
            calendarView = "day";
            renderCalendar();
        });

    document.getElementById("weekViewButton")
        .addEventListener("click", () => {
            calendarView = "week";
            renderCalendar();
        });

    document.getElementById("createAvailabilityButton")
        .addEventListener("click", () => {
            openAvailabilityModal(selectedDate, 9);
        });

    document.getElementById("cancelAvailabilityButton")
        .addEventListener("click", () => {
            modal.close();
        });

    function validateAvailabilityTime() {
        const invalid = startInput.value &&
            endInput.value &&
            endInput.value <= startInput.value;

        const message = invalid
            ? "End time must be later than start time."
            : "";

        error.textContent = message;
        endInput.setCustomValidity(message);
    }

    startInput.addEventListener("change", validateAvailabilityTime);
    endInput.addEventListener("change", validateAvailabilityTime);

    const saveBlock = p1Field("saveAvailabilityButton");
    saveBlock.disabled = false;
    availabilityForm.addEventListener("submit", async event => {
        event.preventDefault();
        if (!availabilityForm.reportValidity()) return;
        saveBlock.disabled = true;
        try {
            await apiRequest("/availability/blocks" + (editingBlock ? "/" + editingBlock.id : ""), {method:editingBlock?"PATCH":"POST", body:JSON.stringify({
                starts_at:p1Stamp(dateInput.value,startInput.value), ends_at:p1Stamp(dateInput.value,endInput.value),
                status:p1Field("availabilityStatus").value.toUpperCase()
            })});
            modal.close();
            await renderCalendar();
        } catch (err) { error.textContent = err.message; }
        finally { saveBlock.disabled = false; }
    });

    window.addEventListener("pawthy-schedule-updated", renderCalendar);
    renderCalendar();
}
// Appointments - US-12

const appointmentForm = document.getElementById("createAppointmentForm");

if (appointmentForm) {
    const modal = p1Field("createAppointmentModal");
    const ownerSelect = p1Field("appointmentOwner");
    const petSelect = p1Field("appointmentPets");
    const dateInput = p1Field("appointmentDate");
    const startInput = p1Field("appointmentStart");
    const endInput = p1Field("appointmentEnd");
    const reason = p1Field("appointmentReason");
    const notes = p1Field("appointmentNotes");
    const error = p1Field("createAppointmentError");
    const save = p1Field("saveAppointmentButton");
    const table = p1Field("appointmentsTableBody");
    const message = p1Field("appointmentsMessage");
    const detail = p1Field("appointmentDetailsModal");
    const filter = p1Field("appointmentStatusFilter");
    let editing = null, selected = null, petGeneration = 0;
    async function loadPets(selectedIds = []) {
        const generation = ++petGeneration;
        petSelect.replaceChildren();
        petSelect.disabled = true;
        save.disabled = true;
        if (!ownerSelect.value) return;
        try {
            const rows = await p1All("/pet-owners/" + encodeURIComponent(ownerSelect.value) + "/pets", {include_archived:"true"});
            if (generation !== petGeneration) return;
            rows.filter(p => p.clinical_status === "ACTIVE").forEach(p => p1Option(petSelect,p.id,p.name,selectedIds.includes(p.id)));
            petSelect.disabled = false;
            save.disabled = false;
        } catch (err) { if (generation === petGeneration) error.textContent = err.message; }
    }
    function show(a) {
        selected = a;
        const values = {Id:a.id, Owner:a.owner_name || a.owner_id, Pets:a.pets.map(p=>p.pet_name).join(", "),
            Date:p1Date(a.starts_at), Start:p1Time(a.starts_at), End:p1Time(a.ends_at), Status:a.status,
            Reason:a.visit_reason, Notes:a.notes};
        Object.entries(values).forEach(([k,v])=>p1Field("appointmentDetail"+k).textContent=v || "—");
        p1Field("editAppointmentButton").disabled = a.status !== "CONFIRMED";
        p1Field("cancelRecordedAppointment").disabled = a.status !== "CONFIRMED";
        detail.showModal();
    }
    async function load() {
        message.textContent = "Loading appointments…";
        table.replaceChildren();
        const filters = {};
        if (filter.value) filters.status = filter.value;
        if (p1Field("appointmentFrom").value) filters.from = p1Stamp(p1Field("appointmentFrom").value,"00:00");
        if (p1Field("appointmentTo").value) {
            const next = new Date(p1Field("appointmentTo").value + "T00:00:00Z");
            next.setUTCDate(next.getUTCDate()+1);
            filters.to = p1Stamp(next.toISOString().slice(0,10),"00:00");
        }
        try {
            const rows = await p1All("/appointments",filters);
            rows.forEach(a=>{
                const row=table.insertRow();
                [a.id,a.owner_name || a.owner_id,a.pets.map(p=>p.pet_name).join(", "),p1Date(a.starts_at),p1Time(a.starts_at),p1Time(a.ends_at),a.status].forEach(v=>p1Cell(row,v));
                p1Button(row.insertCell(),"Details",()=>show(a));
            });
            message.textContent = rows.length ? "" : "No appointments.";
        } catch (err) { message.textContent=err.message; }
    }
    async function open(a = null) {
        editing=a;
        appointmentForm.reset();
        error.textContent="";
        endInput.setCustomValidity("");
        p1Field("appointmentModalTitle").textContent=a ? "Edit appointment" : "Create appointment";
        dateInput.value=a ? p1Date(a.starts_at) : p1Date(new Date());
        startInput.value=a ? p1Time(a.starts_at) : "09:00";
        endInput.value=a ? p1Time(a.ends_at) : "09:30";
        reason.value=a?.visit_reason || "";
        notes.value=a?.notes || "";
        ownerSelect.replaceChildren();
        p1Option(ownerSelect,"","Select pet owner");
        petSelect.replaceChildren();
        petSelect.disabled=true;
        ownerSelect.disabled=true;
        save.disabled=true;
        modal.showModal();
        try {
            const rows=await p1All("/pet-owners");
            rows.forEach(o=>p1Option(ownerSelect,o.id,o.full_name+" ("+o.id+")",o.id===a?.owner_id));
            ownerSelect.disabled=!!a;
            if(a) await loadPets(a.pets.map(p=>p.pet_id));
        } catch(err) { error.textContent=err.message; }
    }
    p1Field("createAppointmentButton").addEventListener("click",()=>open());
    p1Field("cancelAppointmentForm").addEventListener("click",()=>modal.close());
    p1Field("closeAppointmentDetails").addEventListener("click",()=>detail.close());
    ownerSelect.addEventListener("change",()=>loadPets());
    p1Field("editAppointmentButton").addEventListener("click",()=>{detail.close();open(selected);});
    p1Field("cancelRecordedAppointment").addEventListener("click",async()=>{
        if (!selected || !confirm("Cancel this appointment? History will be retained.")) return;
        const button=p1Field("cancelRecordedAppointment");
        button.disabled=true;
        try { await apiRequest("/appointments/"+selected.id,{method:"PATCH",body:JSON.stringify({status:"CANCELLED"})}); detail.close(); await load(); }
        catch(err){ message.textContent=err.message; detail.close(); }
        finally {button.disabled=false;}
    });
    filter.disabled=false;
    p1Field("filterAppointments").disabled=false;
    p1Field("filterAppointments").addEventListener("click",load);
    appointmentForm.addEventListener("submit",async event=>{
        event.preventDefault();
        const start=p1Stamp(dateInput.value,startInput.value), end=p1Stamp(dateInput.value,endInput.value);
        if (new Date(end)-new Date(start)<600000) {error.textContent="Minimum appointment duration is 10 minutes.";return;}
        const selectedPets=Array.from(petSelect.selectedOptions).map(o=>{
            const old=editing?.pets.find(p=>p.pet_id===o.value);
            return old ? {pet_id:old.pet_id,...(old.visit_type?{visit_type:old.visit_type}:{}),...(old.custom_visit_reason?{custom_visit_reason:old.custom_visit_reason}:{}),...(old.notes?{notes:old.notes}:{})} : {pet_id:o.value};
        });
        if (!selectedPets.length || !ownerSelect.value) {error.textContent="Select an owner and at least one pet.";return;}
        save.disabled=true;
        try {
            const body={starts_at:start,ends_at:end,pets:selectedPets,visit_reason:reason.value,notes:notes.value};
            if(!editing) body.owner_id=ownerSelect.value;
            await apiRequest("/appointments"+(editing?"/"+editing.id:""),{method:editing?"PATCH":"POST",body:JSON.stringify(body)});
            modal.close();await load();
        } catch(err){error.textContent=err.message;}
        finally{save.disabled=false;}
    });
    load();
    const selectedSlot=new URLSearchParams(window.location.search);
    if (/^\d{4}-\d{2}-\d{2}$/.test(selectedSlot.get("date")||"") && /^([01]\d|2[0-2]):[0-5]\d$/.test(selectedSlot.get("start")||"")) {
        open().then(()=>{
            dateInput.value=selectedSlot.get("date");
            startInput.value=selectedSlot.get("start");
            const [h,m]=startInput.value.split(":").map(Number);
            const mins=h*60+m+30;
            endInput.value=String(Math.floor(mins/60)).padStart(2,"0")+":"+String(mins%60).padStart(2,"0");
        });
    }
}
// Vaccination Reminders - US-10

const remindersTable = document.getElementById("remindersTableBody");

if (remindersTable) {
    const modal=p1Field("reminderDetailsModal"), message=p1Field("remindersMessage"), filter=p1Field("reminderStatusFilter");
    let rows=[], owners=new Map();
    filter.disabled=false;
    p1Field("reminderSearch").disabled=false;
    let selectedReminder=null;
    p1Option(filter,"DISCONTINUED","Discontinued");
    function render() {
        const query=p1Field("reminderSearch").value.toLowerCase();
        remindersTable.replaceChildren();
        const filtered=rows.filter(r=>(!filter.value||r.status===filter.value) && [r.pet_name,owners.get(r.owner_id),r.owner_id,r.vaccine_name].join(" ").toLowerCase().includes(query));
        filtered.forEach(r=>{
            const row=remindersTable.insertRow();
            const owner=owners.get(r.owner_id)||r.owner_id;
            [r.pet_name,owner,r.owner_id,r.vaccine_name,r.due_date,r.status].forEach(v=>p1Cell(row,v));
            p1Button(row.insertCell(),"Details",()=>{
                const values={Pet:r.pet_name,Owner:owner,OwnerId:r.owner_id,Vaccine:r.vaccine_name,Due:r.due_date,Status:r.status};
                Object.entries(values).forEach(([k,v])=>p1Field("reminderDetail"+k).textContent=v||"—");
                selectedReminder=r;
                p1Field("recordReminderVaccination").disabled=["COMPLETED","DISCONTINUED"].includes(r.status);
                modal.showModal();
            });
        });
        message.textContent=filtered.length?"":"No vaccination reminders.";
        for(const [id,status] of [["upcomingCount","UPCOMING"],["dueTodayCount","DUE_TODAY"],["overdueCount","OVERDUE"],["completedCount","COMPLETED"]])
            p1Field(id).textContent=rows.filter(r=>r.status===status).length;
    }
    p1Field("closeReminderDetails").addEventListener("click",()=>modal.close());
    p1Field("recordReminderVaccination").addEventListener("click",()=>{
        if(selectedReminder) window.location.href="vet-vaccinations.html?"+new URLSearchParams({previous:selectedReminder.id,pet:selectedReminder.pet_id});
    });
    filter.addEventListener("change",render);
    p1Field("reminderSearch").addEventListener("input",render);
    (async()=>{
        try{
            const statuses=["UPCOMING","DUE_TODAY","OVERDUE","COMPLETED","DISCONTINUED"];
            const [groups,ownerRows]=await Promise.all([Promise.all(statuses.map(status=>p1All("/vaccination-reminders",{status}))),p1All("/pet-owners")]);
            rows=groups.flat().sort((a,b)=>a.due_date.localeCompare(b.due_date));owners=new Map(ownerRows.map(o=>[o.id,o.full_name]));render();
        }catch(err){message.textContent=err.message;}
    })();
}
// Shared Veterinarian Navigation

if (document.body.classList.contains("vet-page")) {
    const navigation = document.querySelector(".sidebar-nav");

    if (navigation) {
        const pages = [
            ["Dashboard", "vet-dashboard.html"],
            ["Pet Owners", "vet-owners.html"],
            ["Pet Profiles", "vet-pets.html"],
            ["Health Observations", "vet-observations.html"],
            ["Clinical Records", "vet-clinical.html"],
            ["Vaccinations", "vet-vaccinations.html"],
            ["Vaccination Reminders", "vet-reminders.html"],
            ["Clinic Availability", "vet-availability.html"],
            ["Appointments", "vet-appointments.html"]
        ];

        const currentPage =
            window.location.pathname.split("/").pop();

        const logoutButton =
            document.getElementById("signOutButton") ||
            document.getElementById("logoutButton");

        navigation.replaceChildren();

        pages.forEach(([label, url]) => {
            const link = document.createElement("a");

            link.href = url;
            link.textContent = label;

            if (currentPage === url) {
                link.classList.add("active");
                link.setAttribute("aria-current", "page");
            }

            navigation.appendChild(link);
        });

        if (logoutButton) {
            navigation.appendChild(logoutButton);
        }
    }
}
// Dashboard Quick Actions

if (document.getElementById("dashboardSection")) {

    const quickActions = {
        "create-pet": "vet-pets.html?create=1",
        "create-record": "vet-clinical.html?create=1",
        "create-vaccination": "vet-vaccinations.html?create=1"
    };

    Object.entries(quickActions).forEach(([action, url]) => {

        const button = document.querySelector(
            `[data-page="${action}"]`
        );

        if (button) {
            button.disabled = false;

            button.addEventListener("click", () => {
                window.location.href = url;
            });
        }
    });
}

// Automatically Open Creation Forms

if (new URLSearchParams(window.location.search).get("create") === "1") {

    const creationButtons = [
        "createPetButton",
        "createClinicalButton"
    ];

    creationButtons.forEach(id => {

        const button = document.getElementById(id);

        if (button && !button.disabled) {
            button.click();
        }
    });
}
// Responsive Mobile Navigation

if (document.body.classList.contains("vet-page")) {

    const sidebar = document.querySelector(".sidebar");
    const nav = document.querySelector(".sidebar-nav");

    if (sidebar && nav) {

        nav.id = "vetNavigation";

        const menuButton = document.createElement("button");

        menuButton.type = "button";
        menuButton.className = "mobile-menu-toggle";
        menuButton.textContent = "☰ Menu";

        menuButton.setAttribute("aria-expanded", "false");
        menuButton.setAttribute("aria-controls", nav.id);

        sidebar.insertBefore(menuButton, nav);

        menuButton.addEventListener("click", () => {

            const isOpen = sidebar.classList.toggle("menu-open");

            menuButton.textContent = isOpen
                ? "✕ Close Menu"
                : "☰ Menu";

            menuButton.setAttribute(
                "aria-expanded",
                String(isOpen)
            );
        });
    }
}

// Edit Pet Profile and Clinical Profile Photo

const editPetForm = document.getElementById("editPetForm");

function openPetEditor(pet) {
    const field = id => document.getElementById(id);

    editPetForm.reset();

    field("editPetId").value = pet.id;
    field("editPetOwner").value = pet.owner_id;
    field("editPetName").value = pet.name;
    field("editPetSpecies").value = pet.species_code.toLowerCase();

    field("editPetSpecies").dispatchEvent(new Event("change"));

    field("editOtherSpecies").value = pet.other_species_name || "";
    field("editPetBreed").value = pet.breed || "";
    field("editPetSex").value = pet.sex.toLowerCase();
    field("editPetLifeStage").value = pet.life_stage;
    field("editPetBirthDate").value = pet.date_of_birth;
    field("editBirthDateType").value = pet.birth_date_accuracy.toLowerCase();

    field("editMicrochipStatus").value = pet.microchip_status.toLowerCase();

    field("editMicrochipStatus").dispatchEvent(new Event("change"));

    field("editMicrochipNumber").value = pet.microchip_number || "";
    field("editPetError").textContent = "";
    field("updatePetButton").disabled = false;

    field("editPetModal").showModal();
}

if (editPetForm) {
    const field = id => document.getElementById(id);

    const species = field("editPetSpecies");
    const lifeStage = field("editPetLifeStage");
    const microchip = field("editMicrochipStatus");
    const birthDate = field("editPetBirthDate");

    const now = new Date();

    birthDate.max = new Date(
        now.getTime() - now.getTimezoneOffset() * 60000
    ).toISOString().split("T")[0];

    const stages = {
        cat: ["Kitten", "Young Adult", "Mature Adult", "Senior"],
        dog: ["Puppy", "Young Adult", "Mature Adult", "Senior"],
        other: ["Juvenile", "Young Adult", "Adult", "Senior"]
    };

    if (!Array.from(field("editPetSex").options)
        .some(option => option.value === "unknown")) {
        field("editPetSex").add(new Option("Unknown", "unknown"));
    }

    species.addEventListener("change", () => {
        const isOther = species.value === "other";

        field("editOtherSpeciesGroup").hidden = !isOther;
        field("editOtherSpecies").required = isOther;

        if (!isOther) {
            field("editOtherSpecies").value = "";
        }

        lifeStage.replaceChildren(
            new Option("Select life stage", "")
        );

        (stages[species.value] || []).forEach(stage => {
            lifeStage.add(new Option(
                stage,
                stage.toUpperCase().replaceAll(" ", "_")
            ));
        });
    });

    microchip.addEventListener("change", () => {
        const hasChip = microchip.value === "yes";

        field("editMicrochipNumberGroup").hidden = !hasChip;
        field("editMicrochipNumber").required = hasChip;

        if (!hasChip) {
            field("editMicrochipNumber").value = "";
        }
    });

    field("cancelEditPetButton").addEventListener("click", () => {
        field("editPetModal").close();
    });

    editPetForm.addEventListener("submit", async event => {
        event.preventDefault();

        const error = field("editPetError");
        const button = field("updatePetButton");

        error.textContent = "";
        button.disabled = true;

        const payload = {
            name: field("editPetName").value.trim(),
            species_code: species.value.toUpperCase(),
            breed: field("editPetBreed").value.trim(),
            sex: field("editPetSex").value.toUpperCase(),
            life_stage: lifeStage.value,
            date_of_birth: birthDate.value,
            birth_date_accuracy: field("editBirthDateType").value.toUpperCase(),
            microchip_status: microchip.value.toUpperCase()
        };

        if (payload.species_code === "OTHER") {
            payload.other_species_name = field("editOtherSpecies").value.trim();
        }

        if (payload.microchip_status === "YES") {
            payload.microchip_number = field("editMicrochipNumber").value.trim();
        }

        try {
            await apiRequest(
                `/pets/${encodeURIComponent(field("editPetId").value)}`,
                {
                    method: "PATCH",
                    body: JSON.stringify(payload)
                }
            );

            field("editPetModal").close();

            alert("Pet profile updated successfully.");

            window.location.reload();

        } catch (err) {
            error.textContent = err.message;
        } finally {
            button.disabled = false;
        }
    });
}


// Clinical Profile Photo Preview

const petPhotoForm = document.getElementById("petPhotoForm");

if (petPhotoForm) {

    const photoModal = document.getElementById("petPhotoModal");
    const photoInput = document.getElementById("petPhotoInput");
    const preview = document.getElementById("petPhotoPreview");
    const placeholder = document.getElementById("petPhotoPlaceholder");
    const error = document.getElementById("petPhotoError");

    let previewUrl = null;

    function clearPhotoPreview() {

        if (previewUrl) {
            URL.revokeObjectURL(previewUrl);
            previewUrl = null;
        }

        preview.removeAttribute("src");
        preview.hidden = true;
        placeholder.hidden = false;
    }

    photoInput.addEventListener("change", () => {

        clearPhotoPreview();

        error.textContent = "";

        const file = photoInput.files[0];

        if (!file) {
            return;
        }

        const allowedTypes = [
            "image/jpeg",
            "image/png",
            "image/webp"
        ];

        if (!allowedTypes.includes(file.type)) {

            error.textContent =
                "Please select a JPG, PNG or WebP image.";

            photoInput.value = "";
            return;
        }

        previewUrl = URL.createObjectURL(file);

        preview.src = previewUrl;
        preview.hidden = false;
        placeholder.hidden = true;
    });

    preview.addEventListener("error", () => {

        clearPhotoPreview();
        photoInput.value = "";

        error.textContent =
            "The selected image could not be opened.";
    });

    document.getElementById("cancelPetPhotoButton")
        .addEventListener("click", () => {
            photoModal.close();
        });

    photoModal.addEventListener("close", () => {

        clearPhotoPreview();
        petPhotoForm.reset();
        error.textContent = "";
    });

    petPhotoForm.addEventListener("submit", event => {

        event.preventDefault();

        error.textContent =
            "Backend integration is pending.";
    });
}
// Edit Clinical Record

const editClinicalForm = document.getElementById("editClinicalForm");

if (editClinicalForm) {

    const editModal = document.getElementById("editClinicalModal");
    const detailsModal = document.getElementById("clinicalDetailsModal");
    const editDate = document.getElementById("editVisitDate");
    const editError = document.getElementById("editClinicalError");

    const now = new Date();
    const localDate = new Date(
        now.getTime() - now.getTimezoneOffset() * 60000
    );

    editDate.max = localDate.toISOString().split("T")[0];

    document.getElementById("editClinicalButton")
        .addEventListener("click", () => {

            editError.textContent = "";

            const fields = {
                editClinicalRecordId: "clinicalDetailId",
                editClinicalPet: "clinicalDetailPet",
                editVisitDate: "clinicalDetailDate",
                editClinicalDiagnosis: "clinicalDetailDiagnosis",
                editClinicalTreatment: "clinicalDetailTreatment",
                editClinicalMedication: "clinicalDetailMedication",
                editClinicalNotes: "clinicalDetailNotes"
            };

            Object.entries(fields).forEach(([target, source]) => {

                const value = document.getElementById(source)
                    .textContent.trim();

                document.getElementById(target).value =
                    value === "—" ? "" : value;

            });

            const visitType = document
                .getElementById("clinicalDetailType")
                .textContent.trim();

            const typeSelect = document.getElementById("editVisitType");

            const matchingOption = Array.from(typeSelect.options)
                .find(option =>
                    option.value.toUpperCase() === visitType ||
                    option.textContent.trim() === visitType
                );

            typeSelect.value = matchingOption
                ? matchingOption.value
                : "";

            detailsModal.close();
            editModal.showModal();

        });

    document.getElementById("cancelEditClinicalButton")
        .addEventListener("click", () => {
            editModal.close();
        });

    editClinicalForm.addEventListener("submit", async event => {
        event.preventDefault();
        const button=p1Field("saveEditClinicalButton");
        button.disabled=true;
        try {
            const body={
                visit_date:p1Field("editVisitDate").value,
                visit_type:p1Field("editVisitType").value.toUpperCase(),
                diagnosis:p1Field("editClinicalDiagnosis").value.trim(),
                treatment:p1Field("editClinicalTreatment").value.trim(),
                prescribed_medication:p1Field("editClinicalMedication").value.trim(),
                additional_clinical_notes:p1Field("editClinicalNotes").value.trim()
            };
            await apiRequest("/pets/"+encodeURIComponent(detailsModal.dataset.petId)+"/medical-records/"+encodeURIComponent(p1Field("editClinicalRecordId").value),{method:"PATCH",body:JSON.stringify(body)});
            editModal.close();window.location.reload();
        } catch(err){editError.textContent=err.message;}
        finally{button.disabled=false;}
    });

}
// Weekly Working Hours and Clinic Contact

const workingHoursForm = document.getElementById("workingHoursForm");

if (workingHoursForm) {

    const modal = document.getElementById("workingHoursModal");
    const error = document.getElementById("workingHoursError");

    const days = [
        "monday",
        "tuesday",
        "wednesday",
        "thursday",
        "friday",
        "saturday",
        "sunday"
    ];

    function validateWorkingHours() {

        let valid = true;

        days.forEach(day => {

            const open = document.getElementById(day + "Open");
            const start = document.getElementById(day + "Start");
            const end = document.getElementById(day + "End");

            end.setCustomValidity("");

            if (open.checked && start.value && end.value) {

                if (end.value <= start.value) {

                    end.setCustomValidity(
                        "Closing time must be after opening time."
                    );

                    valid = false;

                }

            }

        });

        error.textContent = valid
            ? ""
            : "Closing time must be after opening time.";

        return valid;

    }

    days.forEach(day => {

        const open = document.getElementById(day + "Open");
        const start = document.getElementById(day + "Start");
        const end = document.getElementById(day + "End");

        function updateDay() {

            start.disabled = !open.checked;
            end.disabled = !open.checked;

            start.required = open.checked;
            end.required = open.checked;

            if (open.checked) {

                if (!start.value) start.value = "09:00";
                if (!end.value) end.value = "18:00";

            }

            validateWorkingHours();

        }

        open.addEventListener("change", updateDay);
        start.addEventListener("change", validateWorkingHours);
        end.addEventListener("change", validateWorkingHours);

        updateDay();

    });

    let weeklyPeriods = [];
    const weeklySave = p1Field("saveWorkingHoursButton");
    async function loadWeekly() {
        const data = await apiRequest("/veterinarian/schedule");
        weeklyPeriods = data.periods;
        p1Field("workingHoursSummary").textContent = weeklyPeriods.length
            ? weeklyPeriods.map(p => days[p.day_of_week-1] + " " + p.start_time + "–" + p.end_time).join("; ")
            : "No recurring opening hours configured.";
    }
    loadWeekly().catch(err => p1Field("workingHoursSummary").textContent = err.message);
    document.getElementById("editWorkingHoursButton").addEventListener("click", async () => {
        weeklySave.disabled = true;
        modal.showModal();
        try {
            await loadWeekly();
            if (new Set(weeklyPeriods.map(p=>p.day_of_week)).size !== weeklyPeriods.length) {
                error.textContent = "Multiple periods per day exist. This form cannot safely replace them; use the API.";
                return;
            }
            days.forEach((day,index)=>{
                const period=weeklyPeriods.find(p=>p.day_of_week===index+1);
                p1Field(day+"Open").checked=!!period;
                p1Field(day+"Start").value=period?.start_time||"";
                p1Field(day+"End").value=period?.end_time||"";
                p1Field(day+"Open").dispatchEvent(new Event("change"));
            });
            weeklySave.disabled=false;
        } catch(err) {error.textContent=err.message;}
    });

    document.getElementById("cancelWorkingHoursButton")
        .addEventListener("click", () => {

            workingHoursForm.reset();

            days.forEach(day => {

                document.getElementById(day + "Open")
                    .dispatchEvent(new Event("change"));

            });

            error.textContent = "";
            modal.close();

        });

    workingHoursForm.addEventListener("submit", async event => {
        event.preventDefault();
        if (!validateWorkingHours() || !workingHoursForm.reportValidity()) return;
        weeklySave.disabled=true;
        try {
            const periods=days.flatMap((day,index)=>p1Field(day+"Open").checked?[{day_of_week:index+1,start_time:p1Field(day+"Start").value,end_time:p1Field(day+"End").value}]:[]);
            await apiRequest("/veterinarian/schedule",{method:"PUT",body:JSON.stringify({timezone:"Europe/Istanbul",periods})});
            modal.close();await loadWeekly();window.dispatchEvent(new Event("pawthy-schedule-updated"));
        }catch(err){error.textContent=err.message;}
        finally{weeklySave.disabled=false;}
    });

}


// Clinic Contact Number

const clinicContactForm = document.getElementById("clinicContactForm");

if (clinicContactForm) {

    const modal = document.getElementById("clinicContactModal");
    const phone = document.getElementById("clinicPhoneInput");
    const error = document.getElementById("clinicContactError");

    function validateClinicPhone() {

        const normalized = phone.value.replace(/[\s()-]/g, "");

        const valid = /^\+?\d{7,15}$/.test(normalized);

        phone.setCustomValidity(
            valid || !phone.value
                ? ""
                : "Enter a valid phone number."
        );

        error.textContent = valid || !phone.value
            ? ""
            : "Please enter a valid phone number.";

        return valid;

    }

    document.getElementById("editClinicContactButton")
        .addEventListener("click", () => {

            const currentPhone = document
                .getElementById("clinicPhoneDisplay")
                .textContent.trim();

            phone.value = currentPhone === "—"
                ? ""
                : currentPhone;

            phone.setCustomValidity("");
            error.textContent = "";

            modal.showModal();

        });

    phone.addEventListener("input", validateClinicPhone);

    document.getElementById("cancelClinicContactButton")
        .addEventListener("click", () => {

            modal.close();

        });

    let displayMessage = "";
    const contactSave=p1Field("saveClinicContactButton");
    async function loadContact() {
        const data=await apiRequest("/clinic/contact");
        p1Field("clinicPhoneDisplay").textContent=data.phone_number||"—";
        displayMessage=data.display_message||"";
        contactSave.disabled=false;
    }
    loadContact().catch(err=>error.textContent=err.message);
    clinicContactForm.addEventListener("submit", async event => {
        event.preventDefault();
        if (!validateClinicPhone()) return;
        contactSave.disabled=true;
        try{
            await apiRequest("/clinic/contact",{method:"PATCH",body:JSON.stringify({phone_number:phone.value,display_message:displayMessage})});
            modal.close();await loadContact();window.dispatchEvent(new Event("pawthy-schedule-updated"));
        }catch(err){error.textContent=err.message;}
        finally{contactSave.disabled=false;}
    });

}
// Shared Pawthy theme
const savedTheme = localStorage.getItem("pawthy_theme") || "light";
document.documentElement.setAttribute("data-theme", savedTheme);
/* PET PROFILE LIST */

const petsTable = document.getElementById("petsTableBody");

if (petsTable) {
    const petsMessage = document.getElementById("petsMessage");
    const petSearch = document.getElementById("petSearch");

    let allPets = [];

    function renderPets() {
        petsTable.replaceChildren();

        const query = petSearch.value.trim().toLowerCase();

        const filtered = allPets.filter(pet =>
            [pet.id, pet.name, pet.species_code,
             pet.breed, pet.owner_id]
                .some(value =>
                    String(value || "").toLowerCase().includes(query)
                )
        );

        filtered.forEach(pet => {
            const row = document.createElement("tr");

            const values = [
                pet.id,
                pet.name,
                pet.species_code === "OTHER"
                    ? pet.other_species_name
                    : pet.species_code,
                pet.breed || "—",
                pet.sex,
                pet.owner_id
            ];

            values.forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value;
                row.appendChild(cell);
            });

            const actions = document.createElement("td");
            const editButton = document.createElement("button");

            editButton.textContent = "Edit";
            editButton.addEventListener("click", () => {
    openPetEditor(pet);
});

            actions.appendChild(editButton);
            row.appendChild(actions);
            petsTable.appendChild(row);
        });

        petsMessage.textContent = filtered.length
            ? `${filtered.length} pet(s) displayed.`
            : "No pets found.";
    }

    async function loadPets() {
        petsMessage.textContent = "Loading pets...";
        petSearch.disabled = true;

        try {
            let cursor = null;
            const pets = [];

            do {
                const params = new URLSearchParams({
                    limit: "100"
                });

                if (cursor) {
                    params.set("cursor", cursor);
                }

                const data = await apiRequest(
                    `/pets?${params.toString()}`
                );

                pets.push(...data.items);
                cursor = data.next_cursor;

            } while (cursor);

            allPets = pets;
            petSearch.disabled = false;
            renderPets();

        } catch (error) {
            petsMessage.textContent = error.message;
        }
    }

    petSearch.addEventListener("input", renderPets);

    loadPets();
}
/* QUICK BIRTH DATE SELECTION */

function setupBirthDateSelectors(inputId, containerId) {
    const input = document.getElementById(inputId);
    const container = document.getElementById(containerId);

    if (!input || !container) return;

    const year = document.createElement("select");
    const month = document.createElement("select");
    const day = document.createElement("select");

    year.setAttribute("aria-label", "Birth year");
    month.setAttribute("aria-label", "Birth month");
    day.setAttribute("aria-label", "Birth day");

    year.add(new Option("Year", ""));
    month.add(new Option("Month", ""));
    day.add(new Option("Day", ""));

    const currentYear = new Date().getFullYear();

    for (let y = currentYear; y >= currentYear - 100; y--) {
        year.add(new Option(y, y));
    }

    for (let m = 1; m <= 12; m++) {
        month.add(new Option(
            new Date(2000, m - 1, 1)
                .toLocaleString("en", { month: "long" }),
            m
        ));
    }

    function updateDays() {
        const previous = day.value;

        day.replaceChildren(new Option("Day", ""));

        if (!year.value || !month.value) return;

        const count = new Date(
            Number(year.value),
            Number(month.value),
            0
        ).getDate();

        for (let d = 1; d <= count; d++) {
            day.add(new Option(d, d));
        }

        day.value = previous;
    }

    function updateDate() {
        if (!year.value || !month.value || !day.value) {
            input.value = "";
            return;
        }

        input.value =
            `${year.value}-${month.value.padStart(2, "0")}-${day.value.padStart(2, "0")}`;
    }

    function syncSelectors() {
        const parts = input.value.split("-");

        year.value = parts[0] || "";
        month.value = parts[1] ? Number(parts[1]) : "";

        updateDays();

        day.value = parts[2] ? Number(parts[2]) : "";
    }

    year.addEventListener("change", () => {
        updateDays();
        updateDate();
    });

    month.addEventListener("change", () => {
        updateDays();
        updateDate();
    });

    day.addEventListener("change", updateDate);
    input.addEventListener("change", syncSelectors);

    const modal = input.closest("dialog");

    if (modal) {
        new MutationObserver(syncSelectors).observe(modal, {
            attributes: true,
            attributeFilter: ["open"]
        });
    }

    container.style.display = "grid";
    container.style.gridTemplateColumns = "repeat(3, minmax(0, 1fr))";
    container.style.gap = "8px";

    container.append(year, month, day);
}

setupBirthDateSelectors(
    "petBirthDate",
    "petBirthDateSelectors"
);

setupBirthDateSelectors(
    "editPetBirthDate",
    "editPetBirthDateSelectors"
);
/* HEALTH OBSERVATIONS API */

const observationsTable = document.getElementById("observationsTableBody");

if (observationsTable) {
    const field = id => document.getElementById(id);

    const petSelect = field("observationPet");
    const fromDate = field("observationFrom");
    const toDate = field("observationTo");
    const filterButton = field("filterObservations");
    const message = field("observationsMessage");

    let pets = [];
    let requestId = 0;

    async function fetchAll(path, filters = {}) {
        const items = [];
        let cursor = null;

        do {
            const params = new URLSearchParams({
                limit: "100",
                ...filters
            });

            if (cursor) params.set("cursor", cursor);

            const data = await apiRequest(
                `${path}?${params.toString()}`
            );

            items.push(...data.items);
            cursor = data.next_cursor;

        } while (cursor);

        return items;
    }

    function formatDate(value) {
        return value
            ? new Date(value).toLocaleString("en-GB", {
                timeZone: "Europe/Istanbul"
            })
            : "—";
    }

    function formatSymptoms(observation) {
        if (observation.normal_no_concerns) {
            return "Normal / No Concerns";
        }

        return (observation.observations || [])
            .map(item => {
                const name = item.symptom_code
                    .replaceAll("_", " ");

                return item.custom_description
                    ? `${name}: ${item.custom_description}`
                    : name;
            }).join(", ") || "—";
    }

    function showDetails(observation, pet) {
        field("detailPetName").textContent = pet.name;
        field("detailOwnerId").textContent = pet.owner_id;

        field("detailObservationDate").textContent =
            formatDate(observation.observed_at);

        field("detailCreatedAt").textContent =
            formatDate(observation.created_at);

        field("detailSymptoms").textContent =
            formatSymptoms(observation);

        field("detailNotes").textContent =
            observation.notes || "—";

        field("observationDetailsModal").showModal();
    }

    async function loadObservations() {
        const currentRequest = ++requestId;

        observationsTable.replaceChildren();

        const pet = pets.find(p => p.id === petSelect.value);

        if (!pet) {
            message.textContent = "Please select a pet.";
            return;
        }

        if (fromDate.value && toDate.value &&
            fromDate.value > toDate.value) {
            message.textContent =
                "From Date cannot be later than To Date.";
            return;
        }

        message.textContent = "Loading observations...";

        const filters = {};

        if (fromDate.value) {
            filters.from_date = fromDate.value;
        }

        if (toDate.value) {
            filters.to_date = toDate.value;
        }

        try {
            const observations = await fetchAll(
                `/pets/${encodeURIComponent(pet.id)}/observations`,
                filters
            );

            if (currentRequest !== requestId) return;

            observations.forEach(observation => {
                const row = document.createElement("tr");

                const values = [
                    formatDate(observation.observed_at),
                    pet.name,
                    pet.owner_id,
                    formatSymptoms(observation),
                    observation.notes || "—"
                ];

                values.forEach(value => {
                    const cell = document.createElement("td");
                    cell.textContent = value;
                    row.appendChild(cell);
                });

                const actions = document.createElement("td");
                const button = document.createElement("button");

                button.type = "button";
                button.textContent = "View Details";

                button.addEventListener("click", () => {
                    showDetails(observation, pet);
                });

                actions.appendChild(button);
                row.appendChild(actions);
                observationsTable.appendChild(row);
            });

            message.textContent = observations.length
                ? `${observations.length} observation(s) found.`
                : "No health observations found.";

        } catch (error) {
            if (currentRequest !== requestId) return;

            message.textContent =
                error.message || "Unable to load observations.";
        }
    }

    async function initializeObservations() {
        message.textContent = "Loading pets...";

        try {
            pets = await fetchAll("/pets");

            petSelect.replaceChildren(
                new Option("Select a pet", "")
            );

            pets.forEach(pet => {
                petSelect.add(new Option(
                    `${pet.name} (${pet.owner_id})`,
                    pet.id
                ));
            });

            petSelect.disabled = false;
            fromDate.disabled = false;
            toDate.disabled = false;
            filterButton.disabled = false;

            message.textContent = pets.length
                ? "Please select a pet."
                : "No registered pets found.";

        } catch (error) {
            message.textContent =
                error.message || "Unable to load pets.";
        }
    }

    petSelect.addEventListener("change", loadObservations);

    filterButton.addEventListener("click", loadObservations);

    field("closeObservationDetails")
        .addEventListener("click", () => {
            field("observationDetailsModal").close();
        });

    initializeObservations();
}
/* CLINICAL RECORDS API */

const clinicalTable = document.getElementById("clinicalTableBody");

if (clinicalTable) {
    const field = id => document.getElementById(id);

    const search = field("clinicalSearch");
    const message = field("clinicalMessage");
    const petSelect = field("clinicalPet");

    let records = [];

    async function fetchAllClinical(path) {
        const items = [];
        let cursor = null;

        do {
            const params = new URLSearchParams({
                limit: "100"
            });

            if (cursor) params.set("cursor", cursor);

            const data = await apiRequest(
                `${path}?${params.toString()}`
            );

            items.push(...data.items);
            cursor = data.next_cursor;

        } while (cursor);

        return items;
    }

    function showClinicalDetails(record) {
        const details = {
            clinicalDetailId: record.id,
            clinicalDetailPet: record.petName,
            clinicalDetailDate: record.visit_date,
            clinicalDetailType: record.visit_type,
            clinicalDetailReason: record.reason_for_visit,
            clinicalDetailFindings: record.clinical_findings,
            clinicalDetailDiagnosis: record.diagnosis,
            clinicalDetailTreatment: record.treatment,
            clinicalDetailMedication: record.prescribed_medication,
            clinicalDetailNotes: record.additional_clinical_notes
        };

        Object.entries(details).forEach(([id, value]) => {
            field(id).textContent = value || "—";
        });

        field("editClinicalButton").disabled = false;
        field("saveEditClinicalButton").disabled = false;
        field("clinicalDetailsModal").dataset.petId = record.pet_id;
        field("clinicalDetailsModal").showModal();
    }

    function renderClinicalRecords() {
        clinicalTable.replaceChildren();

        const query = search.value.trim().toLowerCase();

        const filtered = records.filter(record =>
            [
                record.id,
                record.petName,
                record.visit_date,
                record.visit_type,
                record.diagnosis
            ].some(value =>
                String(value || "").toLowerCase().includes(query)
            )
        );

        filtered.forEach(record => {
            const row = document.createElement("tr");

            const values = [
                record.id,
                record.petName,
                record.visit_date,
                record.visit_type,
                record.diagnosis
            ];

            values.forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value || "—";
                row.appendChild(cell);
            });

            const actions = document.createElement("td");
            const button = document.createElement("button");

            button.type = "button";
            button.textContent = "View Details";

            button.addEventListener("click", () => {
                showClinicalDetails(record);
            });

            actions.appendChild(button);
            row.appendChild(actions);
            clinicalTable.appendChild(row);
        });

        message.textContent = filtered.length
            ? `${filtered.length} clinical record(s) found.`
            : "No clinical records found.";
    }

    async function initializeClinicalRecords() {
        message.textContent = "Loading clinical records...";

        try {
            const pets = await fetchAllClinical("/pets");

            petSelect.replaceChildren(
                new Option("Select a pet", "")
            );

            pets.forEach(pet => {
                petSelect.add(new Option(
                    `${pet.name} (${pet.owner_id})`,
                    pet.id
                ));
            });

            petSelect.disabled = false;

            const loadedRecords = [];

            for (const pet of pets) {
                const petRecords = await fetchAllClinical(
                    `/pets/${encodeURIComponent(pet.id)}/medical-records`
                );

                petRecords.forEach(record => {
                    loadedRecords.push({
                        ...record,
                        petName: pet.name
                    });
                });
            }

            records = loadedRecords.sort((a, b) =>
                b.visit_date.localeCompare(a.visit_date)
            );

            search.disabled = false;

            renderClinicalRecords();

        } catch (error) {
            message.textContent =
                error.message || "Unable to load clinical records.";
        }
    }

    search.addEventListener("input", renderClinicalRecords);

    field("saveClinicalButton").disabled = true;

    initializeClinicalRecords();
}/* DASHBOARD API INTEGRATION */

if (document.getElementById("dashboardSection")) {

    async function fetchDashboardItems(path) {
        const items = [];
        let cursor = null;

        do {
            const params = new URLSearchParams({
                limit: "100"
            });

            if (cursor) {
                params.set("cursor", cursor);
            }

            const data = await apiRequest(
                `${path}?${params.toString()}`
            );

            items.push(...data.items);
            cursor = data.next_cursor;

        } while (cursor);

        return items;
    }

    async function loadDashboard() {

        const ownerCount = document.getElementById("ownerCount");
        const petCount = document.getElementById("petCount");
        const recordCount = document.getElementById("recordCount");
        const appointmentCount = document.getElementById("appointmentCount");

        ownerCount.textContent = "...";
        petCount.textContent = "...";
        recordCount.textContent = "...";

        appointmentCount.textContent = "...";
        appointmentCount.title = "Upcoming confirmed appointments";

        try {
            const appointments = await p1All("/appointments", {
                status: "CONFIRMED", from: new Date().toISOString()
            });
            appointmentCount.textContent = appointments.length;
        } catch (error) {
            appointmentCount.textContent = "—";
            appointmentCount.title = error.message || "Unable to load appointments.";
        }

        try {
            const owners = await fetchDashboardItems("/pet-owners");
            ownerCount.textContent = owners.length;

        } catch (error) {
            ownerCount.textContent = "—";
            ownerCount.title = error.message;
        }

        try {
            const pets = await fetchDashboardItems("/pets");
            petCount.textContent = pets.length;

            let totalRecords = 0;

            for (const pet of pets) {
                const records = await fetchDashboardItems(
                    `/pets/${encodeURIComponent(pet.id)}/medical-records`
                );

                totalRecords += records.length;
            }

            recordCount.textContent = totalRecords;

        } catch (error) {
            if (petCount.textContent === "...") {
                petCount.textContent = "—";
            }

            recordCount.textContent = "—";
            recordCount.title = error.message;
        }
    }

    loadDashboard();
}