const PHONE = '9779845656595';
const NE = document.documentElement.lang === 'ne';
const T = NE ? {
  hello: 'नमस्ते धर्मराज कार्टेल, मलाई मूल्य चाहियो।', name: 'नाम: ', biz: 'व्यवसाय: ', line: 'सामानको किसिम: ', qty: 'परिमाण: ', details: 'विवरण: ', src: 'हामीबारे कहाँबाट थाहा पाउनुभयो: ',
  ask: 'मूल्य सोध्नुहोस्', askLabel: n => n + ' को मूल्य सोध्नुहोस्', askMsg: 'नमस्ते धर्मराज कार्टेल, कृपया यसको मूल्य, स्टक र डेलिभरी बताउनुहोस्: ',
  count: n => n + ' वटा सामान', none: 'मिल्ने सामान भेटिएन। अर्को शब्द वा समूह प्रयोग गर्नुहोस्।'
} : {
  hello: 'Namaste Dharamraj Cartel, I would like a price.', name: 'Name: ', biz: 'Business: ', line: 'Product line: ', qty: 'Quantity: ', details: 'Details: ', src: 'Heard about us via: ',
  ask: 'Ask price', askLabel: n => 'Ask the price of ' + n, askMsg: 'Namaste Dharamraj Cartel, please share price, stock and delivery for: ',
  count: n => n + (n === 1 ? ' product' : ' products'), none: 'No products match. Try another word or group.'
};
const whatsapp = text => 'https://wa.me/' + PHONE + '?text=' + encodeURIComponent(text);

const form = document.getElementById('form');
if (form) {
  const value = id => document.getElementById(id).value.trim();
  document.querySelectorAll('[data-line]').forEach(link => {
    link.addEventListener('click', () => { document.getElementById('f-line').value = link.dataset.line; });
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    const lines = [
      T.hello,
      T.name + value('f-name'),
      T.biz + (value('f-biz') || '-'),
      T.line + value('f-line'),
      T.qty + (value('f-qty') || '-'),
      T.src + (value('f-src') || '-'),
      T.details + value('f-msg')
    ];
    window.open(whatsapp(lines.join('\n')), '_blank', 'noopener,noreferrer');
  });
}

const list = document.getElementById('goods');
if (list) {
  const LINES = {
    steel: ['Stainless Steel'],
    vehicle: ['Motorcycle Parts', 'Motor Vehicle Parts', 'EV Parts', 'Tyres'],
    electrical: ['Electrical', 'Electronics'],
    machinery: ['Machinery Parts', 'Generators'],
    hardware: ['Hardware', 'Wires', 'G.I. Wire', 'Welding Rod', 'Slotted Angle', 'Tool Sets', 'Hand Tools', 'Power Tools', 'Safety Gear', 'Safes & Security', 'Garden Tools'],
    construction: ['Bricks and Blocks', 'Aggregates', 'Bitumen', 'Cement', 'Fiber', 'G.I. Sheet', 'GI Pipes', 'M.S. Pipe', 'M.S. Section', 'Sheets', 'Shutter Section', 'Gabion']
  };
  const search = document.getElementById('search');
  const group = document.getElementById('group');
  const count = document.getElementById('count');
  const chips = [...document.querySelectorAll('#lines [data-line]')];
  let line = new URLSearchParams(location.search).get('line') || '';
  if (!LINES[line]) line = '';

  const fillGroups = () => {
    const keep = group.value;
    group.length = 1;
    [...new Set(GOODS.map(g => g.c))]
      .filter(c => !line || LINES[line].includes(c))
      .forEach(c => group.add(new Option(c, c)));
    group.value = [...group.options].some(o => o.value === keep) ? keep : '';
  };

  const render = () => {
    const q = search.value.trim().toLowerCase();
    const found = GOODS.filter(g =>
      (!line || LINES[line].includes(g.c)) &&
      (!group.value || g.c === group.value) &&
      (g.n + ' ' + g.c).toLowerCase().includes(q));
    list.replaceChildren(...found.map(g => {
      const li = document.createElement('li');
      const name = document.createElement('strong');
      const cat = document.createElement('span');
      const ask = document.createElement('a');
      name.textContent = g.n;
      cat.textContent = g.c;
      ask.textContent = T.ask;
      ask.setAttribute('aria-label', T.askLabel(g.n));
      ask.href = whatsapp(T.askMsg + g.n);
      ask.target = '_blank';
      ask.rel = 'noopener noreferrer';
      li.append(name, cat, ask);
      return li;
    }));
    count.textContent = found.length ? T.count(found.length) : T.none;
  };

  const setLine = value => {
    line = value;
    chips.forEach(c => c.setAttribute('aria-pressed', String(c.dataset.line === line)));
    const url = new URL(location.href);
    if (line) url.searchParams.set('line', line); else url.searchParams.delete('line');
    history.replaceState(null, '', url);
    fillGroups();
    render();
  };

  chips.forEach(c => c.addEventListener('click', () => setLine(c.dataset.line)));
  search.addEventListener('input', render);
  group.addEventListener('change', render);
  setLine(line);
}

// ---------- Gitti, sand and cement calculator (index page) ----------
// RATES: fill in today's rate to show a rough cost (Rs per cft; cement Rs per 50 kg bag).
// Leave a rate as null and the calculator asks the customer to get the rate on WhatsApp.
const RATES = { g20: null, g12: null, g10: null, dust: null, sand: null, cement: null };
const calc = document.getElementById('calc-form');
if (calc) {
  const C = NE ? {
    names: { g20: 'गिट्टी 3/4″ (20 mm)', g12: 'गिट्टी 1/2″ (12 mm)', g10: 'गिट्टी 3/8″ (10 mm)', dust: 'ढुङ्गाको धुलो', sand: 'बालुवा', cement: 'सिमेन्ट' },
    jobs: { rcc: 'RCC (1:1.5:3)', pcc: 'PCC (1:2:4)', fill: 'भर्ने काम' },
    bags: n => n + ' बोरा', tippers: n => 'करिब ' + n + ' टिपर',
    cost: n => 'अनुमानित मूल्य: रु. ' + n + ' (सामान मात्र; ढुवानी र भ्याट बाहेक)।',
    noRate: 'आजको दर WhatsApp मा सोध्नुहोस्।',
    fillNote: 'अनुमानित परिमाण मात्र। खाँदेपछि सामान थिचिन्छ, त्यसैले अलि बढी चाहिन्छ। कति थप्ने भनेर इन्जिनियर वा मिस्त्रीलाई सोध्नुहोस्। ',
    note: 'अनुमानित परिमाण मात्र। ढलानमा सुख्खा सामानका लागि ५४% थपिएको छ। ',
    hello: 'नमस्ते धर्मराज कार्टेल, कृपया यसको आजको दर दिनुहोस्:', work: 'काम: ', size: 'नाप: ', site: 'साइट: '
  } : {
    names: { g20: 'Gitti 3/4″ (20 mm)', g12: 'Gitti 1/2″ (12 mm)', g10: 'Gitti 3/8″ (10 mm)', dust: 'Stone dust', sand: 'Sand (balu)', cement: 'Cement' },
    jobs: { rcc: 'RCC (1:1.5:3)', pcc: 'PCC (1:2:4)', fill: 'Filling' },
    bags: n => n + ' bags', tippers: n => 'about ' + n + (n === '1.0' ? ' tipper' : ' tippers'),
    cost: n => 'Rough cost: Rs ' + n + ' (material only; delivery and VAT not included).',
    noRate: "Ask us for today's rate on WhatsApp.",
    fillNote: 'Rough quantity only. Filling packs down when compacted, so you will need some extra. Ask your engineer or mason how much. ',
    note: 'Rough quantity only. For concrete, 54% is added for dry material. ',
    hello: "Namaste Dharamraj Cartel, please give me today's rate for:", work: 'Work: ', size: 'Size: ', site: 'Site: '
  };
  const MIX = { rcc: [1, 1.5, 3], pcc: [1, 2, 4] };
  const BAG_CFT = 1.226; // one 50 kg cement bag is about 0.0347 m3
  const num = id => parseFloat(document.getElementById(id).value);
  const job = document.getElementById('c-job');
  const matWrap = document.getElementById('c-mat-wrap');
  const out = document.getElementById('c-out');
  const listEl = document.getElementById('c-list');
  const note = document.getElementById('c-note');
  const wa = document.getElementById('c-wa');
  const money = n => Math.round(n).toLocaleString('en-IN');

  const update = () => {
    matWrap.hidden = job.value !== 'fill';
    const len = num('c-len'), wid = num('c-wid'), thk = num('c-thk');
    const tip = num('c-tip'); // optional: tipper sizes differ, so there is no default
    if (!(len > 0 && wid > 0 && thk > 0)) { out.hidden = true; return; }
    const vol = len * wid * thk / 12; // cft of finished work
    let items;
    if (job.value === 'fill') {
      items = [[document.getElementById('c-mat').value, Math.ceil(vol), 'cft']];
    } else {
      const [c, s, g] = MIX[job.value], dry = vol * 1.54, parts = c + s + g;
      items = [['g20', Math.ceil(dry * g / parts), 'cft'], ['sand', Math.ceil(dry * s / parts), 'cft'], ['cement', Math.ceil(dry * c / parts / BAG_CFT), 'bag']];
    }
    let total = 0, priced = true;
    const rows = items.map(([key, qty, unit]) => {
      const li = document.createElement('li');
      const name = document.createElement('span');
      const amount = document.createElement('strong');
      name.textContent = C.names[key];
      amount.textContent = unit === 'bag' ? C.bags(qty) : qty + ' cft' + (tip > 0 ? ', ' + C.tippers((qty / tip).toFixed(1)) : '');
      li.append(name, amount);
      if (RATES[key] == null) priced = false; else total += qty * RATES[key];
      return li;
    });
    listEl.replaceChildren(...rows);
    note.textContent = (job.value === 'fill' ? C.fillNote : C.note) + (priced ? C.cost(money(total)) : C.noRate);
    const site = document.getElementById('c-site').value.trim();
    const msg = [C.hello,
      ...items.map(([key, qty, unit]) => '- ' + C.names[key] + ': ' + (unit === 'bag' ? C.bags(qty) : qty + ' cft')),
      C.work + C.jobs[job.value],
      C.size + len + ' x ' + wid + ' ft, ' + thk + ' in'];
    if (site) msg.push(C.site + site);
    wa.href = whatsapp(msg.join('\n'));
    out.hidden = false;
  };
  calc.addEventListener('input', update);
  calc.addEventListener('change', update);
  calc.addEventListener('submit', event => event.preventDefault());
  update();
}
