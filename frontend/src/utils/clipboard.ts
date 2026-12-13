export async function copyText(text: string): Promise<void> {
  try {
    await navigator.clipboard.writeText(text);
    return;
  } catch { /* Local WebView may deny browser clipboard access. */ }
  if (await window.pywebview?.api?.copy_text_to_clipboard?.(text)) return;
  throw new Error('Clipboard unavailable');
}

export function installClipboardHandler() {
  document.addEventListener('copy', (event) => {
    if (event.defaultPrevented || !window.pywebview?.api?.copy_text_to_clipboard) return;
    const active = document.activeElement;
    if (active instanceof HTMLInputElement && active.type === 'password') return;
    const text = active instanceof HTMLTextAreaElement || active instanceof HTMLInputElement
      ? active.value.slice(active.selectionStart ?? 0, active.selectionEnd ?? 0)
      : window.getSelection()?.toString() ?? '';
    if (!text) return;
    // Keep native copy (including rich text) and reinforce the plain-text clipboard.
    void window.pywebview.api.copy_text_to_clipboard(text).then(ok => {
      if (!ok) console.warn('Native clipboard fallback failed');
    }).catch(console.warn);
  });
}
