// Category focus mode: who is in a category, and where the boxes go.
//
// Same reason as the other suites here — there is no browser in the
// assistant's sandbox, so a layout that reached into the DOM would be a
// layout nobody could check until Ben clicked on it. `protoFocusMembers`
// and `protoFocusLayout` take plain records and return plain objects, which
// is the only reason this file can exist.
//
// The property it was written for, after a blank page in a scenario:
//
//   **The member set must be a subset of what is drawn.** Hiding a system
//   in a scenario does not hide the flows that touch it, so with "Show
//   hidden items" off a visible tagged flow can name a system the browser
//   never received. The first version added that id to `sysIds` anyway;
//   `protoFocusLayout` then filtered its edges against `sysIds` while
//   keying `layer`, `preds` and `succs` off the systems it actually had,
//   and `succs[id].push(...)` threw on undefined. React unmounted the tree
//   and the screen went white — from unchecking a checkbox.
//
// Two places had to change and the suite checks both, because either one
// alone leaves the other free to reintroduce it.
const fs = require('fs');
const src = fs.readFileSync('static/index.html', 'utf8');

const start = src.indexOf('function protoFocusMembers(');
const end = src.indexOf('// ===== SVG Diagram =====');
if (start < 0 || end < 0) {
  console.log('could not find the focus layout'); process.exit(2);
}
// `focusCatList` is a `const` arrow declared above this slice, and a `const`
// does not escape an eval — so it has to be hoisted onto the global object
// by hand or `protoFocusMembers` dies with a ReferenceError that has nothing
// to do with what is being tested. Read out of the source rather than
// retyped, so a change to how a record's categories are shaped reaches here.
const catList = /const focusCatList = ([\s\S]*?);\n/.exec(src);
if (!catList) { console.log('could not find focusCatList'); process.exit(2); }
eval('globalThis.focusCatList = ' + catList[1] + ';');
eval(src.slice(start, end));

// Read rather than hardcoded, so the test cannot keep passing after somebody
// changes the box size the layout is spaced around.
const dims = /const DIAGRAM_NODE_W = (\d+), DIAGRAM_NODE_H = (\d+)/.exec(src);
if (!dims) { console.log('could not find the node size'); process.exit(2); }
const NODE_W = Number(dims[1]), NODE_H = Number(dims[2]);

let pass = 0, fail = 0;
const ck = (what, ok) => {
  if (ok) { pass++; console.log('  ok   ' + what); }
  else { fail++; console.log('  FAIL ' + what); }
};
const section = (t) => console.log('\n' + t);

const sys = (id, cats, y) => ({
  system_id: id, name: id, x_pos: 100, y_pos: y === undefined ? 100 : y,
  focus_categories: cats || [],
});
const flow = (id, from, to, cats) => ({
  flow_id: id, source_system_id: from, destination_system_id: to,
  focus_categories: cats || [],
});
const CAT = { category_name: 'Graduation' };
const OTHER = { category_name: 'Assessment' };

// ---------------------------------------------------------------------
section('Membership');

{
  const systems = [sys('A', ['Graduation']), sys('B'), sys('C')];
  const flows = [];
  const m = protoFocusMembers(CAT, flows, systems);
  ck('a tagged system is a member', m.sysIds.has('A'));
  ck('an untagged system is not', !m.sysIds.has('B') && !m.sysIds.has('C'));
}

{
  // A system is in the category when a tagged flow lands in it, even with no
  // tag of its own — a store a tagged pipeline feeds is part of that
  // pipeline whether or not anybody remembered to tag it.
  const systems = [sys('A'), sys('B')];
  const flows = [flow('F1', 'A', 'B', ['Graduation'])];
  const m = protoFocusMembers(CAT, flows, systems);
  ck('a tagged flow is a member', m.flowIds.has('F1'));
  ck('both its endpoints are pulled in',
     m.sysIds.has('A') && m.sysIds.has('B'));
}

{
  const systems = [sys('A', ['Graduation'])];
  const m = protoFocusMembers(OTHER, [], systems);
  ck('another category pulls in nothing', m.sysIds.size === 0);
  ck('no category at all pulls in nothing',
     protoFocusMembers(null, [], systems).sysIds.size === 0);
}

{
  // A record can carry several categories at once.
  const systems = [sys('A', ['Assessment', 'Graduation'])];
  ck('a record in two categories is in both',
     protoFocusMembers(CAT, [], systems).sysIds.has('A')
     && protoFocusMembers(OTHER, [], systems).sysIds.has('A'));
}

// ---------------------------------------------------------------------
section('A hidden endpoint — the blank page');

{
  // B is hidden in the scenario, so it never reached the browser. F1 is
  // tagged and visible and still names it.
  const systems = [sys('A'), sys('C', ['Graduation'])];
  const flows = [flow('F1', 'A', 'B', ['Graduation'])];
  const m = protoFocusMembers(CAT, flows, systems);
  ck('a missing endpoint is NOT a member', !m.sysIds.has('B'));
  ck('every member has a record behind it',
     Array.from(m.sysIds).every(id => systems.some(s => s.system_id === id)));
  ck('a flow that cannot be drawn is not counted', !m.flowIds.has('F1'));

  // The crash, reproduced through the real call site's arguments.
  let threw = null;
  try { protoFocusLayout(m.sysIds, m.flowIds, systems, flows, NODE_W, NODE_H); }
  catch (e) { threw = e; }
  ck('laying that out does not throw', threw === null);
}

{
  // The same hazard reaching the layout directly, in case a future caller
  // builds the set some other way. The layout must not depend on its caller
  // having been careful.
  const systems = [sys('A'), sys('C')];
  const flows = [flow('F1', 'A', 'B'), flow('F2', 'A', 'C')];
  const sysIds = new Set(['A', 'B', 'C']);   // B does not exist
  const flowIds = new Set(['F1', 'F2']);
  let threw = null;
  let plan = null;
  try { plan = protoFocusLayout(sysIds, flowIds, systems, flows, NODE_W, NODE_H); }
  catch (e) { threw = e; }
  ck('the layout tolerates a member with no record', threw === null);
  ck('and positions only the records it has',
     plan && Object.keys(plan.pos).sort().join(',') === 'A,C');
  ck('and does not route the undrawable edge',
     plan && !Object.prototype.hasOwnProperty.call(plan.routes, 'F1'));
  ck('while still routing the good one',
     plan && Object.prototype.hasOwnProperty.call(plan.routes, 'F2'));
}

// ---------------------------------------------------------------------
section('Layering');

{
  // A -> B -> C is three columns, in order, one per layer.
  const systems = [sys('A'), sys('B'), sys('C')];
  const flows = [flow('F1', 'A', 'B', ['Graduation']),
                 flow('F2', 'B', 'C', ['Graduation'])];
  const m = protoFocusMembers(CAT, flows, systems);
  const p = protoFocusLayout(m.sysIds, m.flowIds, systems, flows,
                             NODE_W, NODE_H).pos;
  ck('a chain runs left to right', p.A.x < p.B.x && p.B.x < p.C.x);
  ck('each step is one column',
     p.B.x - p.A.x === p.C.x - p.B.x && p.B.x - p.A.x > NODE_W);
  ck('a chain sits on one row', p.A.y === p.B.y && p.B.y === p.C.y);
}

{
  // Two sources into one destination: both sources share a column, and the
  // destination is in the next one.
  const systems = [sys('A', [], 100), sys('B', [], 300), sys('D')];
  const flows = [flow('F1', 'A', 'D', ['Graduation']),
                 flow('F2', 'B', 'D', ['Graduation'])];
  const m = protoFocusMembers(CAT, flows, systems);
  const p = protoFocusLayout(m.sysIds, m.flowIds, systems, flows,
                             NODE_W, NODE_H).pos;
  ck('two sources share a column', p.A.x === p.B.x);
  ck('the destination is one column on', p.D.x > p.A.x);
  ck('the two sources are on different rows', p.A.y !== p.B.y);
  ck('they keep the order they had on screen', p.A.y < p.B.y);
}

{
  // A cycle must not hang the longest-path pass, and must not throw. The
  // positions it produces are not a promise — the pass bails out after one
  // sweep per node — but the picture has to appear.
  const systems = [sys('A'), sys('B')];
  const flows = [flow('F1', 'A', 'B', ['Graduation']),
                 flow('F2', 'B', 'A', ['Graduation'])];
  const m = protoFocusMembers(CAT, flows, systems);
  let plan = null, threw = null;
  try { plan = protoFocusLayout(m.sysIds, m.flowIds, systems, flows,
                                NODE_W, NODE_H); }
  catch (e) { threw = e; }
  ck('a cycle does not throw', threw === null);
  ck('and both boxes still get a position',
     plan && plan.pos.A && plan.pos.B);
  // Reported rather than silent. A loop has no honest left-to-right order,
  // and a picture that asserts one with nothing saying so is worse than one
  // that says the order is approximate.
  ck('and the loop is reported', plan && plan.cyclic === true);
}

{
  // The flag has to be able to be false, or it says nothing. A chain and a
  // category with no flows at all both settle.
  const systems = [sys('A'), sys('B')];
  const flows = [flow('F1', 'A', 'B', ['Graduation'])];
  const m = protoFocusMembers(CAT, flows, systems);
  ck('a chain is not reported as a loop',
     protoFocusLayout(m.sysIds, m.flowIds, systems, flows,
                      NODE_W, NODE_H).cyclic === false);
  ck('a category with no flows is not reported as a loop',
     protoFocusLayout(new Set(['A']), new Set(), systems, [],
                      NODE_W, NODE_H).cyclic === false);
}

{
  // A flow from a system to itself is not an edge. Left in, it would push
  // the system one layer past itself on every pass.
  const systems = [sys('A')];
  const flows = [flow('F1', 'A', 'A', ['Graduation'])];
  const m = protoFocusMembers(CAT, flows, systems);
  const plan = protoFocusLayout(m.sysIds, m.flowIds, systems, flows,
                                NODE_W, NODE_H);
  ck('a self-referencing flow is not laid out as an edge',
     plan.pos.A && plan.pos.A.x === protoFocusLayout(
       new Set(['A']), new Set(), systems, [], NODE_W, NODE_H).pos.A.x);
}

// ---------------------------------------------------------------------
section('Crossing reduction');

{
  /* The case Ben named: two sources, two sinks, wired across. Starting from
     the on-screen order the arrows cross; the median sweeps should settle
     on an order where they do not. Written as "the destinations end up in
     the same vertical order as the sources they come from", which is what
     "no crossing" means for a two-by-two. */
  const systems = [sys('S1', [], 100), sys('S2', [], 300),
                   sys('D1', [], 100), sys('D2', [], 300)];
  // S1 -> D2 and S2 -> D1: as placed, these cross.
  const flows = [flow('F1', 'S1', 'D2', ['Graduation']),
                 flow('F2', 'S2', 'D1', ['Graduation'])];
  const m = protoFocusMembers(CAT, flows, systems);
  const p = protoFocusLayout(m.sysIds, m.flowIds, systems, flows,
                             NODE_W, NODE_H).pos;
  const srcAbove = p.S1.y < p.S2.y;
  const dstMatches = srcAbove ? (p.D2.y < p.D1.y) : (p.D1.y < p.D2.y);
  ck('the sweeps uncross a crossed pair', dstMatches);
}

// ---------------------------------------------------------------------
section('Nothing to lay out');

{
  ck('an empty category yields no positions',
     Object.keys(protoFocusLayout(new Set(), new Set(), [], [],
                                  NODE_W, NODE_H).pos).length === 0);
  const systems = [sys('A')];
  ck('a member set naming nothing real yields no positions',
     Object.keys(protoFocusLayout(new Set(['Z']), new Set(), systems, [],
                                  NODE_W, NODE_H).pos).length === 0);
}

// ---------------------------------------------------------------------
section('The call sites');

{
  /* A correct function nobody calls is a shape of bug this project keeps
     finding, and the two fixes above are each undoable on their own. So:
     the membership builder must gate endpoints on what is present, and the
     layout must filter its edges on the ids it is laying out rather than on
     the caller's set. Greps, because neither is observable from the return
     value once the other one is right. */
  const body = src.slice(start, end);
  ck('membership gates endpoints on the records present',
     /present\.has\(f\.source_system_id\)/.test(body));
  ck('the layout filters edges on its own id set',
     /idSet\.has\(f\.source_system_id\)[\s\S]{0,60}idSet\.has\(f\.destination_system_id\)/
       .test(body));
  ck('and no longer filters them on the caller\u2019s set',
     !/sysIds\.has\(f\.source_system_id\)/.test(body));

  /* The export strips faded records so a file does not carry a ghost of the
     whole architecture behind one pipeline. It used to find them by reading
     back `opacity === '0.06'`, which agreed with the fade only as long as
     nobody changed the number — and changing it would have left every faded
     record in the exported file with nothing reporting it. The value is a
     constant now and the records carry a class. Checked over the whole file,
     since the two live far apart. */
  ck('the fade value is a named constant',
     /const FOCUS_DIM_OPACITY = [0-9.]+;/.test(src));
  ck('the export selects faded records by class',
     /querySelectorAll\('\.focus-dim'\)/.test(src));
  ck('and no longer by reading the opacity back',
     !/getAttribute\('opacity'\) === '0\.06'/.test(src));
  ck('every render site applies the constant, not a literal',
     (src.match(/__dim \? FOCUS_DIM_OPACITY|taskDim \? FOCUS_DIM_OPACITY/g) || [])
       .length === 3);
  ck('and marks those records with the class',
     (src.match(/' focus-dim'/g) || []).length === 3);
}

console.log('\n  ' + pass + ' passed, ' + fail + ' failed');
process.exit(fail ? 1 : 0);
