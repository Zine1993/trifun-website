(() => {
  const menuButton = document.getElementById("burgerBtn");
  const menu = document.getElementById("mobileMenu");
  function closeMenu(returnFocus = false) {
    menu.hidden = true;
    menuButton.setAttribute("aria-expanded", "false");
    if (returnFocus) menuButton.focus();
  }
  menuButton.addEventListener("click", () => {
    menu.hidden = !menu.hidden;
    menuButton.setAttribute("aria-expanded", String(!menu.hidden));
  });
  menu
    .querySelectorAll("a")
    .forEach((a) => a.addEventListener("click", () => closeMenu()));
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !menu.hidden) closeMenu(true);
  });
  matchMedia("(min-width: 761px)").addEventListener("change", (e) => {
    if (e.matches) closeMenu();
  });
})();
