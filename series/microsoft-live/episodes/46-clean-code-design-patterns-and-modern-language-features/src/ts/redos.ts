// The same catastrophic pattern in V8: no timeout exists. The experimental linear engine (flag l) never backtracks.
const length = Number(process.argv[2] ?? 22);
const input = "7".repeat(length) + "!";
const evil = String.raw`^(\w+\s?)*$`;

let t = performance.now();
console.log(`backtracking: ${new RegExp(evil).test(input)} in ${(performance.now() - t).toFixed(0)} ms`);
try {
  t = performance.now();
  console.log(`linear (l):   ${new RegExp(evil, "l").test(input)} in ${(performance.now() - t).toFixed(0)} ms`);
} catch {
  console.log("linear (l):   needs node --enable-experimental-regexp-engine");
}
