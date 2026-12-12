// 標準入力の JavaScript を ES5 に変換して標準出力へ (TypeScript 6 の transpileModule を使う)
const ts = require(process.env.TS_PATH || "/opt/npm-tools/node_modules/typescript");
let src = ""; process.stdin.on("data", d => src += d).on("end", () => {
  const r = ts.transpileModule(src, { reportDiagnostics: true, compilerOptions: {
    target: ts.ScriptTarget.ES5, lib: ["dom", "es2015"], downlevelIteration: true,
    removeComments: true, ignoreDeprecations: "6.0" } });
  if (r.diagnostics && r.diagnostics.length) r.diagnostics.forEach(d => console.error(ts.flattenDiagnosticMessageText(d.messageText, "\n")));
  process.stdout.write(r.outputText);
});
