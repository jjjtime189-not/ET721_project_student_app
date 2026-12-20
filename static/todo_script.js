function loadTasks() {
    fetch("/get_tasks")
        .then(response => {
            if (!response.ok) {
                throw new Error("Could not load tasks");
            }
            return response.json();
        })
        .then(tasks => {
            const list = document.querySelector("#taskList");
            if (!Array.isArray(tasks)) {
                return;
            }
            list.innerHTML = "";
            if (tasks.length === 0) {
                return;
            }
            tasks.forEach(task => {
                const li = document.createElement("li");
                li.classList.add("task_item");
                if (task.completed) li.classList.add("completed");
                li.dataset.taskId = task.id;
                const checkbox = document.createElement("input");
                checkbox.type = "checkbox";
                checkbox.checked = Boolean(task.completed);
                checkbox.onchange = () => toggleTask(task.id);
                li.appendChild(checkbox);
                const text = document.createElement("input");
                text.className = "task_text";
                text.value = task.task;
                text.onchange = () => updateTask(task.id, text.value);
                li.appendChild(text);
                const category = document.createElement("select");
                category.className = "task_category";
                ["academic", "personal", "deadline"].forEach(value => {
                    const option = document.createElement("option");
                    option.value = value;
                    option.textContent = value.charAt(0).toUpperCase() + value.slice(1);
                    option.selected = task.category === value;
                    category.appendChild(option);
                });
                category.onchange = () => updateTaskCategory(task.id, category.value);
                li.appendChild(category);
                const btn = document.createElement("button");
                btn.textContent = "Delete";
                btn.classList.add("btndeletetask");
                btn.type = "button";
                btn.setAttribute("aria-label", "Delete task");
                btn.onclick = () => deleteTask(task.id);
                li.appendChild(btn);
                list.appendChild(li);
            });
        })
        .catch(error => console.error(error));
}

window.onload = loadTasks;

function deleteTask(taskId) {
    fetch("/delete_task", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({id: taskId})
    })
    .then(response => {
        if (!response.ok) {
            throw new Error("Could not delete task");
        }
        return response.json();
    })
    .then(() => loadTasks())
    .catch(error => console.error(error));
}

function addTask() {
    const input = document.querySelector("#taskInput");
    const categorySelect = document.querySelector("#taskCategory");
    const task = input.value.trim();
    if (task === "") return;
    fetch("/add_task", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ task: task, category: categorySelect.value })
    })
    .then(response => {
        if (!response.ok) {
            throw new Error("Could not add task");
        }
        return response.json();
    })
    .then(result => {
        input.value = "";
        if (result.status === "success") {
            const list = document.querySelector("#taskList");
            const li = document.createElement("li");
            li.className = "task_item";
            li.dataset.taskId = result.id;
            const text = document.createElement("span");
            text.className = "task_text";
            text.textContent = result.task;
            li.appendChild(text);
            const btn = document.createElement("button");
            btn.className = "btndeletetask";
            btn.type = "button";
            btn.innerHTML = "&#10060;";
            btn.setAttribute("aria-label", "Delete task");
            btn.onclick = () => deleteTask(result.id);
            li.appendChild(btn);
            list.appendChild(li);
        }
        loadTasks();
    })
    .catch(error => console.error(error));
}

document.querySelector("#taskInput").addEventListener("keydown", event => {
    if (event.key === "Enter") {
        addTask();
    }
});

function toggleTask(taskId) {
    fetch("/toggle_task", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({id: taskId})
    })
    .then(response => {
        if (!response.ok) throw new Error("Could not update task");
        return response.json();
    })
    .then(loadTasks)
    .catch(error => console.error(error));
}

function updateTask(taskId, task) {
    if (!task.trim()) {
        loadTasks();
        return;
    }
    const li = document.querySelector(`[data-task-id="${taskId}"]`);
    const category = li ? li.querySelector(".task_category").value : "academic";
    saveTask(taskId, task, category);
}

function updateTaskCategory(taskId, category) {
    const li = document.querySelector(`[data-task-id="${taskId}"]`);
    const task = li ? li.querySelector(".task_text").value : "";
    if (task.trim()) saveTask(taskId, task, category);
}

function saveTask(taskId, task, category) {
    fetch("/update_task", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({id: taskId, task: task, category: category})
    })
    .then(response => {
        if (!response.ok) throw new Error("Could not update task");
        return response.json();
    })
    .then(loadTasks)
    .catch(error => console.error(error));
}