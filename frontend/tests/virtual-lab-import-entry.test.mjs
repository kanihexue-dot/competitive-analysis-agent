import assert from "node:assert/strict";
import test from "node:test";

test("virtual-lab page exposes a source package import entry", async () => {
  const response = await fetch("http://127.0.0.1:3000/virtual-lab");

  assert.equal(response.status, 200);

  const html = await response.text();
  assert.match(html, /选择资料包文件/);
});
