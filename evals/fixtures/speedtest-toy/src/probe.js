// hits one target N times over plain http and records how long each
// attempt took plus how many bytes came back, so stats.js has raw numbers
// to chew on.

const http = require("http");
const { startServer } = require("./server");

// times a single GET request against the target's local server and
// resolves with { ms, bytes }. no timeout on the request itself - if the
// server hangs, this just hangs too. known gap, see README.
function timeOneRequest(port) {
  const start = Date.now();
  return new Promise((resolve, reject) => {
    const req = http.get({ host: "127.0.0.1", port, path: "/" }, (res) => {
      const chunks = [];
      res.on("data", (chunk) => chunks.push(chunk));
      res.on("end", () => {
        const ms = Date.now() - start;
        const bytes = chunks.reduce((sum, c) => sum + c.length, 0);
        resolve({ ms, bytes });
      });
    });
    req.on("error", reject);
  });
}

// runs `attempts` requests against `target`, one after another (no
// concurrency, no retry - if one attempt errors the whole probe for this
// target just throws and index.js has to deal with it).
async function probeTarget(target, attempts) {
  return new Promise((resolve, reject) => {
    const server = startServer(target, async (srv, port) => {
      const samples = [];
      try {
        for (let i = 0; i < attempts; i++) {
          const sample = await timeOneRequest(port);
          samples.push(sample);
        }
        srv.close();
        resolve(samples);
      } catch (err) {
        // server is left running here if a request fails - nothing calls
        // srv.close() on this path. known gap, see README.
        reject(err);
      }
    });
  });
}

module.exports = { probeTarget, timeOneRequest };
