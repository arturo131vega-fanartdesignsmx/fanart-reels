// Title de-duplication: Pokémon name only once. Exposes window.__TD(title) -> {nt, why}
(function () {
  const REG = ['Alolan', 'Galarian', 'Hisuian', 'Paldean'];
  const FORMP = ['Mega', 'Tera', 'Armored', 'Fan'];
  const SUF = ['EX', 'GX', 'V', 'VSTAR', 'VMAX'];
  const OV = {
    "Braixen Pokemon Proxy Card incl. Charizard & Braixen GX Tag Team": "Braixen Pokemon Proxy Card incl. Charizard Tag Team GX",
    "Togepi & Togepi Cleffa Igglybuff GX Pokemon Proxy Card": "Togepi Pokemon Proxy Card incl. Cleffa & Igglybuff Tag Team GX",
    "Machamp VMAX & Marshadow Machamp GX Pokemon Proxy Card": "Machamp VMAX Pokemon Proxy Card incl. Marshadow Tag Team GX",
    "Zoroark EX, Zoroark GX & Greninja Zoroark Tag Team Pokemon Proxy Card": "Zoroark EX & GX Pokemon Proxy Card incl. Greninja Tag Team",
    "Astronaut Pikachu EX & Pikachu Zekrom EX Pokemon Proxy Card": "Astronaut Pikachu EX Pokemon Proxy Card incl. Zekrom Tag Team",
    "Pikachu EX & Pikachu Mew EX Pokemon Proxy Card": "Pikachu EX Pokemon Proxy Card incl. Mew Duo",
    "Mr. Mime, Tera Mr. Mime EX & Mime Jr. Pokemon Proxy Card": "Mr. Mime & Mime Jr. Pokemon Proxy Card incl. Tera EX",
    "Mr. Rime, Mr. Rime EX & Galarian Mr. Mime Pokemon Proxy Card": "Mr. Rime EX & Galarian Mr. Mime Pokemon Proxy Card",
    "Jynx & Smoochum Pokemon Proxy Card incl. Jynx EX": "Jynx EX & Smoochum Pokemon Proxy Card",
    "Lycanroc Midnight & Lycanroc EX Pokemon Proxy Card incl. Shiny": "Lycanroc EX Pokemon Proxy Card incl. Midnight Form & Shiny",
    "Lycanroc Dusk & Lycanroc EX Pokemon Proxy Card incl. Shiny": "Lycanroc EX Pokemon Proxy Card incl. Dusk Form & Shiny",
    "Lycanroc Midday & Lycanroc EX Pokemon Proxy Card incl. Shiny": "Lycanroc EX Pokemon Proxy Card incl. Midday Form & Shiny",
    "Mimikyu EX Tera & Mimikyu VMAX Pokemon Proxy Card": "Mimikyu VMAX Pokemon Proxy Card incl. Tera EX",
    "Sandslash EX, Alolan & Shiny Sandslash Pokemon Proxy Card": "Sandslash EX Pokemon Proxy Card incl. Alolan Form & Shiny",
    "Zekrom EX, GX & N's Zekrom Pokemon Proxy Card incl. Shiny": "Zekrom EX, GX Pokemon Proxy Card incl. N's Version & Shiny",
    "Reshiram & Reshiram EX Pokemon Proxy Card incl. N's Reshiram and Shiny": "Reshiram EX Pokemon Proxy Card incl. N's Version & Shiny",
    "Rotom & Fan Rotom Pokemon Proxy Card": "Rotom Pokemon Proxy Card incl. Fan Form",
    "Togepi & Togepi Cleffa Igglybuff GX": "Togepi Pokemon Proxy Card incl. Cleffa & Igglybuff Tag Team GX"
  };
  const TAILS = [
    'Custom Holographic Fan Art Card, Handmade Full Art TCG',
    'Custom Holographic Fan Art Card, Handmade TCG',
    'Custom Holographic Fan Art Card, Handmade',
    'Custom Handmade Fan Art Card',
    'Handmade Fan Art Card',
    'Handmade Fan Art'];
  const words = s => s.replace(/[–&,]/g, ' ').split(/\s+/).filter(Boolean).length;

  function parseItem(s) {
    let t = s.trim().split(/\s+/); const it = { pre: [], suf: [], shiny: false, raw: s.trim() };
    while (t.length) {
      if (t[0] === 'Shiny') { it.shiny = true; t.shift(); continue; }
      if (t[0] === 'Team' && t[1] === "Rocket's") { it.pre.push("Team Rocket's"); t.splice(0, 2); continue; }
      if (/'s$/.test(t[0])) { it.pre.push(t.shift()); continue; }
      if (REG.includes(t[0]) || FORMP.includes(t[0])) { if (t.length > 1 || REG.includes(t[0])) { it.pre.push(t.shift()); continue; } }
      break;
    }
    while (t.length && SUF.includes(t[t.length - 1])) it.suf.unshift(t.pop());
    it.base = t.join(' ');
    return it;
  }
  function desc(p) { if (REG.includes(p)) return p + ' Form'; if (FORMP.includes(p)) return p + ' Form'; return p + ' Version'; }

  window.__TD = function (title) {
    const m = title.match(/^(.*?) Pokemon Proxy Card(?: (incl\. .*?))?(?: – (.*))?$/);
    if (!m) return { nt: null, why: 'no parse' };
    const headOld = (m[1] + ' Pokemon Proxy Card' + (m[2] ? ' ' + m[2] : ''));
    let head = OV[headOld] || null;
    if (!head) {
      let parts = m[1].split(/, | & | and /);
      let inc = m[2] ? m[2].replace(/^incl\. /, '').split(/, | & | and /) : [];
      const items = [...parts, ...inc].map(parseItem);
      // fill empty bases
      for (let i = 0; i < items.length; i++) if (!items[i].base) {
        const prev = items.slice(0, i).reverse().find(x => x.base), next = items.slice(i + 1).find(x => x.base);
        items[i].base = (items[i].suf.length && prev) ? prev.base : (next || prev || {}).base || '';
      }
      const bases = []; for (const it of items) if (it.base && !bases.includes(it.base)) bases.push(it.base);
      if (!bases.length) return { nt: null, why: 'no base' };
      const shiny = items.some(x => x.shiny && x.base) || items.some(x => x.raw === 'Shiny');
      const leads = [], incl = [];
      for (const b of bases) {
        const its = items.filter(x => x.base === b);
        const suf = SUF.filter(s => its.some(x => x.suf.includes(s)));
        const plain = its.filter(x => !x.pre.length);
        let leadPre = '';
        const pres = []; for (const x of its) for (const p of x.pre) if (!pres.includes(p)) pres.push(p);
        const allSame = its.every(x => x.pre.join(' ') === its[0].pre.join(' '));
        if (!plain.length) { if (allSame) { leadPre = its[0].pre.join(' '); } else { leadPre = its[0].pre.join(' '); } }
        for (const p of pres) if (!leadPre.split(' ').includes(p) && leadPre !== p) incl.push(desc(p));
        leads.push({ name: (leadPre ? leadPre + ' ' : '') + b, suf });
      }
      const ampInIncl = incl.length + (shiny ? 1 : 0) > 1;
      let leadStr;
      if (leads.length === 1) {
        const s = leads[0].suf; leadStr = leads[0].name + (s.length ? ' ' + (s.length > 1 ? (ampInIncl ? s.join(', ') : s.slice(0, -1).join(', ') + ' & ' + s[s.length - 1]) : s[0]) : '');
      } else {
        const ns = leads.map(l => l.name + (l.suf.length ? ' ' + l.suf.join(', ') : ''));
        leadStr = ns.length > 1 ? ns.slice(0, -1).join(', ') + ' & ' + ns[ns.length - 1] : ns[0];
      }
      let incl2 = incl;
      for (const kind of [' Form', ' Version']) { const k = incl2.filter(x => x.endsWith(kind)); if (k.length > 1) { const merged = k.map(x => x.slice(0, -kind.length)).join(' & ') + kind + 's'; incl2 = [merged, ...incl2.filter(x => !x.endsWith(kind))]; } }
      const ex = [...incl2, ...(shiny ? ['Shiny'] : [])];
      const leadHasAmp = leadStr.includes('&');
      let inclStr = '';
      if (ex.length) inclStr = ' incl. ' + (ex.length > 1 ? (leadHasAmp ? ex.join(', ') : ex.slice(0, -1).join(', ') + ' & ' + ex[ex.length - 1]) : ex[0]);
      head = leadStr + ' Pokemon Proxy Card' + inclStr;
    }
    if ((head.match(/&/g) || []).length > 1) return { nt: null, why: 'too many &: ' + head };
    for (const tl of TAILS) { const nt = head + ' – ' + tl; if (words(nt) <= 15 && nt.length <= 140) return { nt, why: '' }; }
    return { nt: null, why: 'too long: ' + head };
  };
})();
