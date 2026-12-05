// Builds editable Word (.docx) versions of the IVISION stationery into dist/stationery/word/.
// Run: python3 tools/make-word-assets.py && node tools/make-word-stationery.js
// Brand fonts (Poppins/Inter) are usually not installed on office PCs, so Word files use Arial, the brand fallback.
const fs = require('fs');
const path = require('path');
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, BorderStyle, ShadingType,
  AlignmentType, VerticalAlign, Header, Footer, HorizontalPositionRelativeFrom, VerticalPositionRelativeFrom,
  TextWrappingType, HeightRule, PageBreak, TableLayoutType,
} = require('docx');

const ROOT = path.resolve(__dirname, '..');
const A = (f) => fs.readFileSync(path.join(ROOT, 'tools', 'word-assets', f));
const OUT = path.join(ROOT, 'dist', 'stationery', 'word');
fs.mkdirSync(OUT, { recursive: true });

// ---- units and brand
const mm = (x) => Math.round(x * 56.6929);            // millimetres -> DXA (twips)
const px = (x) => Math.round((x * 96) / 25.4);         // millimetres -> pixels for ImageRun
const emu = (x) => Math.round(x * 36000);              // millimetres -> EMU for floating offsets
const C = { midnight: '0A1B34', navy: '0D2547', link: '0A62C4', signal: '0A7CF2', spark: 'FF7A1A', sparkInk: 'B8470A',
  slate: '4A5A72', line: 'DCE5F0', mist: 'F3F7FB', onDark: 'C9D8EC', white: 'FFFFFF' };
const FONT = 'Arial';
const CO = {
  name: 'IVISION SMART RESOURCES', addr1: '2 Sokoto Close, Sokoto Road', addr2: 'Kaduna, Kaduna State, Nigeria',
  phones: '0803 388 5969 · 0813 395 9129', email: 'info@i-visionsmart.com', web: 'www.i-visionsmart.com',
  reg: 'Registered business name, CAC BN 8903771 · TIN 33602313-0001',
  services: 'Networking · Cybersecurity · Server Administration · Smart Home & IoT',
};

// ---- small helpers
const t = (text, o = {}) => new TextRun({ text, font: FONT, size: Math.round((o.pt || 10) * 2), bold: o.bold, color: o.color || C.midnight,
  allCaps: o.caps, characterSpacing: o.spacing, italics: o.italic });
const p = (runs, o = {}) => new Paragraph({ children: Array.isArray(runs) ? runs : [runs], alignment: o.align,
  spacing: { before: o.before || 0, after: o.after ?? 0, line: o.line }, border: o.border, keepNext: o.keepNext, indent: o.indent });
const NONE = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };
const noBorders = { top: NONE, bottom: NONE, left: NONE, right: NONE, insideHorizontal: NONE, insideVertical: NONE };
const line = (color = C.line, size = 6) => ({ style: BorderStyle.SINGLE, size, color, space: 1 });
const img = (file, wMm, hMm, extra = {}) => new ImageRun({ type: 'png', data: A(file), transformation: { width: px(wMm), height: px(hMm) }, ...extra });
const floatImg = (file, wMm, hMm, xMm, yMm, behind = false) => img(file, wMm, hMm, { floating: {
  horizontalPosition: { relative: HorizontalPositionRelativeFrom.PAGE, offset: emu(xMm) },
  verticalPosition: { relative: VerticalPositionRelativeFrom.PAGE, offset: emu(yMm) },
  wrap: { type: TextWrappingType.NONE }, behindDocument: behind, allowOverlap: true } });
const cell = (children, o = {}) => new TableCell({ children, width: { size: o.w, type: WidthType.DXA }, columnSpan: o.span,
  shading: o.fill ? { type: ShadingType.CLEAR, fill: o.fill, color: 'auto' } : undefined, verticalAlign: o.v || VerticalAlign.TOP,
  borders: o.borders || { top: NONE, bottom: NONE, left: NONE, right: NONE },
  margins: { top: mm(o.pad ?? 1), bottom: mm(o.pad ?? 1), left: mm(o.padX ?? o.pad ?? 1.5), right: mm(o.padX ?? o.pad ?? 1.5) } });
const table = (widths, rows, o = {}) => new Table({ width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA },
  columnWidths: widths, rows, borders: o.borders || noBorders, layout: TableLayoutType.FIXED, indent: o.indent ? { size: o.indent, type: WidthType.DXA } : undefined,
  alignment: o.align });
const row = (cells, h) => new TableRow({ children: cells, height: h ? { value: h, rule: HeightRule.ATLEAST } : undefined, cantSplit: true });
const label = (text) => p(t(text, { pt: 6.8, bold: true, color: C.slate, caps: true, spacing: 20 }), { after: 40 });
const field = (prefill = '') => p(t(prefill || ' ', { pt: 10, bold: !!prefill }), { border: { bottom: line('B9C6D8', 6) }, after: 60 });
const ph = (text) => t(text, { pt: 9, bold: true, color: C.sparkInk });
const save = async (doc, name) => { fs.writeFileSync(path.join(OUT, name), await Packer.toBuffer(doc)); console.log('docx', name); };
const docBase = (sections) => new Document({ creator: 'IVISION Smart Resources', title: 'IVISION Smart Resources stationery',
  styles: { default: { document: { run: { font: FONT, size: 20, color: C.midnight } } } }, sections });

// A4/A5 navy footer band (full bleed via negative indent)
function navyFooter(pageW, marginX, lines, markMm = 9) {
  return new Footer({ children: [table([mm(pageW - 2 * 0) - mm(markMm + 8), mm(markMm + 8)], [row([
    cell(lines.map((l, i) => p(l, { after: i === lines.length - 1 ? 0 : 20 })), { w: mm(pageW) - mm(markMm + 8), fill: C.midnight, v: VerticalAlign.CENTER, pad: 3.5, padX: marginX }),
    cell([p(img('mark-reversed-1024.png', markMm * 4 / 3, markMm), { align: AlignmentType.RIGHT })], { w: mm(markMm + 8), fill: C.midnight, v: VerticalAlign.CENTER, pad: 3.5, padX: marginX }),
  ])], { indent: -mm(marginX) })] });
}
const footLines = (extra) => [
  [t(CO.name, { pt: 7.3, bold: true, color: C.white }), t(' · ' + CO.reg, { pt: 7.3, color: C.onDark })],
  [t(extra || CO.services, { pt: 7.3, color: C.onDark })],
];

// Letterhead-style header: brand bar + logo left + block right
const LOGO = { file: 'logo-horizontal-1000.png', ratio: 120 / 391 };
const SS_LOGO = { file: 'staysuite-lockup-1600.png', ratio: 240 / 1531 };
function lhHeader(pageW, marginX, rightChildren, logoW = 62, logo = LOGO) {
  const inner = mm(pageW - 2 * marginX);
  return new Header({ children: [
    p(floatImg('brand-bar.png', pageW, 2.2, 0, 0)),
    table([Math.round(inner * 0.55), inner - Math.round(inner * 0.55)], [row([
      cell([p(img(logo.file, logoW, logoW * logo.ratio))], { w: Math.round(inner * 0.55), pad: 0, v: VerticalAlign.CENTER }),
      cell(rightChildren, { w: inner - Math.round(inner * 0.55), pad: 0, v: VerticalAlign.CENTER }),
    ])]),
    p(t(' ', { pt: 4 }), { border: { bottom: line(C.line, 6) }, after: 0 }),
  ] });
}
const contactBlock = (pt = 8) => [
  p(t(CO.addr1, { pt, bold: true }), { align: AlignmentType.RIGHT }),
  p(t(CO.addr2, { pt, color: C.slate }), { align: AlignmentType.RIGHT }),
  p(t(CO.phones, { pt, color: C.slate }), { align: AlignmentType.RIGHT }),
  p(t(CO.email, { pt, color: C.slate }), { align: AlignmentType.RIGHT }),
  p(t(CO.web, { pt, bold: true }), { align: AlignmentType.RIGHT }),
];
const a4Page = (top = 46, bottom = 30, x = 18) => ({ page: { size: { width: mm(210), height: mm(297) },
  margin: { top: mm(top), bottom: mm(bottom), left: mm(x), right: mm(x), header: mm(10), footer: 0 } } });

// ---------------------------------------------------------------- LETTERHEAD
async function letterhead(ss = false) {
  const body = ss ? staysuiteLetterBody() : [
    table([mm(87), mm(87)], [row([
      cell([p([t('Ref: '), t('IVS/2026/___', { bold: true })])], { w: mm(87), pad: 0 }),
      cell([p([t('Date: '), t('___ ________ 2026', { bold: true })], { align: AlignmentType.RIGHT })], { w: mm(87), pad: 0 }),
    ])]),
    p(t(''), { after: 200 }),
    ...['Recipient name', 'Title', 'Organisation', 'Address'].map((x) => p(t(x), { line: 300 })),
    p(t(''), { after: 120 }),
    p(t('Dear Sir/Madam,'), { after: 160 }),
    p(t('SUBJECT LINE IN CAPITALS', { bold: true }), { after: 160 }),
    p(t('Type your letter here. Use Arial 10.5–11 pt, left-aligned, with one blank line between paragraphs. The header and footer repeat on every page.'), { after: 160, line: 300 }),
    p(t('Yours faithfully,'), { after: 900 }),
    p(t('Hamisu Bashiru', { bold: true })),
    p(t('CEO / Managing Director')),
    p(t('IVISION Smart Resources')),
  ];
  await save(docBase([{ properties: a4Page(), headers: { default: ss ? lhHeader(210, 18, contactBlock(), 82, SS_LOGO) : lhHeader(210, 18, contactBlock()) },
    footers: { default: navyFooter(210, 18, ss ? [footLines()[0], SS_FOOT] : footLines()) }, children: body }]),
    ss ? 'IVISION-StaySuite-Letterhead.docx' : 'IVISION-Letterhead.docx');
}

const SS_FOOT = [t('iVision StaySuite is a product of IVISION Smart Resources · www.i-visionsmart.com/staysuite', { pt: 7.3, color: C.onDark })];
// Sample demo-invitation letter on the StaySuite letterhead (overwrite freely)
function staysuiteLetterBody() {
  const b = (x) => p(t(x), { after: 140, line: 300 });
  return [
    table([mm(87), mm(87)], [row([
      cell([p([t('Ref: '), t('IVS/SS/2026/___', { bold: true })])], { w: mm(87), pad: 0 }),
      cell([p([t('Date: '), t('___ ________ 2026', { bold: true })], { align: AlignmentType.RIGHT })], { w: mm(87), pad: 0 }),
    ])]),
    p(t(''), { after: 160 }),
    ...['The General Manager', 'Hotel name', 'Address'].map((x) => p(t(x), { line: 300 })),
    p(t(''), { after: 100 }),
    p(t('Dear Sir/Madam,'), { after: 140 }),
    p(t('INVITATION TO A DEMONSTRATION OF iVISION STAYSUITE', { bold: true }), { after: 140 }),
    b('iVision StaySuite is hotel management software made in Nigeria by IVISION Smart Resources. It runs bookings, the front desk, housekeeping, restaurants and bars, stores, HR and payroll and accounts in one system, with a guest app and your own booking website.'),
    b('Because StaySuite runs on a server inside the hotel, check-ins, tills, kitchen screens and printers keep working when the internet drops. Prices are in naira, with 7.5% VAT, PAYE and pension built in, and every sale, charge and stock movement is tied to a person and a shift.'),
    b('We would be pleased to show you StaySuite in a 30-minute demonstration using your own room types and prices, at your property or online. Please contact us on 0803 388 5969 (call or WhatsApp) or info@i-visionsmart.com to agree a convenient time. More information is at www.i-visionsmart.com/staysuite.'),
    p(t('Yours faithfully,'), { after: 800 }),
    p(t('Hamisu Bashiru', { bold: true })),
    p(t('CEO / Managing Director')),
    p(t('IVISION Smart Resources')),
  ];
}

// ---------------------------------------------------------------- INVOICE / QUOTATION
const SS_ITEMS = [
  'iVision StaySuite plan: [Essentials / Professional / Resort], [monthly subscription / one-time licence]',
  'Set-up: server installation, network, printers and card terminals',
  'Data loading: rooms, rates, menus, stock, suppliers and staff',
  'On-site training, department by department',
  'Hardware (if required): server PC, 80 mm thermal printers',
  'Support and updates (monthly)',
];
async function billing(kind) {
  const isInv = kind === 'invoice';
  const ss = kind === 'staysuite';
  const inner = mm(174);
  const titleBlock = [
    p(t(isInv ? 'INVOICE' : 'QUOTATION', { pt: 22, bold: true }), { align: AlignmentType.RIGHT }),
    p(t(isInv ? 'Tax invoice' : ss ? 'iVision StaySuite · valid for 14 days' : 'Valid for 14 days', { pt: 8.5, color: C.slate }), { align: AlignmentType.RIGHT }),
  ];
  const col = Math.round(inner / 3);
  const info = table([col, col, inner - 2 * col], [row([
    cell([label('From'), p(t(CO.name, { pt: 8.5, bold: true })), p(t(CO.addr1, { pt: 8.5 })), p(t('Kaduna, Kaduna State', { pt: 8.5 })),
      p(t('BN 8903771 · TIN 33602313-0001', { pt: 8.5 })), p(t('0803 388 5969', { pt: 8.5 })), p(t(CO.email, { pt: 8.5 }))], { w: col, pad: 0, padX: 1 }),
    cell([label(isInv ? 'Bill to' : 'Prepared for'), field(), field(), field(), p(t('Client TIN', { pt: 7.5, color: C.slate }), { before: 40 }), field()], { w: col, pad: 0, padX: 2 }),
    cell([label(isInv ? 'Invoice no.' : 'Quotation no.'), field(isInv ? 'IVS-INV-' : ss ? 'IVS-SS-QT-' : 'IVS-QT-'),
      table([Math.round((inner - 2 * col - mm(4)) / 2), (inner - 2 * col - mm(4)) - Math.round((inner - 2 * col - mm(4)) / 2)], [row([
        cell([label('Date'), field()], { w: Math.round((inner - 2 * col - mm(4)) / 2), pad: 0, padX: 0.5 }),
        cell([label(isInv ? 'Due date' : 'Valid until'), field()], { w: (inner - 2 * col - mm(4)) - Math.round((inner - 2 * col - mm(4)) / 2), pad: 0, padX: 0.5 }),
      ])]),
      label(isInv ? 'Quotation / PO ref.' : ss ? 'Property' : 'Project / site'), field()], { w: inner - 2 * col, pad: 0, padX: 1 }),
  ])]);

  const W = [mm(9), mm(88), mm(17), mm(30), mm(30)];
  const head = ['#', 'Description', 'Qty', 'Unit price (₦)', 'Amount (₦)'];
  const hb = { top: NONE, left: NONE, right: NONE, bottom: NONE };
  const items = table(W, [
    row(head.map((h, i) => cell([p(t(h, { pt: 7, bold: true, color: C.white, caps: true }), { align: i >= 2 ? AlignmentType.RIGHT : undefined })],
      { w: W[i], fill: C.midnight, pad: 1.8, borders: hb }))),
    ...Array.from({ length: 8 }, (_, r) => row(W.map((w, i) => cell([p(t(i === 0 ? String(r + 1) : (i === 1 && ss && SS_ITEMS[r]) ? SS_ITEMS[r] : ' ', { pt: i === 1 ? 8.5 : 9 }), { align: i >= 2 ? AlignmentType.RIGHT : undefined })],
      { w, fill: r % 2 ? C.mist : undefined, pad: 1.8, borders: { ...hb, bottom: line(C.line, 4) } })), mm(8))),
  ]);

  const totRows = (isInv ? ['Subtotal', 'Discount', 'VAT (7.5%)', 'Amount paid'] : ['Subtotal', 'Discount', 'VAT (7.5%)'])
    .map((l) => row([cell([p(t(l, { pt: 9 }))], { w: mm(42), pad: 1.4, borders: { ...hb, bottom: line(C.line, 4) } }),
      cell([p(t(' ', { pt: 9 }), { align: AlignmentType.RIGHT })], { w: mm(30), pad: 1.4, borders: { ...hb, bottom: line(C.line, 4) } })]));
  totRows.push(row([cell([p(t(isInv ? 'Balance due (₦)' : 'Total (₦)', { pt: 10, bold: true, color: C.white }))], { w: mm(42), fill: C.midnight, pad: 2 }),
    cell([p(t(' ', { pt: 10, bold: true, color: C.white }), { align: AlignmentType.RIGHT })], { w: mm(30), fill: C.midnight, pad: 2 })]));
  const box = (children, w) => cell(children, { w, pad: 3, padX: 3.5, borders: { top: line(), bottom: line(), left: line(), right: line() } });
  const leftBox = ss
    ? [label('Property details'), table([mm(85)], ['Rooms', 'Outlets (restaurant, bar, spa, events)', 'Users and devices', 'Target go-live date'].map((x) =>
        row([cell([p(t(x + ':', { pt: 8, color: C.slate }))], { w: mm(85), pad: 1.2, padX: 0, borders: { top: NONE, left: NONE, right: NONE, bottom: line('B9C6D8', 6) } })], mm(6))))]
    : isInv
    ? [label('NRS e-invoice'), p(t('IRN and QR code will appear here once IVISION is onboarded to the Nigeria Revenue Service e-invoicing system.', { pt: 8, color: C.slate }))]
    : [label('Scope summary'), field(), field(), field(), field()];
  const mid = table([mm(92), mm(10), mm(72)], [row([box(leftBox, mm(92)), cell([p(t(''))], { w: mm(10) }),
    cell([table([mm(42), mm(30)], totRows)], { w: mm(72), pad: 0 })])]);

  const payBox = ss
    ? [label('Plan and billing'), p([t('Plan:  ', { pt: 8.3, color: C.slate }), t('☐ Essentials   ☐ Professional   ☐ Resort', { pt: 8.3 })]),
       p([t('Billing:  ', { pt: 8.3, color: C.slate }), t('☐ Monthly subscription   ☐ One-time licence', { pt: 8.3 })]),
       p([t('Payment: ', { pt: 8.3, color: C.slate }), ph('[e.g. set-up and hardware 70% on acceptance, balance at go-live]')]),
       p([t('Go-live: ', { pt: 8.3, color: C.slate }), ph('[weeks after acceptance]')])]
    : isInv
    ? [label('Payment details'), p([t('Account name: ', { pt: 8.3, color: C.slate }), t(CO.name, { pt: 8.3, bold: true })]),
       p([t('Bank: ', { pt: 8.3, color: C.slate }), ph('[Bank name]')]), p([t('Account no.: ', { pt: 8.3, color: C.slate }), ph('[Account number]')]),
       p(t('Use the invoice number as the payment reference.', { pt: 8.3, color: C.slate }))]
    : [label('Delivery and payment'), p([t('Estimated delivery: ', { pt: 8.3, color: C.slate }), ph('[weeks after deposit]')]),
       p(t('Payment: 70% deposit on acceptance (equipment), 30% on completion, unless otherwise agreed.', { pt: 8.3, color: C.slate })),
       p([t('Workmanship warranty: ', { pt: 8.3, color: C.slate }), ph('[period]'), t(' from handover. Equipment: manufacturer warranty.', { pt: 8.3, color: C.slate })])];
  const termsBox = [label('Terms'), p(t(ss
    ? 'iVision StaySuite is licensed to the client by IVISION Smart Resources. The hotel owns its data and may request a full copy at any time. Subscriptions are billed monthly in advance. Go-live follows on-site training and a parallel run. Hardware prices may change with exchange rates after the validity date.'
    : isInv
    ? 'Payment due within 14 days of invoice date unless otherwise agreed. Equipment remains the property of IVISION Smart Resources until paid in full. Warranty and support terms are as stated in the accepted quotation.'
    : 'Prices are in Naira and include VAT where shown. Equipment prices may change with exchange rates after the validity date. Work outside the scope above is quoted separately. Acceptance of this quotation forms an agreement on these terms.',
  { pt: 8.3, color: C.slate }))];
  const pay = table([mm(84), mm(6), mm(84)], [row([box(payBox, mm(84)), cell([p(t(''))], { w: mm(6) }), box(termsBox, mm(84))])]);
  const sig = table([mm(70), mm(34), mm(70)], [row([
    cell([p(t(' '), { border: { bottom: line(C.midnight, 6) } }), p(t(isInv ? 'Authorised signatory and stamp' : 'For IVISION Smart Resources', { pt: 7.5, color: C.slate }))], { w: mm(70), pad: 0 }),
    cell([p(t(''))], { w: mm(34) }),
    cell(isInv ? [p(t('Thank you for your business.', { pt: 11, bold: true, color: C.link }), { align: AlignmentType.RIGHT })]
      : [p(t(' '), { border: { bottom: line(C.midnight, 6) } }), p(t('Accepted by client: name, signature, date', { pt: 7.5, color: C.slate }))], { w: mm(70), pad: 0, v: VerticalAlign.BOTTOM }),
  ])]);
  const gap = (n = 200) => p(t(''), { after: n });
  await save(docBase([{ properties: a4Page(42, 28), headers: { default: ss ? lhHeader(210, 18, titleBlock, 74, SS_LOGO) : lhHeader(210, 18, titleBlock) },
    footers: { default: navyFooter(210, 18, [footLines()[0], ss ? SS_FOOT : [t(`2 Sokoto Close, Sokoto Road, Kaduna · 0803 388 5969 · ${CO.email} · ${CO.web}`, { pt: 7.3, color: C.onDark })]]) },
    children: [info, gap(240), items, gap(200), mid, gap(240), pay, gap(500), sig] }]),
    isInv ? 'IVISION-Invoice.docx' : ss ? 'IVISION-StaySuite-Quotation.docx' : 'IVISION-Quotation.docx');
}

// ---------------------------------------------------------------- RECEIPT (A5)
async function receipt() {
  const inner = mm(124);
  const titleBlock = [p(t('RECEIPT', { pt: 16, bold: true }), { align: AlignmentType.RIGHT }),
    p([t('No. ', { pt: 8.5 }), t('IVS-RCT-______', { pt: 8.5, bold: true })], { align: AlignmentType.RIGHT })];
  const r2 = (l, h = 8) => row([cell([p(t(l, { pt: 6.8, bold: true, color: C.slate, caps: true }))], { w: mm(38), pad: 0, v: VerticalAlign.BOTTOM }),
    cell([field()], { w: inner - mm(38), pad: 0, v: VerticalAlign.BOTTOM })], mm(h));
  const rows = table([mm(38), inner - mm(38)], [r2('Date'), r2('Received from'), r2('The sum of (words)'), r2(''), r2('Being payment for'), r2('Invoice / quotation no.')]);
  const methods = p(['Bank transfer', 'POS', 'Cash', 'Cheque'].flatMap((m) => [t('☐ ', { pt: 10 }), t(m + '     ', { pt: 8.5 })]), { before: 60 });
  const amt = table([mm(60), mm(6), inner - mm(66)], [row([
    cell([p([t('AMOUNT ₦  ', { pt: 7, bold: true, color: C.slate }), t(' ', { pt: 14, bold: true })])], { w: mm(60), pad: 2.5, padX: 3,
      borders: { top: line(C.midnight, 12), bottom: line(C.midnight, 12), left: line(C.midnight, 12), right: line(C.midnight, 12) }, v: VerticalAlign.CENTER }),
    cell([p(t(''))], { w: mm(6) }),
    cell([p(t('Balance outstanding: ₦ ____________', { pt: 8.5, color: C.slate }))], { w: inner - mm(66), v: VerticalAlign.CENTER, pad: 0 }),
  ])]);
  const sig = table([mm(56), mm(28), mm(40)], [row([
    cell([p(t(' '), { border: { bottom: line(C.midnight, 6) } }), p(t('Received by (name and signature)', { pt: 7, color: C.slate }))], { w: mm(56), pad: 0 }),
    cell([p(t(''))], { w: mm(28) }),
    cell([p(t(' '), { border: { bottom: line(C.midnight, 6) } }), p(t('Stamp', { pt: 7, color: C.slate }))], { w: mm(40), pad: 0 })])]);
  await save(docBase([{ properties: { page: { size: { width: mm(148), height: mm(210) }, margin: { top: mm(31), bottom: mm(22), left: mm(12), right: mm(12), header: mm(8), footer: 0 } } },
    headers: { default: lhHeader(148, 12, titleBlock, 44) },
    footers: { default: navyFooter(148, 12, [[t(CO.name, { pt: 6.4, bold: true, color: C.white }), t(' · CAC BN 8903771 · TIN 33602313-0001', { pt: 6.4, color: C.onDark })],
      [t(`2 Sokoto Close, Sokoto Road, Kaduna · 0803 388 5969 · ${CO.web}`, { pt: 6.4, color: C.onDark })]], 7) },
    children: [rows, p(t('PAYMENT METHOD', { pt: 6.8, bold: true, color: C.slate }), { before: 160 }), methods, p(t(''), { after: 160 }), amt,
      p(t(''), { after: 700 }), sig,
      p(t('This receipt confirms payment only. Keep it for warranty claims. Thank you for choosing IVISION Smart Resources.', { pt: 7, color: C.slate }), { before: 300 })] }]),
  'IVISION-Receipt-A5.docx');
}

// ---------------------------------------------------------------- COMPLIMENT SLIP (DL 210x99)
async function complimentSlip() {
  const inner = mm(182);
  const right = [p(t(CO.addr1, { pt: 7.8, bold: true }), { align: AlignmentType.RIGHT }), p(t(CO.addr2, { pt: 7.8, color: C.slate }), { align: AlignmentType.RIGHT }),
    p(t(CO.phones, { pt: 7.8, color: C.slate }), { align: AlignmentType.RIGHT }), p(t(CO.email, { pt: 7.8, color: C.slate }), { align: AlignmentType.RIGHT }),
    p(t(CO.web, { pt: 7.8, bold: true }), { align: AlignmentType.RIGHT })];
  await save(docBase([{ properties: { page: { size: { width: mm(210), height: mm(99) }, margin: { top: mm(10), bottom: mm(14), left: mm(14), right: mm(14), header: 0, footer: 0 } } },
    footers: { default: navyFooter(210, 14, [[t(CO.name, { pt: 7, bold: true, color: C.white }), t(' · CAC BN 8903771 · ' + CO.services, { pt: 7, color: C.onDark })]], 7) },
    children: [p(floatImg('brand-bar.png', 210, 2.2, 0, 0)),
      table([Math.round(inner * 0.55), inner - Math.round(inner * 0.55)], [row([
        cell([p(img('logo-horizontal-1000.png', 50, 50 * 120 / 391)), p(t('With compliments', { pt: 17, bold: true }), { before: 200 })], { w: Math.round(inner * 0.55), pad: 0 }),
        cell(right, { w: inner - Math.round(inner * 0.55), pad: 0 })])]),
      p(t(''), { after: 120 })] }]), 'IVISION-Compliment-Slip-DL.docx');
}

// ---------------------------------------------------------------- BUSINESS CARDS (85 x 55 mm)
async function businessCards(ss = false) {
  const cardPage = { page: { size: { width: mm(85), height: mm(55) }, margin: { top: mm(6), bottom: mm(2), left: mm(10), right: mm(4), header: 0, footer: 0 } } };
  const back = (name, title, lines, qr, caption = 'SAVE CONTACT', prod = null) => ({ properties: cardPage, children: [
    p([floatImg('card-side-strip.png', 4, 55, 0, 0), floatImg('mark-1024.png', 10, 7.5, 71, 4), floatImg(qr, 17, 17, 64, 34)]),
    ...name.map((n) => p(t(n, { pt: 12, bold: true }), { line: 250 })),
    p(t(title, { pt: 6.5, bold: true, color: C.link, caps: true, spacing: 10 }), { before: 30, after: prod ? 20 : 200 }),
    ...(prod ? [p(t(prod, { pt: 6, bold: true, color: C.sparkInk }), { after: 200 })] : []),
    ...lines.map(([k, v]) => p([t(k + '   ', { pt: 6.6, bold: true, color: C.link }), t(v, { pt: 6.6 })], { line: 260 })),
    p(t(caption, { pt: 4.5, color: C.slate }), { align: AlignmentType.RIGHT, before: 260, indent: { right: mm(1.5) } }),
  ] });
  const frontPage = (file) => ({ properties: { page: { size: { width: mm(85), height: mm(55) }, margin: { top: 0, bottom: 0, left: 0, right: 0, header: 0, footer: 0 } } },
    children: [p(floatImg(file, 85, 55, 0, 0))] });
  if (ss) {
    const prod = 'iVision StaySuite · IVISION Smart Resources';
    const web = 'i-visionsmart.com/staysuite';
    return save(docBase([
      frontPage('staysuite-card-front.png'),
      back(['Hamisu Bashiru'], 'CEO / Managing Director', [['T', '+234 803 388 5969'], ['E', CO.email], ['W', web]], 'qr-staysuite.png', 'SEE STAYSUITE', prod),
      back(['Khadijah Umar', 'Abubakar'], 'General Manager', [['T', '+234 813 395 9129'], ['W', web]], 'qr-staysuite.png', 'SEE STAYSUITE', prod),
    ]), 'IVISION-StaySuite-Business-Cards.docx');
  }
  await save(docBase([
    frontPage('business-card-front.png'),
    back(['Hamisu Bashiru'], 'CEO / Managing Director', [['T', '+234 803 388 5969'], ['E', CO.email], ['W', CO.web], ['A', '2 Sokoto Close, Sokoto Road, Kaduna']], 'qr-vcard-hamisu-bashiru.png'),
    back(['Khadijah Umar', 'Abubakar'], 'General Manager', [['T', '+234 813 395 9129'], ['W', CO.web], ['A', '2 Sokoto Close, Sokoto Road, Kaduna']], 'qr-vcard-khadijah-umar-abubakar.png'),
  ]), 'IVISION-Business-Cards.docx');
}

// ---------------------------------------------------------------- STAFF ID CARDS (CR80 portrait 54 x 85.6 mm)
async function idCards() {
  const W = 54, H = 85.6, inner = mm(W - 8);
  const pageProps = { page: { size: { width: mm(W), height: mm(H) }, margin: { top: mm(24), bottom: mm(9), left: mm(4), right: mm(4), header: mm(0), footer: 0 } } };
  const staffFoot = new Footer({ children: [table([mm(W)], [row([cell([p(t('STAFF', { pt: 8, bold: true, spacing: 120 }), { align: AlignmentType.CENTER })],
    { w: mm(W), fill: C.spark, v: VerticalAlign.CENTER, pad: 1.5 })], mm(8))], { indent: -mm(4) })] });
  const navyHead = new Header({ children: [table([mm(W)], [row([cell([p(img('logo-horizontal-reversed-2000.png', 34, 34 * 120 / 391), { align: AlignmentType.CENTER })],
    { w: mm(W), fill: C.midnight, v: VerticalAlign.CENTER, pad: 6 })], mm(21)),
    row([cell([p(img('brand-bar.png', W, 1.4))], { w: mm(W), pad: 0, padX: 0 })])], { indent: -mm(4) })] });
  const front = (name, title, id, dept) => ({ properties: pageProps, headers: { default: navyHead }, footers: { default: staffFoot }, children: [
    table([mm(22)], [row([cell([p(t('Passport photo', { pt: 5.5, color: C.slate }), { align: AlignmentType.CENTER })],
      { w: mm(22), fill: C.mist, v: VerticalAlign.CENTER, borders: { top: line(C.line, 8), bottom: line(C.line, 8), left: line(C.line, 8), right: line(C.line, 8) } })], mm(25))],
      { align: AlignmentType.CENTER }),
    p(t(name, { pt: 10, bold: true }), { align: AlignmentType.CENTER, before: 100 }),
    p(t(title, { pt: 6, bold: true, color: C.link, caps: true }), { align: AlignmentType.CENTER, before: 20, after: 100 }),
    table([Math.round(inner / 2), inner - Math.round(inner / 2)], [
      row([['Staff ID', id], ['Department', dept]].map(([k, v], i) => cell([p(t(k, { pt: 4.6, bold: true, color: C.slate, caps: true })), p(t(v, { pt: 6, bold: true }))], { w: i ? inner - Math.round(inner / 2) : Math.round(inner / 2), pad: 0.6 }))),
      row([['Issued', '__ / ____'], ['Expires', '__ / ____']].map(([k, v], i) => cell([p(t(k, { pt: 4.6, bold: true, color: C.slate, caps: true })), p(t(v, { pt: 6, bold: true }))], { w: i ? inner - Math.round(inner / 2) : Math.round(inner / 2), pad: 0.6 }))),
    ]),
  ] });
  const backProps = { page: { size: { width: mm(W), height: mm(H) }, margin: { top: mm(5), bottom: mm(2), left: mm(5), right: mm(5), header: 0, footer: 0 } } };
  const bi = mm(W - 10);
  const back = { properties: backProps, headers: { default: new Header({ children: [p(t(''))] }) }, footers: { default: new Footer({ children: [p(t(''))] }) }, children: [
    p(img('mark-1024.png', 12, 9), { align: AlignmentType.CENTER, after: 60 }),
    p([t('This card is the property of ', { pt: 5.6, color: C.slate }), t('IVISION Smart Resources', { pt: 5.6, bold: true }),
      t(' and must be worn visibly on duty. It is not transferable. If found, please return to:', { pt: 5.6, color: C.slate })], { align: AlignmentType.CENTER }),
    p(t('2 Sokoto Close, Sokoto Road, Kaduna', { pt: 5.6, bold: true }), { align: AlignmentType.CENTER }),
    p([t('Tel: ', { pt: 5.6, color: C.slate }), t('0803 388 5969', { pt: 5.6, bold: true })], { align: AlignmentType.CENTER, after: 120 }),
    table([Math.round(bi / 2), bi - Math.round(bi / 2)], [row([
      cell([p(t('Emergency contact', { pt: 4.6, bold: true, color: C.slate, caps: true })), field()], { w: Math.round(bi / 2), pad: 0.5 }),
      cell([p(t('Blood group (optional)', { pt: 4.6, bold: true, color: C.slate, caps: true })), field()], { w: bi - Math.round(bi / 2), pad: 0.5 })])]),
    p(t(''), { after: 120 }),
    table([Math.round(bi * 0.55), bi - Math.round(bi * 0.55)], [row([
      cell([p(t(' ', { pt: 12 }), { border: { bottom: line('9FB0C6', 6) } }), p(t('Holder signature', { pt: 4.6, color: C.slate, caps: true }))], { w: Math.round(bi * 0.55), pad: 0.5, v: VerticalAlign.BOTTOM }),
      cell([p(img('qr-website.png', 13, 13), { align: AlignmentType.CENTER }), p(t('i-visionsmart.com', { pt: 4.4, color: C.slate }), { align: AlignmentType.CENTER })], { w: bi - Math.round(bi * 0.55), pad: 0.5 })])]),
    p(t('Authorised by: ______________________', { pt: 5, color: C.slate }), { align: AlignmentType.CENTER, before: 160 }),
    p(t('For IVISION Smart Resources · CAC BN 8903771', { pt: 5, color: C.slate }), { align: AlignmentType.CENTER }),
  ] };
  await save(docBase([front('Hamisu Bashiru', 'CEO / Managing Director', 'IVS-001', 'Management'),
    front('Khadijah Umar Abubakar', 'General Manager', 'IVS-002', 'Operations'), back]), 'IVISION-Staff-ID-Cards.docx');
}

(async () => {
  await letterhead(); await billing('invoice'); await billing('quotation');
  await letterhead(true); await billing('staysuite'); await receipt(); await complimentSlip();
  await businessCards(); await businessCards(true); await idCards();
})();
