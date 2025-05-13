(function () {
  function extractLoginInputs() {
    const inputs = Array.from(document.querySelectorAll("input"));
    const loginCandidates = [];

    for (const input of inputs) {
      const type = input.getAttribute("type");
      const name = input.getAttribute("name");
      const id = input.getAttribute("id");
      const placeholder = input.getAttribute("placeholder") || "";

      if (
        type === "password" ||
        (name && name.toLowerCase().includes("pass")) ||
        (placeholder.toLowerCase().includes("password"))
      ) {
        loginCandidates.push({
          role: "password",
          id,
          name,
          type,
          placeholder
        });
      }

      if (
        type === "text" ||
        type === "email" ||
        (name && name.toLowerCase().includes("user")) ||
        (placeholder.toLowerCase().includes("email") || placeholder.toLowerCase().includes("username"))
      ) {
        loginCandidates.push({
          role: "username",
          id,
          name,
          type,
          placeholder
        });
      }
    }

    return loginCandidates;
  }

  const loginFields = extractLoginInputs();

  // Save to storage (you could also send via message)
  chrome.storage.local.set({ loginFields }, () => {
    console.log("🔐 Login input fields extracted and saved:", loginFields);
  });
})();
