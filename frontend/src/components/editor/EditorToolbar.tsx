import { Undo, Bold, Italic, Code, Link, List, ListOrdered, Quote, Minus, Table, Image, Hash, Anchor } from 'lucide-react';

interface EditorToolbarProps {
  actions: {
    bold: () => void;
    italic: () => void;
    h1: () => void;
    h2: () => void;
    h3: () => void;
    code: () => void;
    codeBlock: () => void;
    link: () => void;
    image: () => void;
    bulletList: () => void;
    numberedList: () => void;
    quote: () => void;
    table: () => void;
    hr: () => void;
    undo?: () => void;
    sectionLink: () => void;
    anchor: () => void;
  };
}

export function EditorToolbar({ actions }: EditorToolbarProps) {
  const btn = (label: string, icon: React.ReactNode, action: () => void) => (
    <button
      key={label}
      onClick={action}
      title={label}
      className="p-1.5 text-github-secondaryText hover:text-github-text hover:bg-github-secondary rounded transition-colors"
      aria-label={label}
    >
      {icon}
    </button>
  );

  return (
    <div className="flex items-center gap-0.5 px-3 py-1.5 border-b border-github-border bg-github-bg">
      {btn('Undo', <Undo size={14} />, actions.undo || (() => window.document.execCommand("undo")))}
      <div className="w-px h-4 bg-github-border mx-1" />
      {btn('Bold', <Bold size={14} />, actions.bold)}
      {btn('Italic', <Italic size={14} />, actions.italic)}
      <div className="w-px h-4 bg-github-border mx-1" />
      {btn('Heading 1', <span className="text-xs font-bold">H1</span>, actions.h1)}
      {btn('Heading 2', <span className="text-xs font-bold">H2</span>, actions.h2)}
      {btn('Heading 3', <span className="text-xs font-bold">H3</span>, actions.h3)}
      <div className="w-px h-4 bg-github-border mx-1" />
      {btn('Inline Code', <Code size={14} />, actions.code)}
      {btn('Code Block', <span className="text-xs font-mono">```</span>, actions.codeBlock)}
      <div className="w-px h-4 bg-github-border mx-1" />
      {btn('Link', <Link size={14} />, actions.link)}
      {btn('Section Link', <Hash size={14} />, actions.sectionLink)}
      {btn('HTML Anchor', <Anchor size={14} />, actions.anchor)}
      {btn('Image', <Image size={14} />, actions.image)}
      <div className="w-px h-4 bg-github-border mx-1" />
      {btn('Bullet List', <List size={14} />, actions.bulletList)}
      {btn('Numbered List', <ListOrdered size={14} />, actions.numberedList)}
      {btn('Quote', <Quote size={14} />, actions.quote)}
      <div className="w-px h-4 bg-github-border mx-1" />
      {btn('Table', <Table size={14} />, actions.table)}
      {btn('Horizontal Rule', <Minus size={14} />, actions.hr)}
    </div>
  );
}
