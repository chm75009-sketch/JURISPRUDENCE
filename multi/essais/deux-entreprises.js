const { chromium } = require('playwright');
const B = 'http://127.0.0.1:8788';
(async () => {
  const b = await chromium.launch(); const c = await b.newContext({ viewport: { width: 390, height: 844 } }); const p = await c.newPage(); p.setDefaultTimeout(60000);
  await p.goto(B + '/entrer.html'); await p.fill('#c-email', 'k@essai.fr'); await p.fill('#c-mot', 'motdepasse-cabinet'); await p.click('#c-ok');
  await p.waitForSelector('#e-choix:not([hidden])'); await p.click('#choix-liste button:nth-child(2)');
  await p.waitForURL(u => !/entrer/.test(u.toString())); await p.waitForTimeout(7000);
  console.log('ESSAI SARL, registre ->', String(await p.evaluate(() => localStorage.getItem('registre-personnel'))).slice(0, 40));
  await p.evaluate(() => { const F = JSON.parse(localStorage.getItem('flotte-conducteurs') || '{}'); F['dupont-jean'] = { recue: { id: 'mj0abc-0123456789ab', le: '2026-12-15' } }; localStorage.setItem('flotte-conducteurs', JSON.stringify(F)); });
  await p.goto(B + '/salaries.html?g=non&s=dupont-jean'); await p.waitForTimeout(2500);
  await p.locator(':visible', { hasText: /^Sa fiche/ }).last().click(); await p.waitForTimeout(1000);
  await p.click('.fp-valider'); await p.waitForTimeout(800);
  console.log('validation ->', await p.textContent('.fp-ok'));
  // l'autre entreprise ne voit pas ESSAI SARL
  await p.goto(B + '/entrer.html'); await p.fill('#c-email', 'k@essai.fr'); await p.fill('#c-mot', 'motdepasse-cabinet'); await p.click('#c-ok');
  await p.waitForSelector('#e-choix:not([hidden])'); await p.click('#choix-liste button:nth-child(1)');
  await p.waitForURL(u => !/entrer/.test(u.toString())); await p.waitForTimeout(7000);
  console.log('AUTRE SAS, registre ->', await p.evaluate(() => localStorage.getItem('registre-personnel')), '| fiches ->', await p.evaluate(() => localStorage.getItem('flotte-conducteurs')));
  await b.close();
})().catch(e => { console.log('ECHEC', e.message.split('\n')[0]); process.exit(1); });
