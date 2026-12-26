// The service worker makes the request, so page CORS rules do not apply.
chrome.runtime.onMessage.addListener((message) => {
  if (!message || typeof message.kind !== "string") return;
  fetch("http://127.0.0.1:47821/event", {
    method: "POST",
    headers: { "X-Claude-Buddy": "1", "Content-Type": "application/json" },
    body: JSON.stringify({ type: "done", source: "claude-web", kind: message.kind }),
  }).catch(() => {}); // Buddy is not running: nothing to do
});
