// Copy buttons. Without JavaScript they stay hidden and the text can still be selected.

export function setUpCopyButtons() {
  for (const box of document.querySelectorAll(".copy")) {
    const text = box.querySelector(".copy-text");
    const button = box.querySelector("button");
    const status = box.querySelector("[role=status]");
    button.addEventListener("click", async () => {
      status.textContent = ""; // so a second copy is announced too
      try {
        await navigator.clipboard.writeText(text.textContent);
        status.textContent = "Copied";
      } catch {
        getSelection().selectAllChildren(text);
        status.textContent = "Couldn't copy. The text is selected, so press Ctrl+C or Command+C.";
      }
    });
    button.hidden = false;
  }
}
