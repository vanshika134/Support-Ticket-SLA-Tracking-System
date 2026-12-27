
const API_URL = "";

// LOGIN
const loginForm = document.getElementById("loginForm");

if (loginForm) {
    loginForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const email = document.getElementById("email").value;
        const password = document.getElementById("password").value;
        const message = document.getElementById("loginMessage");

        const formData = new URLSearchParams();
        formData.append("username", email);
        formData.append("password", password);

        try {
            const response = await fetch(API_URL + "/api/auth/login", {
                method: "POST",
                headers: {
                    "Content-Type": "application/x-www-form-urlencoded"
                },
                body: formData
            });

            const data = await response.json();

            if (!response.ok) {
                message.textContent = data.detail || "Login failed.";
                return;
            }

            localStorage.setItem("access_token", data.access_token);
            window.location.href = "/dashboard";

        } catch (error) {
            message.textContent = "Unable to connect to the server.";
        }
    });
}


// LOGOUT
function logout() {
    localStorage.removeItem("access_token");
    window.location.href = "/login";
}


// DASHBOARD
async function loadDashboard() {
    const token = localStorage.getItem("access_token");

    if (!token) {
        window.location.href = "/login";
        return;
    }

    const headers = {
        "Authorization": "Bearer " + token
    };

    try {
        const userResponse = await fetch("/api/auth/me", {
            headers: headers
        });

        if (!userResponse.ok) {
            logout();
            return;
        }

        const user = await userResponse.json();

        document.getElementById("userName").textContent = user.name;
        document.getElementById("userRole").textContent =
            "Welcome, " + user.role;

        const statsResponse = await fetch(
            "/api/dashboard/summary",
            { headers: headers }
        );

        if (!statsResponse.ok) {
            throw new Error("Could not load dashboard statistics.");
        }

        
const stats = await statsResponse.json();
const summary = stats.summary || {};

document.getElementById("totalTickets").textContent =
    summary.total_tickets ?? 0;

document.getElementById("openTickets").textContent =
    summary.open ?? 0;

document.getElementById("assignedTickets").textContent =
    summary.assigned ?? 0;

document.getElementById("progressTickets").textContent =
    summary.in_progress ?? 0;

document.getElementById("resolvedTickets").textContent =
    summary.resolved ?? 0;

document.getElementById("overdueTickets").textContent =
    summary.overdue ?? 0;


    } catch (error) {
        document.getElementById("dashboardMessage").textContent =
            "Unable to load dashboard data.";
    }
}

if (document.getElementById("userName")) {
    loadDashboard();
}


// CREATE TICKET
const createTicketForm = document.getElementById("createTicketForm");

if (createTicketForm) {
    createTicketForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const token = localStorage.getItem("access_token");
        const message = document.getElementById("createTicketMessage");

        if (!token) {
            window.location.href = "/login";
            return;
        }

        const ticketData = {
            title: document.getElementById("ticketTitle").value,
            description: document.getElementById("ticketDescription").value,
            category: document.getElementById("ticketCategory").value,
            priority: document.getElementById("ticketPriority").value
        };

        try {
            const response = await fetch("/api/tickets", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": "Bearer " + token
                },
                body: JSON.stringify(ticketData)
            });

            const data = await response.json();

            if (!response.ok) {
                message.textContent = data.detail || "Ticket creation failed.";
                return;
            }

            message.textContent =
                "Ticket created successfully: " + data.ticket_number;

            createTicketForm.reset();

        } catch (error) {
            message.textContent = "Unable to connect to the server.";
        }
    });
}


// LOAD AND SEARCH TICKETS
async function loadTickets() {
    const token = localStorage.getItem("access_token");
    const tableBody = document.getElementById("ticketsTableBody");
    const message = document.getElementById("ticketsMessage");

    if (!tableBody) return;

    if (!token) {
        window.location.href = "/login";
        return;
    }

    const params = new URLSearchParams();

    const filters = {
        ticket_number: "searchNumber",
        title: "searchTitle",
        status: "filterStatus",
        priority: "filterPriority",
        category: "filterCategory",
        start_date: "startDate",
        end_date: "endDate"
    };

    for (const [parameter, elementId] of Object.entries(filters)) {
        const value = document.getElementById(elementId).value;
        if (value) {
            params.append(parameter, value);
        }
    }

    tableBody.replaceChildren();

    try {
        const response = await fetch(
            "/api/tickets?" + params.toString(),
            {
                headers: {
                    "Authorization": "Bearer " + token
                }
            }
        );

        const data = await response.json();

        if (!response.ok) {
            message.textContent = data.detail || "Unable to load tickets.";
            return;
        }

        if (data.length === 0) {
            const row = tableBody.insertRow();
            const cell = row.insertCell();
            cell.colSpan = 7;
            cell.textContent = "No tickets found.";
            return;
        }

        data.forEach(ticket => {
            const row = tableBody.insertRow();

            const values = [
                ticket.ticket_number,
                ticket.title,
                ticket.category,
                ticket.priority,
                ticket.status,
                ticket.created_at
                    ? new Date(ticket.created_at).toLocaleDateString()
                    : "N/A"
            ];

            values.forEach(value => {
                const cell = row.insertCell();
                cell.textContent = value ?? "N/A";
            });

            const actionCell = row.insertCell();
            const link = document.createElement("a");
            link.href = "/tickets/" + ticket.id;
            link.textContent = "View";
            actionCell.appendChild(link);
        });

        message.textContent = data.length + " ticket(s) found.";

    } catch (error) {
        message.textContent = "Unable to connect to the server.";
    }
}


// FILTER BUTTON
const searchButton = document.getElementById("searchTicketsButton");

if (searchButton) {
    searchButton.addEventListener("click", loadTickets);
}


// CLEAR FILTERS
const clearButton = document.getElementById("clearFiltersButton");

if (clearButton) {
    clearButton.addEventListener("click", function () {
        document.getElementById("searchNumber").value = "";
        document.getElementById("searchTitle").value = "";
        document.getElementById("filterStatus").value = "";
        document.getElementById("filterPriority").value = "";
        document.getElementById("filterCategory").value = "";
        document.getElementById("startDate").value = "";
        document.getElementById("endDate").value = "";

        loadTickets();
    });
}


// LOAD TICKETS WHEN LIST PAGE OPENS
if (document.getElementById("ticketsTableBody")) {
    loadTickets();
}


// TICKET DETAILS PAGE
async function loadTicketDetails() {
    const token = localStorage.getItem("access_token");

    if (!token) {
        window.location.href = "/login";
        return;
    }

    const headers = {
        "Authorization": "Bearer " + token
    };

    const message = document.getElementById("detailMessage");

    try {
        const response = await fetch("/api/tickets/" + TICKET_ID, {
            headers: headers
        });

        const ticket = await response.json();

        if (!response.ok) {
            message.textContent = ticket.detail || "Ticket not found.";
            return;
        }

        document.getElementById("detailTitle").textContent = ticket.title;
        document.getElementById("detailNumber").textContent = ticket.ticket_number;
        document.getElementById("detailDescription").textContent = ticket.description;
        document.getElementById("detailCategory").textContent = ticket.category;
        document.getElementById("detailPriority").textContent = ticket.priority;
        document.getElementById("detailStatus").textContent = ticket.status;
        document.getElementById("detailCreated").textContent =
            ticket.created_at
                ? new Date(ticket.created_at).toLocaleString()
                : "N/A";

        const slaResponse = await fetch(
            "/api/tickets/" + TICKET_ID + "/sla",
            { headers: headers }
        );

        const sla = await slaResponse.json();

        if (slaResponse.ok) {
            document.getElementById("detailDue").textContent =
                sla.sla_due_at
                    ? new Date(sla.sla_due_at).toLocaleString()
                    : "N/A";

            document.getElementById("detailSla").textContent =
                sla.sla_status || "Unknown";
        }

        message.textContent = "Ticket loaded successfully.";

        await loadComments();
        await loadTicketHistory();

    } catch (error) {
        message.textContent = "Unable to load ticket details.";
    }
}


// LOAD COMMENTS
async function loadComments() {
    const token = localStorage.getItem("access_token");
    const container = document.getElementById("commentsList");

    try {
        const response = await fetch(
            "/api/tickets/" + TICKET_ID + "/comments",
            {
                headers: {
                    "Authorization": "Bearer " + token
                }
            }
        );

        const comments = await response.json();

        if (!response.ok) {
            container.textContent = "Unable to load comments.";
            return;
        }

        container.replaceChildren();

        if (comments.length === 0) {
            container.textContent = "No comments yet.";
            return;
        }

        comments.forEach(comment => {
            const item = document.createElement("div");
            item.className = "comment-item";

            const content = document.createElement("p");
            content.textContent = comment.content;

            const meta = document.createElement("small");
            meta.className = "muted-text";
            meta.textContent =
                "User ID: " + comment.user_id +
                " | " + new Date(comment.created_at).toLocaleString();

            item.append(content, meta);
            container.appendChild(item);
        });

    } catch (error) {
        container.textContent = "Unable to connect to the server.";
    }
}


// POST COMMENT
const commentForm = document.getElementById("commentForm");

if (commentForm) {
    commentForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const token = localStorage.getItem("access_token");
        const message = document.getElementById("commentMessage");

        try {
            const response = await fetch(
                "/api/tickets/" + TICKET_ID + "/comments",
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "Authorization": "Bearer " + token
                    },
                    body: JSON.stringify({
                        content: document.getElementById("commentContent").value
                    })
                }
            );

            const data = await response.json();

            if (!response.ok) {
                message.textContent = data.detail || "Could not post comment.";
                return;
            }

            message.textContent = "Comment posted successfully.";
            commentForm.reset();
            await loadComments();
            await loadTicketHistory();

        } catch (error) {
            message.textContent = "Unable to connect to the server.";
        }
    });
}


// UPDATE TICKET STATUS
const updateStatusButton =
    document.getElementById("updateStatusButton");

if (updateStatusButton) {
    updateStatusButton.addEventListener("click", async function () {
        const token = localStorage.getItem("access_token");
        const status = document.getElementById("newTicketStatus").value;
        const message = document.getElementById("statusMessage");

        if (!status) {
            message.textContent = "Please select a status.";
            return;
        }

        try {
            const response = await fetch(
                "/api/tickets/" + TICKET_ID + "/status",
                {
                    method: "PATCH",
                    headers: {
                        "Content-Type": "application/json",
                        "Authorization": "Bearer " + token
                    },
                    body: JSON.stringify({ status: status })
                }
            );

            const data = await response.json();

            if (!response.ok) {
                message.textContent = data.detail || "Status update failed.";
                return;
            }

            message.textContent = "Ticket status updated.";
            document.getElementById("newTicketStatus").value = "";

            await loadTicketDetails();
            await loadTicketHistory();

        } catch (error) {
            message.textContent = "Unable to connect to the server.";
        }
    });
}


// LOAD AUDIT HISTORY
async function loadTicketHistory() {
    const token = localStorage.getItem("access_token");
    const container = document.getElementById("historyList");

    try {
        const response = await fetch(
            "/api/tickets/" + TICKET_ID + "/history",
            {
                headers: {
                    "Authorization": "Bearer " + token
                }
            }
        );

        const events = await response.json();

        if (!response.ok) {
            container.textContent = "Unable to load history.";
            return;
        }

        container.replaceChildren();

        if (events.length === 0) {
            container.textContent = "No activity recorded.";
            return;
        }

        events.forEach(event => {
            const item = document.createElement("div");
            item.className = "history-item";

            const heading = document.createElement("strong");
            heading.textContent = event.event_type;

            const description = document.createElement("p");
            description.textContent =
                "Old: " + (event.old_value || "N/A") +
                " | New: " + (event.new_value || "N/A");

            const meta = document.createElement("small");
            meta.className = "muted-text";
            meta.textContent =
                "Actor ID: " + event.actor_id +
                " | " + new Date(event.created_at).toLocaleString();

            item.append(heading, description, meta);
            container.appendChild(item);
        });

    } catch (error) {
        container.textContent = "Unable to connect to the server.";
    }
}


// INITIALIZE TICKET DETAIL PAGE
if (typeof TICKET_ID !== "undefined") {
    loadTicketDetails();
}



// ADMIN PANEL
async function loadAdminUsers() {
    const token = localStorage.getItem("access_token");
    const tableBody = document.getElementById("usersTableBody");
    const message = document.getElementById("adminUsersMessage");

    if (!tableBody) return;

    if (!token) {
        window.location.href = "/login";
        return;
    }

    try {
        const response = await fetch("/api/users", {
            headers: {
                "Authorization": "Bearer " + token
            }
        });

        const users = await response.json();

        if (!response.ok) {
            message.textContent =
                response.status === 403
                    ? "Administrator access required."
                    : (users.detail || "Unable to load users.");
            return;
        }

        tableBody.replaceChildren();

        users.forEach(user => {
            const row = tableBody.insertRow();

            [
                user.id,
                user.name,
                user.email,
                user.role,
                user.is_active ? "Yes" : "No"
            ].forEach(value => {
                const cell = row.insertCell();
                cell.textContent = value;
            });

            const actionCell = row.insertCell();

            if (user.is_active) {
                const roleSelect = document.createElement("select");

                ["Employee", "Support Agent", "Administrator"]
                    .forEach(role => {
                        const option = document.createElement("option");
                        option.value = role;
                        option.textContent = role;
                        roleSelect.appendChild(option);
                    });

                roleSelect.value = user.role;

                const updateButton = document.createElement("button");
                updateButton.textContent = "Update Role";

                updateButton.addEventListener("click", async () => {
                    await updateUserRole(user.id, roleSelect.value);
                });

                const deactivateButton = document.createElement("button");
                deactivateButton.textContent = "Deactivate";

                deactivateButton.addEventListener("click", async () => {
                    if (confirm("Deactivate this user account?")) {
                        await deactivateUser(user.id);
                    }
                });

                actionCell.append(
                    roleSelect,
                    updateButton,
                    deactivateButton
                );
            } else {
                actionCell.textContent = "Inactive";
            }
        });

        message.textContent = users.length + " user(s) found.";

    } catch (error) {
        message.textContent = "Unable to connect to the server.";
    }
}


// CREATE USER FROM ADMIN PANEL
const adminCreateForm =
    document.getElementById("adminCreateUserForm");

if (adminCreateForm) {
    adminCreateForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const token = localStorage.getItem("access_token");
        const message = document.getElementById("adminCreateMessage");

        const userData = {
            name: document.getElementById("adminUserName").value,
            email: document.getElementById("adminUserEmail").value,
            password: document.getElementById("adminUserPassword").value,
            role: document.getElementById("adminUserRole").value
        };

        try {
            const response = await fetch("/api/users", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": "Bearer " + token
                },
                body: JSON.stringify(userData)
            });

            const data = await response.json();

            if (!response.ok) {
                message.textContent =
                    data.detail || "Could not create user.";
                return;
            }

            message.textContent = "User created successfully!";
            adminCreateForm.reset();
            await loadAdminUsers();

        } catch (error) {
            message.textContent = "Unable to connect to the server.";
        }
    });
}


// UPDATE USER ROLE
async function updateUserRole(userId, role) {
    const token = localStorage.getItem("access_token");

    try {
        const response = await fetch(
            "/api/users/" + userId + "/role",
            {
                method: "PATCH",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": "Bearer " + token
                },
                body: JSON.stringify({ role: role })
            }
        );

        const data = await response.json();

        if (!response.ok) {
            alert(data.detail || "Role update failed.");
            return;
        }

        alert("User role updated successfully.");
        await loadAdminUsers();

    } catch (error) {
        alert("Unable to connect to the server.");
    }
}


// DEACTIVATE USER
async function deactivateUser(userId) {
    const token = localStorage.getItem("access_token");

    try {
        const response = await fetch(
            "/api/users/" + userId + "/deactivate",
            {
                method: "PATCH",
                headers: {
                    "Authorization": "Bearer " + token
                }
            }
        );

        const data = await response.json();

        if (!response.ok) {
            alert(data.detail || "Deactivation failed.");
            return;
        }

        alert("User deactivated successfully.");
        await loadAdminUsers();

    } catch (error) {
        alert("Unable to connect to the server.");
    }
}


// REFRESH USERS
const reloadUsersButton =
    document.getElementById("reloadUsersButton");

if (reloadUsersButton) {
    reloadUsersButton.addEventListener("click", loadAdminUsers);
}


// INITIALIZE ADMIN PAGE
if (document.getElementById("usersTableBody")) {
    loadAdminUsers();
}


// LOAD NOTIFICATIONS
async function loadNotifications() {
    const token = localStorage.getItem("access_token");
    const container = document.getElementById("notificationsList");
    const message = document.getElementById("notificationMessage");

    if (!container) return;

    if (!token) {
        window.location.href = "/login";
        return;
    }

    try {
        const response = await fetch(
            "/api/tickets/notifications/me",
            {
                headers: {
                    "Authorization": "Bearer " + token
                }
            }
        );

        const notifications = await response.json();

        if (!response.ok) {
            message.textContent =
                notifications.detail || "Unable to load notifications.";
            return;
        }

        container.replaceChildren();

        if (notifications.length === 0) {
            container.textContent = "You have no notifications.";
            return;
        }

        notifications.forEach(notification => {
            const item = document.createElement("div");
            item.className = "history-item";

            const content = document.createElement("p");
            content.textContent = notification.message;

            const date = document.createElement("small");
            date.className = "muted-text";
            date.textContent =
                new Date(notification.created_at).toLocaleString();

            const status = document.createElement("p");
            status.textContent = notification.is_read ? "Read" : "Unread";

            item.append(content, date, status);

            if (!notification.is_read) {
                const button = document.createElement("button");
                button.textContent = "Mark as Read";

                button.addEventListener("click", async () => {
                    await markNotificationRead(notification.id);
                });

                item.appendChild(button);
            }

            container.appendChild(item);
        });

    } catch (error) {
        message.textContent = "Unable to connect to the server.";
    }
}


// MARK NOTIFICATION AS READ
async function markNotificationRead(notificationId) {
    const token = localStorage.getItem("access_token");
    const message = document.getElementById("notificationMessage");

    try {
        const response = await fetch(
            "/api/tickets/notifications/" + notificationId + "/read",
            {
                method: "PATCH",
                headers: {
                    "Authorization": "Bearer " + token
                }
            }
        );

        const data = await response.json();

        if (!response.ok) {
            message.textContent =
                data.detail || "Unable to update notification.";
            return;
        }

        message.textContent = "Notification marked as read.";
        await loadNotifications();

    } catch (error) {
        message.textContent = "Unable to connect to the server.";
    }
}


// REFRESH NOTIFICATIONS
const refreshNotificationsButton =
    document.getElementById("refreshNotifications");

if (refreshNotificationsButton) {
    refreshNotificationsButton.addEventListener(
        "click",
        loadNotifications
    );
}


// INITIALIZE NOTIFICATIONS PAGE
if (document.getElementById("notificationsList")) {
    loadNotifications();
}



// ADMIN: LOAD TICKETS AND SUPPORT AGENTS FOR ASSIGNMENT
async function loadAssignmentOptions() {
    const token = localStorage.getItem("access_token");
    const ticketSelect = document.getElementById("assignTicketSelect");
    const agentSelect = document.getElementById("assignAgentSelect");
    const message = document.getElementById("assignTicketMessage");

    if (!ticketSelect || !agentSelect) return;

    const headers = {
        "Authorization": "Bearer " + token
    };

    try {
        const [ticketResponse, userResponse] = await Promise.all([
            fetch("/api/tickets", { headers }),
            fetch("/api/users", { headers })
        ]);

        const tickets = await ticketResponse.json();
        const users = await userResponse.json();

        if (!ticketResponse.ok || !userResponse.ok) {
            message.textContent = "Could not load tickets or agents.";
            return;
        }

        ticketSelect.replaceChildren(
            new Option("Select ticket", "")
        );

        tickets.forEach(ticket => {
            const option = new Option(
                ticket.ticket_number + " - " + ticket.title +
                " (" + ticket.status + ")",
                ticket.id
            );
            ticketSelect.add(option);
        });

        agentSelect.replaceChildren(
            new Option("Select support agent", "")
        );

        users
            .filter(user =>
                user.role === "Support Agent" && user.is_active
            )
            .forEach(user => {
                agentSelect.add(
                    new Option(user.name + " (" + user.email + ")", user.id)
                );
            });

        message.textContent =
            tickets.length + " tickets and " +
            (agentSelect.options.length - 1) + " active agents loaded.";

    } catch (error) {
        message.textContent = "Unable to load assignment options.";
    }
}


// ADMIN: ASSIGN TICKET
const assignTicketForm = document.getElementById("assignTicketForm");

if (assignTicketForm) {
    assignTicketForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const token = localStorage.getItem("access_token");
        const ticketId =
            document.getElementById("assignTicketSelect").value;
        const agentId =
            document.getElementById("assignAgentSelect").value;
        const message =
            document.getElementById("assignTicketMessage");

        if (!ticketId || !agentId) {
            message.textContent = "Please select both ticket and agent.";
            return;
        }

        try {
            const response = await fetch(
                "/api/tickets/" + ticketId + "/assign?agent_id=" + agentId,
                {
                    method: "PATCH",
                    headers: {
                        "Authorization": "Bearer " + token
                    }
                }
            );

            const data = await response.json();

            if (!response.ok) {
                message.textContent =
                    data.detail || "Ticket assignment failed.";
                return;
            }

            message.textContent = "Ticket assigned successfully!";
            assignTicketForm.reset();
            await loadAssignmentOptions();

        } catch (error) {
            message.textContent = "Unable to connect to the server.";
        }
    });

    loadAssignmentOptions();
}
