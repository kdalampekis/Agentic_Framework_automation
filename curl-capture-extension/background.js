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

// Capture request body (GET and POST only)
chrome.webRequest.onBeforeRequest.addListener(
  function(details) {
    if (!isRecording) return;

    const method = details.method;
    const initiator = details.initiatorType || "";

    if (!ALLOWED_METHODS.includes(method)) return;
    if (DISALLOWED_INITIATORS.includes(initiator)) return;

    const requestId = details.requestId;
    const request = {
      method,
      url: details.url,
      requestBody: {}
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

// Capture headers (GET and POST only)
chrome.webRequest.onBeforeSendHeaders.addListener(
  function(details) {
    if (!isRecording) return;

    const method = details.method;
    const initiator = details.initiatorType || "";

    if (!ALLOWED_METHODS.includes(method)) return;
    if (DISALLOWED_INITIATORS.includes(initiator)) return;

    const requestId = details.requestId;
    const request = capturedRequestsMap[requestId] || {
      method,
      url: details.url,
      requestBody: {}
    };

    request.headers = {};
    for (const header of details.requestHeaders) {
      request.headers[header.name] = header.value;
    }

    // Save to storage
    chrome.storage.local.get("capturedRequests", ({ capturedRequests = [] }) => {
      capturedRequests.push(request);
      chrome.storage.local.set({ capturedRequests });
    });

    // Clean up memory
    delete capturedRequestsMap[requestId];
  },
  { urls: ["<all_urls>"] },
  ["requestHeaders"]
);
