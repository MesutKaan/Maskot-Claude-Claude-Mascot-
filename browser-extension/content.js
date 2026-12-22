// Watches claude.ai for a response that was streaming and then stopped.
// Only checks for these two page markers; it never reads message text.
// The markers are not an official API: if the site changes, update BUSY.
const BUSY = '[data-is-streaming="true"], button[aria-label="Stop response"]';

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
      chrome.runtime.sendMessage("done");
    }, 1500);
  }
}

new MutationObserver(check).observe(document.documentElement, {
  subtree: true,
  childList: true,
  attributes: true,
  attributeFilter: ["data-is-streaming", "aria-label"],
});
