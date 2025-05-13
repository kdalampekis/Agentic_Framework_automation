document.getElementById("startBtn").onclick = () => {
  chrome.runtime.sendMessage({ command: "startRecording" });
  document.getElementById("curlOutput").value = "🔴 Recording started...\nPerform the desired action.";
};

document.getElementById("stopBtn").onclick = () => {
  chrome.runtime.sendMessage({ command: "stopRecording" });

  try {
    chrome.storage.local.get("capturedRequests", (data) => {
      const requests = data.capturedRequests || [];

      const output = requests.map(({ method, url, requestBody, headers }) => {
        const time = new Date().toISOString();
        let curl = `# ${time} | ${method} ${url}\ncurl -X ${method} "${url}"`;

        if (headers) {
          for (const [key, value] of Object.entries(headers)) {
            curl += ` \\\n  -H "${key}: ${value}"`;
          }
        }

        if (requestBody?.raw) {
          if (requestBody.raw.length > 1000) {
            curl += ` \\\n  -d '${requestBody.raw.slice(0, 1000)}... [truncated]'`;
          } else {
            curl += ` \\\n  -d '${requestBody.raw}'`;
          }
        }

        return curl;
      }).join("\n\n");

      document.getElementById("curlOutput").value = output || "⚠️ No requests captured.";
    });
  } catch (e) {
    console.error("❌ Failed to retrieve captured requests:", e);
    document.getElementById("curlOutput").value = "❌ Error loading captured requests.";
  }
};

document.getElementById("copyAll").onclick = () => {
  const text = document.getElementById("curlOutput").value;
  if (text) {
    navigator.clipboard.writeText(text).then(() => {
      const status = document.getElementById("status");
      status.textContent = "✅ Copied to clipboard!";
      setTimeout(() => (status.textContent = ""), 2000);
    });
  }
};
