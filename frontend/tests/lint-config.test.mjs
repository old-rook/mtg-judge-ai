import assert from "node:assert/strict";
import test from "node:test";
import { ESLint } from "eslint";

test("lint configuration checks Next.js, accessibility, React, TypeScript, and imports", async () => {
  const eslint = new ESLint();
  const [component] = await eslint.lintText(
    `import { useState } from "react";
export default function Sample({ ok }: { ok: boolean }) {
  if (ok) useState(0);
  const unused = 1;
  return <div><img src="/x.png" />{[1, 2].map(n => <span>{n}</span>)}</div>;
}`,
    { filePath: "app/lint-probe.tsx" },
  );
  const rules = new Set(component.messages.map((message) => message.ruleId));
  for (const rule of [
    "@next/next/no-img-element",
    "jsx-a11y-x/alt-text",
    "react-x/no-missing-key",
    "react-hooks/rules-of-hooks",
    "@typescript-eslint/no-unused-vars",
  ]) {
    assert.ok(rules.has(rule), `Expected ${rule}`);
  }

  const [config] = await eslint.lintText("export default {};", {
    filePath: "lint-probe.mjs",
  });
  assert.ok(
    config.messages.some(
      (message) => message.ruleId === "import-x/no-anonymous-default-export",
    ),
  );
});

test("accessibility plugin supports component globs with patched minimatch", async () => {
  const eslint = new ESLint({
    overrideConfig: {
      rules: {
        "jsx-a11y-x/label-has-associated-control": [
          "error",
          { labelComponents: ["Custom*"], controlComponents: ["Input*"], depth: 3 },
        ],
      },
    },
  });

  for (const [jsx, shouldFail] of [
    ["<CustomLabel>Name<InputField /></CustomLabel>", false],
    ["<CustomLabel>Name</CustomLabel>", true],
  ]) {
    const [result] = await eslint.lintText(
      `export default function Sample() { return ${jsx}; }`,
      { filePath: "app/lint-probe.tsx" },
    );
    assert.equal(
      result.messages.some(
        (message) => message.ruleId === "jsx-a11y-x/label-has-associated-control",
      ),
      shouldFail,
    );
  }
});
