// Runs site/app/model.js on the cases tests/test_parity.py writes, and prints the
// results as JSON. Usage: node tests/js/parity_runner.mjs cases.json
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { prepare, rank } from "../../site/app/model.js";

const { data_dir: dir, cases } = JSON.parse(readFileSync(process.argv[2], "utf8"));
const read = (p) => JSON.parse(readFileSync(join(dir, p), "utf8"));
const messages = read("messages.json");
const cache = new Map();
function region(r) {
  if (!cache.has(r)) {
    const index = read(`${r}/stage_index.json`);
    cache.set(r, { index, enemies: read(`${r}/enemies.json`), units: read(`${r}/units.json`), families: new Map() });
  }
  return cache.get(r);
}
const out = cases.map((c) => {
  const R = region(c.region);
  const fam = c.stage_id.split("-")[0];
  if (!R.families.has(fam)) R.families.set(fam, read(`${c.region}/stages/${fam}.json`));
  const stage = R.families.get(fam).profiles.find((p) => p.stage_id === c.stage_id);
  const header = { region: R.index.region, game_version: R.index.game_version, inputs: R.index.inputs, weights: c.weights };
  return rank(prepare(stage, R.enemies, R.units, messages), c.owned, c.settings, c.weights, header);
});
process.stdout.write(JSON.stringify(out));
