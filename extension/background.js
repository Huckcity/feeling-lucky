// Sends the cookies music.youtube.com would get to the local Feeling Lucky server, whenever
// they change (Google rotates them often) and whenever the Go page opens. Nothing is stored.
const SERVER = "http://127.0.0.1:7461/api/login";
const SITE = "https://music.youtube.com/";

async function push() {
  const cookies = await chrome.cookies.getAll({ url: SITE });
  if (!cookies.some(c => c.name === "__Secure-3PAPISID")) return { ok: false, reason: "signed out" };
  const cookie = cookies.map(c => `${c.name}=${c.value}`).join("; ");
  try {
    const response = await fetch(SERVER, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Lucky": "1" },
      body: JSON.stringify({ cookie }),
    });
    return { ok: response.ok };
  } catch {
    return { ok: false, reason: "server not running" }; // the Go page asks again when it opens
  }
}

let pending;
chrome.cookies.onChanged.addListener(({ cookie }) => {
  if (!cookie.domain.endsWith("youtube.com")) return;
  clearTimeout(pending);
  pending = setTimeout(push, 3000); // a sign-in changes a dozen cookies at once
});

chrome.runtime.onMessage.addListener((message, _sender, respond) => {
  if (message === "push") push().then(respond);
  return true;
});

chrome.runtime.onInstalled.addListener(() => {
  chrome.alarms.create("push", { periodInMinutes: 30 });
  push();
});
chrome.runtime.onStartup.addListener(push);
chrome.alarms.onAlarm.addListener(push);
