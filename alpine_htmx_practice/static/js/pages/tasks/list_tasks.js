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
