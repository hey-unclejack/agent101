(() => {
  const companionPath = /\/agent-notes\/\d{2}-[^/]+\/advanced-[^/]+\/$/;
  const label = /^\d{2}\.\s*(?:\((Optional)\)|（(選讀)）)\s*(.+)$/;

  function showBadge(item) {
    const title = item.querySelector(".md-ellipsis") ?? item;
    const match = title.textContent.trim().match(label);
    if (!match) return;

    const badge = document.createElement("span");
    badge.className = "agent-notes-optional-badge";
    badge.textContent = match[1] ?? match[2];

    const name = document.createElement("span");
    name.className = "agent-notes-optional-title";
    name.textContent = match[3];
    item.classList.add("agent-notes-optional-link");
    title.classList.add("agent-notes-optional");
    title.replaceChildren(badge, document.createTextNode(" "), name);
  }

  for (const link of document.querySelectorAll(".md-nav--primary a.md-nav__link, .agent-notes-navigation a")) {
    if (!companionPath.test(link.pathname)) continue;
    showBadge(link);

    // Material can display a ToC toggle in place of the active link on mobile.
    if (link.classList.contains("md-nav__link--active")) {
      const toggle = link.parentElement.querySelector("label[for='__toc']");
      if (toggle) showBadge(toggle);
    }
  }
})();
