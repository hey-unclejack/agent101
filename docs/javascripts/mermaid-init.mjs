import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11.17.2/dist/mermaid.esm.min.mjs";

const palette = document.body;
const isChinese = document.documentElement.lang.toLowerCase().startsWith("zh");
const diagramLabel = isChinese ? "圖表" : "Diagram";
const scrollInstruction = isChinese
  ? "可左右捲動。使用鍵盤時，按 Tab 聚焦圖表，再按左右方向鍵。"
  : "Scroll sideways. With a keyboard, tab to the diagram and use the arrow keys.";

function setupDiagram(container, index) {
  const source = container.textContent;
  const region = document.createElement("div");
  region.className = "agent101-diagram";
  const hint = document.createElement("p");
  hint.id = `diagram-scroll-hint-${index}`;
  hint.className = "agent101-diagram-hint";
  hint.textContent = scrollInstruction;
  hint.hidden = true;

  container.before(hint, region);
  region.append(container);

  function updateScrollRegion() {
    const needsScroll = region.scrollWidth > region.clientWidth;
    hint.hidden = !needsScroll;
    if (needsScroll) {
      region.tabIndex = 0;
      region.setAttribute("role", "region");
      region.setAttribute("aria-label", container.querySelector("svg > title")?.textContent || diagramLabel);
      region.setAttribute("aria-describedby", hint.id);
    } else {
      region.removeAttribute("tabindex");
      region.removeAttribute("role");
      region.removeAttribute("aria-label");
      region.removeAttribute("aria-describedby");
    }
  }

  const resizeObserver = new ResizeObserver(updateScrollRegion);
  resizeObserver.observe(region);

  return async (scheme) => {
    const { svg, bindFunctions } = await mermaid.render(`agent101-mermaid-${index}-${scheme}`, source);
    const previousScroll = region.scrollLeft;
    container.innerHTML = svg;
    const graphic = container.querySelector("svg");
    const { width, height } = graphic.viewBox.baseVal;
    graphic.style.removeProperty("max-width");
    graphic.setAttribute("width", width);
    graphic.setAttribute("height", height);
    region.dataset.diagramScheme = scheme;
    region.scrollLeft = previousScroll;
    bindFunctions?.(container);
    updateScrollRegion();
  };
}

const diagrams = Array.from(document.querySelectorAll("article .mermaid"), setupDiagram);

if (diagrams.length) {
  let renderedScheme;
  let rendering = false;

  async function renderDiagrams() {
    if (rendering) return;
    rendering = true;
    let scheme = palette.dataset.mdColorScheme === "slate" ? "dark" : "light";

    // Mermaid has global configuration, so finish one palette before using another.
    while (scheme !== renderedScheme) {
      const dark = scheme === "dark";
      mermaid.initialize({
        startOnLoad: false,
        suppressErrorRendering: true,
        theme: dark ? "dark" : "default",
        themeVariables: dark ? {
          darkMode: true,
          edgeLabelBackground: "#43474f",
          noteTextColor: "#ddd"
        } : {},
        sequence: { actorMargin: 36, width: 120, wrap: true }
      });
      const results = await Promise.allSettled(diagrams.map((render) => render(scheme)));
      for (const result of results) {
        if (result.status === "rejected") console.error("Could not render a course diagram", result.reason);
      }
      renderedScheme = scheme;
      scheme = palette.dataset.mdColorScheme === "slate" ? "dark" : "light";
    }
    rendering = false;
  }

  const themeObserver = new MutationObserver(renderDiagrams);
  themeObserver.observe(palette, { attributes: true, attributeFilter: ["data-md-color-scheme"] });
  await renderDiagrams();
}
