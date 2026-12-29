'use client';

import { useEffect, useState } from 'react';
import { copyText } from '../../lib/clipboard';
import Icon from './Icon';

export default function CopyButton({ text, label = 'Copy', className = '' }) {
  const [message, setMessage] = useState('');
  useEffect(() => {
    if (!message) return;
    const timer = setTimeout(() => setMessage(''), 2500);
    return () => clearTimeout(timer);
  }, [message]);
  async function copy() {
    try { await copyText(text); setMessage('Copied'); }
    catch { setMessage('Copy unavailable'); }
  }
  return <span className="inline-flex items-center gap-2">
    <button type="button" onClick={copy} className={className}><Icon name="copy" size={16}/>{label}</button>
    <span role="status" className="text-xs font-medium text-slate-600">{message}</span>
  </span>;
}
