function showPage(name) {
  document.querySelectorAll(".page").forEach(function (s) { s.hidden = true; });
  var el = document.getElementById("page-" + name);
  if (el) { el.hidden = false; }
}
document.querySelectorAll("button[data-page]").forEach(function (b) {
  b.addEventListener("click", function () { showPage(b.getAttribute("data-page")); });
});
showPage("home");
