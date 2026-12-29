import Link from 'next/link';

export const metadata = { title: 'Methodology | CIN & LLPIN Checker' };

export default function MethodologyPage() {
  return <main id="main-content" className="mx-auto max-w-3xl px-4 py-10 sm:px-6 sm:py-12">
    <h1 className="text-4xl font-semibold tracking-tight">Methodology</h1>
    <p className="mt-3 text-lg leading-7 text-slate-600">The checker evaluates structure using the project’s versioned rules. A valid format alone does not establish registration or current status.</p>
    <div className="mt-8 space-y-7">
      <section><h2 className="text-xl font-semibold">CIN rules</h2><p className="mt-2 leading-7">A CIN contains a listing flag, five-digit industry code, two-letter state or ROC code, four-digit incorporation year, three-letter class and six-digit registration number. The year must be at least 1850 and no later than the current year in India Standard Time.</p></section>
      <section><h2 className="text-xl font-semibold">LLPIN rules</h2><p className="mt-2 leading-7">An LLPIN contains three letters, a hyphen and four digits. Common spacing, case and dash variations are normalized. It does not encode a state, year or class.</p></section>
      <section><h2 className="text-xl font-semibold">Confidence and warnings</h2><p className="mt-2 leading-7">The accepted state and class lists follow the project reference, including legacy codes and OPC. Other correctly shaped codes produce warnings. These lists are not an authoritative MCA specification. Industry codes are shown without a description until a versioned NIC-2008 file is supplied.</p></section>
      <section><h2 className="text-xl font-semibold">Record lookup</h2><p className="mt-2 leading-7">A valid result can be sent to FileSure when you select Fetch company details. The test key supports only sandbox-listed identifiers. A missing record or unavailable source does not establish registration status. A historical CIN may link to a different current identifier.</p></section>
      <section><h2 className="text-xl font-semibold">Rules and sources</h2><p className="mt-2 leading-7">Rules version 2026.12. The format reference draws on secondary sources, including <a className="text-link" href="https://vakilsearch.com/article/cin-number/">Vakilsearch</a>, <a className="text-link" href="https://www.taxaj.com/learn/how-to-read-certificate-of-incorporation-cin-explained/">Taxaj</a> and <a className="text-link" href="https://www.indiafilings.com/llp-registration/registration-number">IndiaFilings</a>.</p></section>
    </div>
    <Link href="/" className="text-link mt-8 inline-block">Return to checker</Link>
  </main>;
}
