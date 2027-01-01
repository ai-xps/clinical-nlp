// In-memory DOM stand-in for the embedded reader script. No browser or storage.
"use strict";
const assert = require("node:assert/strict");
const elements = new Map();
class Element {
  constructor() { this.value = ""; this.children = []; }
  set id(key) { elements.set(key, this); }
  get valueAsNumber() { return this.value === "" ? NaN : Number(this.value); }
  append(...nodes) { this.children.push(...nodes); }
  add(node) { this.append(node); }
  replaceChildren() { this.children = []; }
  focus() {}
}
const document = {
  getElementById(id) {
    if (!elements.has(id)) elements.set(id, new Element());
    return elements.get(id);
  },
  createElement: () => new Element()
};
class Option {}
const window = {};
document.getElementById("exercise").textContent = "__READER_DATA__";
/* READER_SCRIPT */
assert.equal(get("jump").children.length, 40);
assert.equal(get("submit").disabled, true);
assert.equal(cut("📝pain", 1, 5), "pain");
get("start").value = "0";
get("end").value = "1";
get("finish").onclick();
assert.equal(current().done, false);
for (const field of fields) get(field).value = data.choices[field][0];
get("add").onclick();
assert.equal(current().labels.length, 1);
get("finish").onclick();
assert.equal(index, 1);
get("previous").onclick();
get("labels").children[0].children[1].onclick();
assert.equal(current().done, false);
assert.equal(current().labels.length, 0);
for (let i=0; i<40; i++) get("finish").onclick();
assert.equal(get("submit").disabled, false);
const draft = {reader: "A", pack: data.pack, responses};
assert.equal(validDraft(draft), true);
assert.equal(validDraft({...draft, reader: "B"}), false);
responses[0].labels.push({start: 0, end: 1, note: "not a label"});
assert.equal(validDraft(draft), false);
