// local fake "internet" - an in-process http server that serves random
// fixture payloads with a fake network delay baked in. this is the thing
// probe.js hits over and over to pretend it's testing real bandwidth.

const http = require("http");
const fs = require("fs");
const path = require("path");

const FIXTURES_DIR = path.join(__dirname, "..", "fixtures");

function listFixtures() {
  return fs
    .readdirSync(FIXTURES_DIR)
    .filter((f) => f.endsWith(".bin"))
    .map((f) => path.join(FIXTURES_DIR, f));
}

// picks a random fixture file so payload size varies a bit even for the
// same target, like a real link would jitter.
function pickRandomFixture(files) {
  const idx = Math.floor(Math.random() * files.length);
  return files[idx];
}

// starts a server for one "target". every target gets its own port and its
// own baseline delay, so slower targets feel slower.
function startServer(target, onReady) {
  const files = listFixtures();

  const server = http.createServer((req, res) => {
    const file = pickRandomFixture(files);
    const buf = fs.readFileSync(file);

    // artificial delay to fake network latency for this target. jitter is
    // added on top so repeated attempts don't all come back identical.
    const jitter = Math.floor(Math.random() * target.delayMs * 0.5);
    const wait = target.delayMs + jitter;

    setTimeout(() => {
      res.writeHead(200, {
        "Content-Type": "application/octet-stream",
        "Content-Length": buf.length,
      });
      res.end(buf);
    }, wait);
  });

  server.listen(0, "127.0.0.1", () => {
    const port = server.address().port;
    onReady(server, port);
  });

  // no error handler wired up here on purpose - if the server throws mid
  // request, the process just crashes rather than shutting down cleanly.
  // known gap, see README.

  return server;
}

module.exports = { startServer, listFixtures };
