// On the Go page: hand the server a fresh login, then tell the page to check its status again.
chrome.runtime.sendMessage("push", () => dispatchEvent(new Event("lucky-login")));
