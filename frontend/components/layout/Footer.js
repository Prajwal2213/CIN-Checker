import Link from 'next/link';

export default function Footer() {
  return <footer className="mt-16 border-t border-slate-200 bg-[#F7F8FA]">
    <div className="mx-auto flex max-w-6xl flex-col justify-between gap-5 px-4 py-8 sm:flex-row sm:px-6">
      <div className="max-w-xl">
        <p className="font-semibold text-ink">CIN &amp; LLPIN Checker</p>
        <p className="mt-2 text-sm leading-6 text-slate-600">Format checks describe identifier structure. Record details come from FileSure only when you request them.</p>
      </div>
      <div className="flex flex-wrap gap-5 text-sm font-medium text-[#71367f]">
        <Link href="/methodology/">Methodology</Link><Link href="/privacy/">Privacy</Link>
      </div>
    </div>
  </footer>;
}
