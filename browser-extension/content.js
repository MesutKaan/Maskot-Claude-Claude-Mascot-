// Watches claude.ai for a response that finished, then guesses its kind.
// The last response is inspected locally; only the kind ("code", "video"...)
// is sent to Claude Buddy, never any text.
// These page markers are not an official API and may change.
const BUSY = '[data-is-streaming="true"], button[aria-label*="stop" i], ' +
  'button[aria-label*="durdur" i]';
const REPLY = "[data-is-streaming], .font-claude-response";

function classify() {
  const all = document.querySelectorAll(REPLY);
  const reply = all[all.length - 1];
  if (!reply) return "";
  if (reply.querySelector("pre")) return "code";
  const text = reply.innerText || "";
  if (/\.(mp4|mov|webm|gif)\b/i.test(text) || reply.querySelector("video")) return "video";
  if (/\.(png|jpe?g|svg|webp)\b/i.test(text)) return "image";
  if (/\.(py|js|ts|html|css|java|cs|cpp|ps1|bat|sh)\b/i.test(text)) return "code";
  if (/\.(pdf|docx?|xlsx?|pptx?|csv|zip|txt|md)\b/i.test(text)) return "file";
  if (reply.querySelectorAll('a[href^="http"]').length >= 3) return "search";
  return "message";
}

let wasBusy = false;
let timer = null;

function check() {
  if (document.querySelector(BUSY)) {
    wasBusy = true;
    clearTimeout(timer); // a short pause (e.g. a tool call) is not the end
    timer = null;
  } else if (wasBusy && timer === null) {
    timer = setTimeout(() => {
      wasBusy = false;
      timer = null;
      chrome.runtime.sendMessage({ kind: classify() });
    }, 1500);
  }
}

new MutationObserver(check).observe(document.documentElement, {
  subtree: true,
  childList: true,
  attributes: true,
  attributeFilter: ["data-is-streaming", "aria-label"],
});
