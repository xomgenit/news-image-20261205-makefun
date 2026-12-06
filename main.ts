// main.ts - program/v1 entry point for news-image-20261205.
//
// The grader runs this file with cwd=/, so the committed entry.png is
// resolved relative to THIS file (import.meta.url), never process.cwd().
// The image is copied as a fresh 0644 file (the repo checkout may be
// read-only) into MAKEFUN_OUTPUT_DIR (or /output), after validating the
// PNG header, dimensions and byte size. Any failure exits non-zero.

import { readFileSync, writeFileSync, chmodSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1024 * 1024; // 1 MiB gate
const EXPECT_W = 1024;
const EXPECT_H = 1024;

function fail(message: string): never {
  console.error(`main.ts: ${message}`);
  process.exit(1);
}

function checkPng(buf: Buffer, label: string): void {
  // PNG signature: 89 50 4E 47 0D 0A 1A 0A
  const sig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (buf.length < 33) fail(`${label}: too small to be a PNG (${buf.length} bytes)`);
  for (let i = 0; i < sig.length; i++) {
    if (buf[i] !== sig[i]) fail(`${label}: bad PNG signature at byte ${i}`);
  }
  // IHDR must be the first chunk: length(4) + "IHDR" + width(4) + height(4)
  const ihdr = buf.toString("ascii", 12, 16);
  if (ihdr !== "IHDR") fail(`${label}: first chunk is "${ihdr}", expected IHDR`);
  const width = buf.readUInt32BE(16);
  const height = buf.readUInt32BE(20);
  if (width !== EXPECT_W || height !== EXPECT_H) {
    fail(`${label}: dimensions ${width}x${height}, expected ${EXPECT_W}x${EXPECT_H}`);
  }
  if (buf.length > MAX_BYTES) {
    fail(`${label}: ${buf.length} bytes exceeds the ${MAX_BYTES}-byte gate`);
  }
}

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const source = join(here, "entry.png");

  let data: Buffer;
  try {
    data = readFileSync(source);
  } catch (err) {
    fail(`cannot read committed entry.png at ${source}: ${(err as Error).message}`);
  }
  checkPng(data, "entry.png");

  const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
  try {
    mkdirSync(outDir, { recursive: true });
  } catch (err) {
    fail(`cannot create output directory ${outDir}: ${(err as Error).message}`);
  }

  const dest = join(outDir, "entry.png");
  try {
    // Fresh file with mode 0644 - do not copyFileSync the (possibly
    // read-only) repo file mode across.
    writeFileSync(dest, data, { mode: 0o644 });
    chmodSync(dest, 0o644);
  } catch (err) {
    fail(`cannot write ${dest}: ${(err as Error).message}`);
  }

  // Verify what landed on disk, byte for byte.
  const written = readFileSync(dest);
  checkPng(written, "output entry.png");
  if (!written.equals(data)) fail("output entry.png differs from committed entry.png");

  console.log(`entry.png -> ${dest} (${written.length} bytes, ${EXPECT_W}x${EXPECT_H})`);
}

main();
