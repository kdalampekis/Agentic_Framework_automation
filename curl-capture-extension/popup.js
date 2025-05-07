document.getElementById("startBtn").onclick = () => {
  chrome.runtime.sendMessage({ command: "startRecording" });
  document.getElementById("curlOutput").value = "Recording started...";
};

document.getElementById("stopBtn").onclick = () => {
  chrome.runtime.sendMessage({ command: "stopRecording" });

  chrome.storage.local.get("capturedRequests", (data) => {
    const requests = data.capturedRequests || [];

    const output = requests.map(({ method, url, requestBody, headers }) => {
      let curl = `curl -X ${method} "${url}"`;

      // Add headers
      if (headers) {
        for (const [key, value] of Object.entries(headers)) {
          curl += ` \\\n  -H "${key}: ${value}"`;
        }
      }

      // Add body
      if (requestBody?.raw) {
        curl += ` \\\n  -d '${requestBody.raw}'`;
      }

      return curl;
    }).join("\n\n");

    document.getElementById("curlOutput").value = output || "No requests captured.";
  });
};

document.getElementById("copyAll").onclick = () => {
  const text = document.getElementById("curlOutput").value;
  if (text) navigator.clipboard.writeText(text);
};
