/* Accessible-name probe for the category focus mode controls.
 *
 * Paste the whole file into the DevTools console on the local app (Cmd+Option+J),
 * with a SYSTEM RECORD OPEN IN EDIT MODE and Preferences visited at least once.
 * It prints a table; paste the output back.
 *
 * Why a probe rather than reading the source: this project has now had three
 * wrong counts from reading markup — a name can be present and WRONG, a
 * `<label>` four lines above a control may name nothing, and an attribute on
 * the next line is easy to miss. The only honest answer is to compute the
 * accessible name of each control from the live DOM. See CLAUDE.md,
 * "A name can be wrong without being missing".
 *
 * Nothing here changes anything: it reads attributes and prints.
 */
(function () {
  const t = (s) => (s || '').replace(/\s+/g, ' ').trim();

  // The five steps a screen reader walks, in order, stopping at the first hit.
  function accName(el) {
    const lb = el.getAttribute('aria-labelledby');
    if (lb) {
      const s = lb.split(/\s+/)
        .map((id) => { const n = document.getElementById(id);
                       return n ? t(n.innerText || n.textContent) : ''; })
        .filter(Boolean).join(' ');
      if (s) return s;
    }
    if (t(el.getAttribute('aria-label'))) return t(el.getAttribute('aria-label'));
    if (el.id) {
      const l = document.querySelector('label[for="' + CSS.escape(el.id) + '"]');
      if (l && t(l.innerText)) return t(l.innerText);
    }
    const wrap = el.closest('label');
    if (wrap && t(wrap.innerText)) return t(wrap.innerText);
    if (t(el.getAttribute('title'))) return t(el.getAttribute('title'));
    if (el.tagName === 'BUTTON' && t(el.innerText)) return t(el.innerText);
    return '';
  }

  const SEL = [
    'button', 'input', 'select', 'textarea', 'a[href]',
    '[role="button"]', '[role="combobox"]', '[role="checkbox"]',
    '[role="group"]', '[role="img"]', '[tabindex]',
  ].join(',');

  function probe(where, root) {
    if (!root) return [{ where, control: '(container not on screen)', name: '', ok: '' }];
    return Array.from(root.querySelectorAll(SEL)).map((el) => {
      const name = accName(el);
      return {
        where,
        control: el.tagName.toLowerCase()
                 + (el.getAttribute('role') ? '[' + el.getAttribute('role') + ']'
                                            : (el.type ? '[' + el.type + ']' : '')),
        name: name || '*** NONE ***',
        focusable: el.tabIndex >= 0 && !el.disabled,
      };
    });
  }

  const rows = [];

  // 1. The focus bar. Expect: the picker named "Focus on a category:" and the
  //    checkbox named "Show tasks".
  rows.push(...probe('focus bar', document.querySelector('.focus-bar')));

  // 2. The chip group in whichever edit view is open. Expect a role="group"
  //    named "Focus Categories", a "Remove <category>" per chip, and a combo
  //    named "Add a focus category".
  const pick = document.querySelector('.cat-pick');
  rows.push({ where: 'chip group',
              control: 'div[' + (pick ? pick.getAttribute('role') : 'not open') + ']',
              name: pick ? (accName(pick) || '*** NONE ***') : '(no record in edit mode)',
              focusable: false });
  rows.push(...probe('chip group', pick));

  // 3. The Preferences editor. Only present while that screen is open.
  // `.pref-group` is what the editor actually renders. The first version of
  // this probe guessed `section, .pref-section, .card` and reported
  // "(container not on screen)" on a screen where the editor was plainly
  // visible — a probe can be wrong in the same direction as a sweep, and a
  // selector that matches nothing reads exactly like a surface with nothing
  // on it. Found by reading the component rather than guessing a second time.
  const prefEditor = Array.from(document.querySelectorAll('.pref-group'))
    .find((s) => /Focus Categories/i.test(s.textContent || ''));
  rows.push(...probe('Preferences', prefEditor));

  console.table(rows);

  const bad = rows.filter((r) => r.name === '*** NONE ***');
  console.log(bad.length
    ? '\u274c ' + bad.length + ' control(s) with no accessible name'
    : '\u2713 every control probed has an accessible name');

  // 4. The live region, which is the one thing a name check cannot see. It has
  //    to EXIST before its content changes, so a region rendered alongside its
  //    first message announces nothing.
  const regions = Array.from(
    document.querySelectorAll('[aria-live],[role="status"],[role="alert"]'))
    .map((n) => ({ cls: n.className || '(none)',
                   role: n.getAttribute('role') || '',
                   live: n.getAttribute('aria-live') || '' }));
  console.log('live regions present right now:', regions);
  console.log('.focus-note should NOT be among them \u2014 it is plain text, and '
              + 'the announcement goes through the app\u2019s one live region.');

  return rows.length + ' controls probed';
})();
