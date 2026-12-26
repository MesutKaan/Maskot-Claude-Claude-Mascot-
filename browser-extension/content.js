// Watches claude.ai for a response that finished, then guesses its kind from
// what appeared on the page while it was being written. Everything is checked
// locally; only the kind ("code", "video"...) is sent, never any text.
// The Stop button markers are not an official API and may change.
const BUSY = '[data-is-streaming="true"], button[aria-label*="stop" i], ' +
  'button[aria-label*="durdur" i]';

const FILES = {
  video: /\.(mp4|mov|webm|gif)\b/gi,
  image: /\.(png|jpe?g|svg|webp)\b|· (png|jpe?g|svg|webp)\b/gi,
  code: /\.(py|js|ts|html|css|java|cs|cpp|ps1|bat|sh)\b/gi,
  file: /\.(pdf|docx?|xlsx?|pptx?|csv|zip|txt|md)\b|· (pdf|docx?|xlsx?|pptx?|csv|zip|txt|md)\b/gi,
};

function big(element) {
  const box = element.getBoundingClientRect();
  return box.width > 200 && box.height > 120;
}

const CODE = 'pre, code[class*="language-"], [class*="code-block"]';

// True if a matching element sits below the last message the user sent.
// This does not depend on when the "before" snapshot was taken.
function inReply(selector, test = () => true) {
  const mine = document.querySelectorAll('[data-testid="user-message"]');
  const last = mine[mine.length - 1];
  if (!last) return false;
  return [...document.querySelectorAll(selector)].some((element) =>
    !last.contains(element) &&
    (last.compareDocumentPosition(element) & 4) && // 4 = comes after
    test(element));
}

function snapshot() {
  const area = document.body;
  const text = area.innerText || "";
  const counts = {
    pre: new Set(area.querySelectorAll(CODE)),
    player: area.querySelectorAll("video").length,
    picture: [...area.querySelectorAll("img, svg, canvas, iframe")].filter(big).length,
    links: area.querySelectorAll('a[href^="http"]').length,
  };
  for (const [kind, pattern] of Object.entries(FILES)) {
    counts[kind] = (text.match(pattern) || []).length;
  }
  return counts;
}

function classify(before, after) {
  const added = (key) => after[key] - before[key];
  if (added("player") > 0 || added("video") > 0) return "video";
  const newBlock = [...after.pre].some((block) => !before.pre.has(block));
  if (newBlock || inReply(CODE) || added("code") > 0) return "code";
  if (added("image") > 0) return "image";
  // Before "picture": a document preview also looks like a large picture.
  if (added("file") > 0) return "file";
  if (added("picture") > 0) return "image";
  if (added("links") >= 3) return "search";
  return "message";
}

let wasBusy = false;
let timer = null;
let before = null;

function check() {
  if (document.querySelector(BUSY)) {
    if (!wasBusy) before = snapshot();
    wasBusy = true;
    clearTimeout(timer); // a short pause (e.g. a tool call) is not the end
    timer = null;
  } else if (wasBusy && timer === null) {
    timer = setTimeout(() => {
      wasBusy = false;
      timer = null;
      const kind = classify(before, snapshot());
      console.log("Claude Buddy:", kind,
        "kod:", document.querySelectorAll(CODE).length,
        "mesaj:", document.querySelectorAll('[data-testid="user-message"]').length);
      chrome.runtime.sendMessage({ kind });
    }, 2500); // give pictures and file cards time to appear
  }
}

new MutationObserver(check).observe(document.documentElement, {
  subtree: true,
  childList: true,
  attributes: true,
  attributeFilter: ["data-is-streaming", "aria-label"],
});
