window.addEventListener("load", () => {
  // Validation errors come back as 422 so the request counts as failed and the
  // modal stays open; tell htmx to swap those responses into the modal anyway.
  htmx.config.responseHandling.unshift({ code: "422", swap: true, error: true });

  const projectFormModal = bootstrap.Modal.getOrCreateInstance(
    "#projectFormModal",
  );
  const projectFormContainer = document.getElementById("projectFormContainer");

  // Open the modal only once htmx has swapped the form into the container.
  projectFormContainer.addEventListener("htmx:afterSwap", () => {
    projectFormModal.show();
  });

  // Close the modal only after htmx actually submitted the form. Dismissing it
  // on the submit click would hide the browser's validation message whenever
  // the form is invalid, since native validation prevents the submit event.
  projectFormContainer.addEventListener("htmx:afterRequest", (event) => {
    if (event.detail.successful) {
      projectFormModal.hide();
    }
  });
});
