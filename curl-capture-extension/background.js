let isRecording = false;
const capturedRequestsMap = {};

const ALLOWED_METHODS = ["GET", "POST"];
const DISALLOWED_INITIATORS = ["xmlhttprequest", "other", "preflight", "ping"];

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.command === "startRecording") {
    isRecording = true;
    chrome.storage.local.set({ capturedRequests: [] });
  } else if (message.command === "stopRecording") {
    isRecording = false;
  }
});

// 🧠 Helper to get timestamp
function getCurrentTimestamp() {
  return new Date().toISOString();
}

// --- Capture request body ---
chrome.webRequest.onBeforeRequest.addListener(
  function (details) {
    if (!isRecording) return;

    const { method, initiator, requestId, url } = details;

    if (!ALLOWED_METHODS.includes(method)) return;
    if (DISALLOWED_INITIATORS.includes(initiator || "")) return;

    const request = {
      method,
      url,
      timestamp: getCurrentTimestamp(),
      initiator,
      requestBody: {},
    };

    if (details.requestBody?.raw?.[0]?.bytes) {
      try {
        const decoded = new TextDecoder("utf-8").decode(
          new Uint8Array(details.requestBody.raw[0].bytes)
        );
        request.requestBody.raw = decoded;
      } catch (e) {
        console.warn("Failed to decode request body:", e);
      }
    }

    capturedRequestsMap[requestId] = request;
  },
  { urls: ["<all_urls>"] },
  ["requestBody"]
);

// --- Capture request headers ---
chrome.webRequest.onBeforeSendHeaders.addListener(
  function (details) {
    if (!isRecording) return;

    const { method, initiator, requestId, url } = details;

    if (!ALLOWED_METHODS.includes(method)) return;
    if (DISALLOWED_INITIATORS.includes(initiator || "")) return;

    const request = capturedRequestsMap[requestId] || {
      method,
      url,
      timestamp: getCurrentTimestamp(),
      initiator,
      requestBody: {},
    };

    request.headers = {};
    for (const header of details.requestHeaders) {
      request.headers[header.name] = header.value;
    }

    chrome.storage.local.get("capturedRequests", ({ capturedRequests = [] }) => {
      capturedRequests.push(request);
      chrome.storage.local.set({ capturedRequests });
    });

    delete capturedRequestsMap[requestId];
  },
  { urls: ["<all_urls>"] },
  ["requestHeaders"]
);
