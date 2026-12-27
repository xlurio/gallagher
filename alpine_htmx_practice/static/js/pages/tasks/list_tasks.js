window.addEventListener("load", () => {
  $(document.body).on("htmx:beforeRequest", "#taskFilterClearBtn", () => {
    $("#taskFilterForm")
      .find('input:not([type="hidden"]), select')
      .val("")
      .trigger("change");
  });
});
