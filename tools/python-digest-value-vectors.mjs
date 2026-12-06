import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";
import { pathToFileURL } from "node:url";

export const caseCount = 1269;
const sourceVectorsSha256 = "6aa9156c4177b2238cdb55278e765eea14af9460afb0f174a67bbeaca980fb2e";
export const vectorsSha256 = "06649c9d953978e99cf7d8093b2a8c89f6c49a2f0613c8a62a2feb6b254de366";
export const observationsSha256 = "7b1525c980b61ca4b168f9573d89eb28779263c613e79ee5e74c5c4b84919de5";
export const vectorsPath = "packages/portable-core/fixtures/digest-value-vectors.json";
export const observationsPath = "packages/portable-core/fixtures/digest-value-observations.json";
export const sha256 = bytes => createHash("sha256").update(bytes).digest("hex");
const root = new URL("../", import.meta.url);

export function projectVectors(bytes) {
  assert.equal(sha256(bytes), sourceVectorsSha256, "fixed source vectors");
  const source = JSON.parse(bytes);
  assert.equal(source.format, "morivyx.digest-observation-vectors/1");
  assert.equal(source.count, caseCount);
  assert.equal(source.cases.filter(row => row.legacyCaseId).length, 32);
  assert.ok(source.cases.every(row => row.function === "digestValue"));
  const cases = source.cases.map(({ id, args }) => ({ id, args }));
  const vectors = { format: "morivyx.digest-value-vectors/1", count: caseCount, cases };
  validateVectors(vectors);
  return Buffer.from(JSON.stringify(vectors, null, 2) + "\n");
}

export function validateVectors(vectors) {
  assert.deepEqual(Object.keys(vectors).sort(), ["cases", "count", "format"]);
  assert.equal(vectors.format, "morivyx.digest-value-vectors/1");
  assert.equal(vectors.count, caseCount);
  assert.equal(vectors.cases.length, caseCount);
  const ids = new Set();
  for (const row of vectors.cases) {
    assert.deepEqual(Object.keys(row).sort(), ["args", "id"]);
    assert.ok(typeof row.id === "string" && !ids.has(row.id) && Array.isArray(row.args));
    ids.add(row.id);
  }
}

export async function readFixtures() {
  const [vectorsBytes, observationsBytes] = await Promise.all(
    [vectorsPath, observationsPath].map(path => readFile(new URL(path, root))),
  );
  assert.equal(sha256(vectorsBytes), vectorsSha256, "fixed product vectors");
  assert.equal(sha256(observationsBytes), observationsSha256, "fixed Node observations");
  const vectors = JSON.parse(vectorsBytes), original = JSON.parse(observationsBytes);
  validateVectors(vectors);
  assert.equal(original.format, "morivyx.function-direct-observations/1");
  assert.equal(original.runtime, "node");
  assert.equal(original.count, caseCount);
  assert.deepEqual(original.observations.map(row => row.id), vectors.cases.map(row => row.id));
  assert.ok(original.observations.every(row => row.function === "digestValue"));
  return { vectors, original, vectorsBytes, observationsBytes };
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  const [mode, path] = process.argv.slice(2);
  if (mode === "--project" && process.argv.length === 4) {
    process.stdout.write(projectVectors(await readFile(path)));
  } else if (mode === "--check" && process.argv.length === 3) {
    const { vectorsBytes, original } = await readFixtures();
    console.log(JSON.stringify({ cases: original.count, vectorsSha256: sha256(vectorsBytes), observationsSha256 }));
  } else {
    throw new Error("Expected --project <source> or --check");
  }
}
