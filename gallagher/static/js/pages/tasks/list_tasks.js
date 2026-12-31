window.addEventListener("load", () => {
  // Validation errors come back as 422 so the request counts as failed and the
  // modal stays open; tell htmx to swap those responses into the modal anyway.
  htmx.config.responseHandling.unshift({ code: "422", swap: true, error: true });

  const taskFormModal = bootstrap.Modal.getOrCreateInstance("#taskFormModal");
  const taskFormContainer = document.getElementById("taskFormContainer");

  $(document.body).on("htmx:beforeRequest", "#taskFilterClearBtn", () => {
    $("#taskFilterForm")
      .find('input:not([type="hidden"]), select')
      .val("")
      .trigger("change");
  });

  const taskList = document.getElementById("tasksList");

  // The active filter form values are sent with the status update so the
  // rebuilt board keeps the filters the user applied.
  const filterFormValues = () => {
    const values = new FormData();
    const filterForm = document.getElementById("taskFilterForm");
    if (filterForm) {
      for (const [name, value] of new FormData(filterForm)) {
        if (value !== "") {
          values.append(name, value);
        }
      }
    }
    return values;
  };

  const updateTaskStatus = (taskElement, status) => {
    const values = filterFormValues();
    values.append("status", status);
    htmx
      .ajax("POST", taskElement.dataset.statusUrl, {
        source: taskElement,
        target: "#tasksList",
        swap: "innerHTML",
        values,
      })
      .catch(() => {
        // The card already moved in the DOM; reload the board from the server
        // so a failed request does not leave the columns out of sync.
        htmx.ajax("GET", window.location.href, {
          target: "#tasksList",
          swap: "innerHTML",
        });
      });
  };

  const initKanbanSortable = () => {
    document.querySelectorAll("#tasksList [data-status]").forEach((column) => {
      if (Sortable.get(column)) {
        return;
      }
      Sortable.create(column, {
        group: "tasks",
        animation: 150,
        forceFallback: true,
        draggable: "[data-status-url]",
        filter: ".btn",
        onEnd: (event) => {
          if (event.from === event.to) {
            return;
          }
          updateTaskStatus(event.item, event.to.dataset.status);
        },
      });
    });
  };

  initKanbanSortable();
  // Filtering and status updates swap the whole board, replacing the column
  // elements, so Sortable has to be attached to the new ones.
  if (taskList) {
    taskList.addEventListener("htmx:afterSwap", initKanbanSortable);
  }

  // Open the modal only once htmx has swapped the form into the container.
  taskFormContainer.addEventListener("htmx:afterSwap", () => {
    taskFormModal.show();
  });

  // Task search results link here with ?task=<pk>; trigger the hidden button so
  // htmx loads that task's form and the swap above opens its modal.
  const autoOpenTaskButton = document.getElementById("autoOpenTaskButton");
  if (autoOpenTaskButton) {
    htmx.trigger(autoOpenTaskButton, "click");
  }

  // Close the modal only after htmx actually submitted the form. Dismissing it
  // on the submit click would hide the browser's validation message whenever
  // the form is invalid, since native validation prevents the submit event.
  taskFormContainer.addEventListener("htmx:afterRequest", (event) => {
    if (event.detail.successful) {
      taskFormModal.hide();
    }
  });
});
