import Link from 'next/link';

export const metadata = { title: 'Privacy | CIN & LLPIN Checker' };

export default function PrivacyPage() {
  return <main id="main-content" className="mx-auto max-w-3xl px-4 py-10 sm:px-6 sm:py-12">
    <h1 className="text-4xl font-semibold tracking-tight">Privacy</h1>
    <p className="mt-3 text-lg leading-7 text-slate-600">This checker keeps the current input and results in page memory. Clearing the page or reloading removes them from the interface.</p>
    <div className="mt-8 space-y-7">
      <section><h2 className="text-xl font-semibold">Validation</h2><p className="mt-2 leading-7">When you validate, identifiers are sent to the checker API to determine their format and decode their segments. The application does not provide saved history or use browser storage for identifiers.</p></section>
      <section><h2 className="text-xl font-semibold">FileSure requests</h2><p className="mt-2 leading-7">The API sends a valid identifier to FileSure only after you select Fetch company details. Bulk validation never requests records. The provider does not maintain a lookup cache in this version.</p></section>
      <section><h2 className="text-xl font-semibold">Copies and infrastructure</h2><p className="mt-2 leading-7">Copying places the selected text on your device’s clipboard. Server and hosting log settings depend on the deployment and should be reviewed by its operator.</p></section>
      <section><h2 className="text-xl font-semibold">Limits of the result</h2><p className="mt-2 leading-7">Format results describe the identifier’s structure. They do not establish that an entity is registered or currently active.</p></section>
    </div>
    <Link href="/" className="text-link mt-8 inline-block">Return to checker</Link>
  </main>;
}
