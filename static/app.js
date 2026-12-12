// Beginner-level JavaScript for Stage 2.
// It talks to the FastAPI backend with fetch(), then updates the HTML tables.

let lastReport = null;
let reportRequest = 0;
let editingVersion = null;

async function requestJson(url, options) {
    const response = await fetch(url, options);
    if (!response.ok) {
        const error = await response.json().catch(() => ({}));
        const detail = Array.isArray(error.detail)
            ? error.detail.map(item => item.loc.at(-1) + ": " + item.msg).join(" ")
            : error.detail;
        throw new Error(detail || "Request failed (" + response.status + ").");
    }
    return response.json();
}

function addCells(row, values) {
    for (const value of values) {
        row.insertCell().textContent = value ?? "";
    }
}

function showPanel(name) {
    document.getElementById("req1").className = "panel";
    document.getElementById("req2").className = "panel";
    document.getElementById("btn-req1").className = "";
    document.getElementById("btn-req2").className = "";

    document.getElementById(name).className = "panel visible";
    document.getElementById("btn-" + name).className = "active";
}

function showMessage(id, text, isError) {
    const box = document.getElementById(id);
    box.textContent = text;
    if (isError) {
        box.className = "message error";
    } else {
        box.className = "message";
    }
}

function getPlayerFormData() {
    return {
        version: editingVersion,
        name: document.getElementById("name").value,
        nationality: document.getElementById("nationality").value,
        age: Number(document.getElementById("age").value),
        scout_rating: Number(document.getElementById("scout_rating").value),
        team_id: Number(document.getElementById("team_id").value),
        position_id: Number(document.getElementById("position_id").value)
    };
}

function clearForm() {
    editingVersion = null;
    document.getElementById("player_id").value = "";
    document.getElementById("name").value = "";
    document.getElementById("nationality").value = "";
    document.getElementById("age").value = 21;
    document.getElementById("scout_rating").value = 7.5;
    document.getElementById("form-title").textContent = "Insert a new player";
}

// Load teams from /api/teams and put them into both drop-downs.
function loadTeams() {
    requestJson("/api/teams")
        .then(function (teams) {
            const insertSelect = document.getElementById("team_id");
            const reportSelect = document.getElementById("report_team_id");
            insertSelect.innerHTML = "";
            reportSelect.innerHTML = "";

            const anyOption = document.createElement("option");
            anyOption.value = "";
            anyOption.textContent = "Any team";
            reportSelect.appendChild(anyOption);

            let i = 0;
            while (i < teams.length) {
                const team = teams[i];

                const option1 = document.createElement("option");
                option1.value = team.team_id;
                option1.textContent = team.name;
                insertSelect.appendChild(option1);

                const option2 = document.createElement("option");
                option2.value = team.team_id;
                option2.textContent = team.name;
                reportSelect.appendChild(option2);

                i = i + 1;
            }
        })
        .catch(error => showMessage("req1-message", error.message, true));
}

// Load positions from /api/positions into a drop-down AND check-boxes.
function loadPositions() {
    requestJson("/api/positions")
        .then(function (positions) {
            const select = document.getElementById("position_id");
            const box = document.getElementById("report_positions");
            select.innerHTML = "";
            box.innerHTML = "";

            let i = 0;
            while (i < positions.length) {
                const pos = positions[i];

                const option = document.createElement("option");
                option.value = pos.position_id;
                option.textContent = pos.position_name;
                select.appendChild(option);

                const label = document.createElement("label");
                const checkbox = document.createElement("input");
                checkbox.type = "checkbox";
                checkbox.value = pos.position_id;
                checkbox.className = "pos-check";
                label.appendChild(checkbox);
                label.appendChild(document.createTextNode(" " + pos.position_name));
                box.appendChild(label);

                i = i + 1;
            }
        })
        .catch(error => showMessage("req1-message", error.message, true));
}

function loadPlayers() {
    requestJson("/api/players")
        .then(function (players) {
            const tbody = document.getElementById("player-table");
            tbody.innerHTML = "";

            let i = 0;
            while (i < players.length) {
                const p = players[i];
                const tr = document.createElement("tr");
                addCells(tr, [p.player_id, p.name, p.team_name, p.position_name,
                    p.age, p.scout_rating, p.nationality]);
                const actions = tr.insertCell();
                const edit = document.createElement("button");
                edit.className = "action";
                edit.textContent = "Edit";
                edit.onclick = () => editPlayer(p);
                const remove = document.createElement("button");
                remove.className = "action danger";
                remove.textContent = "Delete";
                remove.onclick = () => deletePlayer(p.player_id, p.version);
                actions.append(edit, " ", remove);
                tbody.appendChild(tr);
                i = i + 1;
            }
        })
        .catch(error => showMessage("req1-message", error.message, true));
}

function savePlayer() {
    const data = getPlayerFormData();
    if (data.name.trim() === "") {
        showMessage("req1-message", "Please enter a player name.", true);
        return;
    }

    if (document.getElementById("age").value === "" || document.getElementById("scout_rating").value === "") {
        showMessage("req1-message", "Enter an age and a scout rating.", true);
        return;
    }

    const playerId = document.getElementById("player_id").value;
    let url = "/api/players";
    let method = "POST";

    if (playerId !== "") {
        url = "/api/players/" + playerId;
        method = "PUT";
    }

    requestJson(url, {
        method: method,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data)
    })
        .then(function (result) {
            showMessage("req1-message", result.message + "  (reload the report to see the change)");
            clearForm();
            loadPlayers();
        })
        .catch(error => showMessage("req1-message", error.message, true));
}

function editPlayer(player) {
    editingVersion = player.version;
    for (const field of ["player_id", "name", "nationality", "age", "scout_rating", "team_id", "position_id"]) {
        document.getElementById(field).value = player[field] ?? "";
    }
    document.getElementById("form-title").textContent = "Update player #" + player.player_id;
    showMessage("req1-message", "Loaded " + player.name + ". Change a field and click Save.");
    document.getElementById("name").focus();
}

function deletePlayer(playerId, version) {
    const ok = confirm("Delete player #" + playerId + "?");
    if (!ok) {
        return;
    }

    requestJson("/api/players/" + playerId + "?version=" + version, { method: "DELETE" })
        .then(function (result) {
            showMessage("req1-message", result.message);
            clearForm();
            loadPlayers();
        })
        .catch(error => showMessage("req1-message", error.message, true));
}

function getReportFilters() {
    const minAge = document.getElementById("min_age").value;
    const maxAge = document.getElementById("max_age").value;
    const minRating = document.getElementById("min_rating").value;
    const maxRating = document.getElementById("max_rating").value;
    const teamId = document.getElementById("report_team_id").value;

    let url = "/api/report?min_age=" + minAge +
        "&max_age=" + maxAge +
        "&min_rating=" + minRating +
        "&max_rating=" + maxRating;

    if (teamId !== "") {
        url = url + "&team_id=" + teamId;
    }

    const teamLabel = document.getElementById("report_team_id").selectedOptions[0]?.textContent || "Any team";
    const selectedPositions = document.querySelectorAll(".pos-check:checked");
    const positionLabels = [];
    for (const checkbox of selectedPositions) {
        url += "&position_ids=" + checkbox.value;
        positionLabels.push(checkbox.parentElement.textContent.trim());
    }
    const summary = "Age " + minAge + "–" + maxAge + " · Rating " + minRating + "–" + maxRating
        + " · " + teamLabel + " · " + (positionLabels.join(", ") || "Any position");
    return { url, summary };
}

function fillReportTable(tbodyId, rows) {
    const tbody = document.getElementById(tbodyId);
    tbody.innerHTML = "";

    if (rows.length === 0) {
        const tr = document.createElement("tr");
        tr.innerHTML = "<td colspan='5'>No players match these filters.</td>";
        tbody.appendChild(tr);
        return;
    }

    let i = 0;
    while (i < rows.length) {
        const p = rows[i];
        const tr = document.createElement("tr");
        addCells(tr, [p.name, p.team_name, p.position_name, p.age, p.scout_rating]);
        tbody.appendChild(tr);
        i = i + 1;
    }
}

async function runReport() {
    const request = ++reportRequest;
    const filters = getReportFilters();
    const saveButton = document.getElementById("save-before");
    saveButton.disabled = true;
    try {
        const rows = await requestJson(filters.url);
        if (request !== reportRequest) return;
        lastReport = { rows, summary: filters.summary };
        showReport("after", lastReport);
        saveButton.disabled = false;
        showMessage("req2-message", "Report loaded.");
    } catch (error) {
        if (request !== reportRequest) return;
        showMessage("req2-message", error.message, true);
    }
}

function showReport(side, report) {
    fillReportTable(side + "-table", report.rows);
    const firstRow = report.rows[0];
    const count = report.rows.length;
    const statistics = firstRow
        ? " · Avg. age " + Number(firstRow.average_age).toFixed(1) +
          " · Avg. rating " + Number(firstRow.average_rating).toFixed(1)
        : "";
    document.getElementById(side + "-filters").textContent =
        report.summary + " · " + count +
        (count === 1 ? " matching player" : " matching players") + statistics;
}

function saveBeforeSnapshot() {
    if (lastReport === null) return;
    showReport("before", lastReport);
    showMessage("req2-message", "Saved as BEFORE. Change a player, then run the report again with the same filters.");
}

// When the page first loads, fill drop-downs from the database and show players.
loadTeams();
loadPositions();
loadPlayers();
