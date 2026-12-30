const test = require('node:test');
const assert = require('node:assert/strict');
const sweep = require('../site/assets/stereo-ambiguity.js');
test('stereo scanline preserves ambiguous minima until an asymmetric feature enters the window', () => {
  for (let r=5;r<=42;r++) for (const mark of [false,true]) {
    const rows=sweep(r,mark);
    assert.equal(rows.length,37);
    assert.deepEqual(rows.filter(v=>v.cost===0).map(v=>v.disparity),
      !mark || r<10 ? [88,100,112] : r<22 ? [100,112] : [100]);
  }
});
