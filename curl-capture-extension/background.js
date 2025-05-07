let isRecording = false;

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.command === "startRecording") {
    isRecording = true;
    chrome.storage.local.set({ capturedRequests: [] });
  } else if (message.command === "stopRecording") {
    isRecording = false;
  }
});

chrome.webRequest.onBeforeRequest.addListener(
  function(details) {
    if (!isRecording) return;

    const request = {
      method: details.method,
      url: details.url,
      requestBody: {}
    };

    if (details.requestBody?.raw?.[0]?.bytes) {
      const decoded = new TextDecoder("utf-8").decode(new Uint8Array(details.requestBody.raw[0].bytes));
      request.requestBody.raw = decoded;
    }

    chrome.storage.local.get("capturedRequests", ({ capturedRequests = [] }) => {
      capturedRequests.push(request);
      chrome.storage.local.set({ capturedRequests });
    });
  },
  { urls: ["<all_urls>"] },
  ["requestBody"]
);