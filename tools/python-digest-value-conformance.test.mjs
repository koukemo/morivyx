import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { copyFile, mkdir, mkdtemp, readdir, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { isAbsolute, join, resolve } from "node:path";
import test from "node:test";
import { fileURLToPath, pathToFileURL } from "node:url";
import { caseCount, readFixtures, vectorsPath } from "./python-digest-value-vectors.mjs";

const root = fileURLToPath(new URL("../", import.meta.url));
const driver = "tools/python-digest-value-driver.py";
const helpers = "tools/python-core-helper-driver.py";
const packagePath = "packages/portable-core";
const privateModules = new Set(["evidence_archive.py", "evidence_restore.py", "proposal_acceptance.py", "proposal_review.py"]);
const pythonCall = { module: "canonical", symbol: "digest_value" };
const outputLimit = 16 * 1024 * 1024;

function runPython(executable, args, cwd, env) {
  const result = spawnSync(executable, ["-B", ...args], {
    cwd, env, encoding: "utf8", timeout: 60_000, maxBuffer: outputLimit,
  });
  assert.equal(result.error, undefined);
  assert.equal(result.status, 0, result.stderr);
  assert.equal(result.stderr, "");
  return result.stdout;
}

function pythonVersion(executable) {
  const script = "import json,sys; print(json.dumps([sys.executable,'.'.join(map(str,sys.version_info[:3]))]))";
  const [path, version] = JSON.parse(runPython(executable, ["-c", script], root, process.env));
  assert.ok(isAbsolute(path));
  assert.match(version, /^3\.(14|15)\.[0-9]+$/u, "registered Python version");
  return { path, version };
}

function isolatedEnvironment() {
  const env = { PATH: "", LANG: "C.UTF-8", PYTHONPATH: "", PYTHONHOME: "" };
  if (process.platform === "win32" && process.env.SystemRoot) env.SystemRoot = process.env.SystemRoot;
  return env;
}

function capture(python, cwd = root, env = isolatedEnvironment()) {
  const bytes = runPython(python.path, [resolve(cwd, driver), "--capture"], cwd, env);
  const observed = JSON.parse(bytes);
  assert.equal(observed.version, python.version, "reported Python version");
  return observed;
}

export function compareObservations(original, actual) {
  assert.equal(actual.format, "morivyx.function-direct-observations/1");
  assert.equal(actual.runtime, "python");
  assert.equal(actual.count, caseCount);
  assert.equal(actual.observations.length, caseCount, "every case must be executed");
  let returned = 0;
  for (const [index, observed] of actual.observations.entries()) {
    const expected = original.observations[index];
    const { pythonCall: executed, ...common } = observed;
    assert.deepEqual(executed, pythonCall, expected.id + " entry point");
    assert.deepEqual(common, expected, expected.id + " complete observation");
    if (common.outcome.ok) returned++;
  }
  return { returned, threw: caseCount - returned };
}

async function captureInSeparateDirectory(python) {
  const directory = await mkdtemp(join(tmpdir(), "morivyx-digest-value-"));
  try {
    const modules = (await readdir(join(root, packagePath))).filter(
      name => name.endsWith(".py") && !name.startsWith("test_") && !privateModules.has(name),
    );
    assert.equal(modules.length, 47);
    await mkdir(join(directory, packagePath, "fixtures"), { recursive: true });
    await mkdir(join(directory, "tools"));
    for (const path of [...modules.map(name => join(packagePath, name)), driver, helpers, vectorsPath]) {
      await copyFile(join(root, path), join(directory, path));
    }
    const env = isolatedEnvironment();
    const probe = "import shutil; assert shutil.which('node') is None and shutil.which('git') is None";
    runPython(python.path, ["-c", probe], directory, env);
    assert.deepEqual(await readdir(join(directory, packagePath, "fixtures")), ["digest-value-vectors.json"]);
    return capture(python, directory, env);
  } finally {
    await rm(directory, { recursive: true, force: true });
  }
}

async function check(command) {
  const { original } = await readFixtures();
  const python = pythonVersion(command);
  const observed = capture(python);
  const counts = compareObservations(original, observed);
  assert.deepEqual(await captureInSeparateDirectory(python), observed);
  return { python: python.version, cases: caseCount, ...counts, publicModules: 47 };
}

const direct = process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url;
if (direct && process.argv.length > 2) {
  const [option, path, action] = process.argv.slice(2);
  assert.ok(process.argv.length === 5 && option === "--python" && isAbsolute(path) && action === "--check",
    "Expected --python <absolute Python executable> --check");
  console.log(JSON.stringify(await check(path)));
} else {
  const command = process.env.MORIVYX_REFERENCE_PYTHON ?? "python3.15";

  test("both the regular and separate Python installations reproduce every observation", async () => {
    const result = await check(command);
    assert.deepEqual([result.cases, result.returned, result.threw, result.publicModules], [1269, 448, 821, 47]);
  });

  test("comparison rejects missing cases, altered observations and substituted entry points", async () => {
    const { original } = await readFixtures();
    const actual = capture(pythonVersion(command));
    const [first, ...rest] = actual.observations;
    assert.throws(() => compareObservations(original, { ...actual, observations: rest }), /every case must be executed/u);
    for (const [patch, expected] of [
      [{ argumentsAfter: undefined }, /complete observation/u],
      [{ filesystemAfter: [] }, /complete observation/u],
      [{ outcome: { ...first.outcome, value: undefined } }, /complete observation/u],
      [{ pythonCall: { module: "decision_markdown", symbol: "digest_value" } }, /entry point/u],
    ]) {
      assert.throws(() => compareObservations(original, { ...actual, observations: [{ ...first, ...patch }, ...rest] }), expected);
    }
  });
}
