export const shortcuts = [
 ['open','Ctrl + O','Open project folder'],['newFile','Ctrl + N','New Markdown file'],['newFolder','Ctrl + Shift + N','New folder'],['save','Ctrl + S','Save changes'],['find','Ctrl + F','Find in current file'],['search','Ctrl + Shift + F','Search workspace'],['copy','Ctrl + C','Copy selected text'],['selectAll','Ctrl + A','Select all document text'],['cut','Ctrl + X','Cut selected text'],['paste','Ctrl + V','Paste text'],['undo','Ctrl + Z','Undo'],['redo','Ctrl + Y','Redo'],['back','Alt + ArrowLeft','Go back'],['forward','Alt + ArrowRight','Go forward'],['rename','F2','Rename selected Explorer item'],['delete','Delete','Delete selected Explorer item'],['escape','Escape','Close active popup or find bar'],
] as const;
export type Shortcut = typeof shortcuts[number][0];
export function matchShortcut(e: KeyboardEvent): Shortcut | undefined {
 const key = [e.ctrlKey?'Ctrl':'',e.altKey?'Alt':'',e.shiftKey?'Shift':'',e.key.length===1?e.key.toUpperCase():e.key].filter(Boolean).join(' + ');
 if(e.metaKey || e.isComposing) return;
 return shortcuts.find(s=>s[1]===key)?.[0];
}
