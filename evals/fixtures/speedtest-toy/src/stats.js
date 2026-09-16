// bare-bones math on the sample list from probe.js. nothing fancy, just
// the numbers you'd want in a table.

function mean(nums) {
  return nums.reduce((a, b) => a + b, 0) / nums.length;
}

function median(nums) {
  const sorted = [...nums].sort((a, b) => a - b);
  const mid = Math.floor(sorted.length / 2);
  if (sorted.length % 2 === 0) {
    return (sorted[mid - 1] + sorted[mid]) / 2;
  }
  return sorted[mid];
}

// linear-interpolation-free p95 - just picks the nearest-rank sample.
// fine for the small attempt counts this fixture uses, would be sloppy
// at real scale.
function p95(nums) {
  const sorted = [...nums].sort((a, b) => a - b);
  const idx = Math.min(sorted.length - 1, Math.ceil(0.95 * sorted.length) - 1);
  return sorted[idx];
}

// jitter here is just "average absolute difference between consecutive
// samples", which is a common enough approximation but not the only
// definition out there.
function jitter(nums) {
  if (nums.length < 2) return 0;
  let total = 0;
  for (let i = 1; i < nums.length; i++) {
    total += Math.abs(nums[i] - nums[i - 1]);
  }
  return total / (nums.length - 1);
}

function throughputMbps(samples) {
  const totalBytes = samples.reduce((sum, s) => sum + s.bytes, 0);
  const totalMs = samples.reduce((sum, s) => sum + s.ms, 0);
  if (totalMs === 0) return 0;
  const totalSeconds = totalMs / 1000;
  const totalBits = totalBytes * 8;
  return totalBits / totalSeconds / 1_000_000;
}

function summarize(samples) {
  const latencies = samples.map((s) => s.ms);
  return {
    mean: mean(latencies),
    median: median(latencies),
    p95: p95(latencies),
    jitter: jitter(latencies),
    throughputMbps: throughputMbps(samples),
    samples: latencies.length,
  };
}

module.exports = { mean, median, p95, jitter, throughputMbps, summarize };
