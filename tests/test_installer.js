const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");
const JSZip = require("../docs/jszip.min.js");

const docs = path.resolve(__dirname, "../docs");
const app = fs.readFileSync(path.join(docs, "app.js"), "utf8");
const channel = {
  team_id: "12345678-1234-1234-1234-123456789abc",
  channel_id: "19:approved-channel@thread.tacv2",
  channel_name: "Approved standard channel",
  channel_email: "approved@example.test",
};
channel.link = "https://teams.microsoft.com/l/channel/"
  + encodeURIComponent(channel.channel_id) + "/"
  + encodeURIComponent(channel.channel_name) + "?groupId=" + channel.team_id;

function installer() {
  const elements = new Map();
  const downloads = [];
  const requests = [];
  let downloadedBlob;
  const element = (id) => {
    if (!elements.has(id)) {
      elements.set(id, {
        value: "", classList: { add() {}, remove() {} },
        listeners: {},
        addEventListener(event, callback) { this.listeners[event] = callback; },
        focus() {},
      });
    }
    return elements.get(id);
  };
  const context = {
    JSZip, Blob, module: { exports: {} },
    document: {
      getElementById: element,
      addEventListener(event, callback) { callback(); },
      createElement() {
        return { click() { downloads.push({ name: this.download, blob: downloadedBlob }); } };
      },
      body: { appendChild() {}, removeChild() {} },
    },
    URL: {
      createObjectURL(blob) { downloadedBlob = blob; return "blob:test"; },
      revokeObjectURL() {},
    },
    setTimeout() {},
    async fetch(file, options) {
      requests.push({ file, options });
      return {
        ok: true,
        async blob() {
          return fs.readFileSync(path.join(docs, file));
        },
      };
    },
  };
  vm.runInNewContext(app, context);
  element("link").value = channel.link;
  element("channelEmail").value = channel.channel_email;
  return { element, downloads, requests, api: context.module.exports };
}

for (const kind of ["member", "manager"]) {
  test(`${kind} installer changes only its channel config in the actual download`, async () => {
    const ui = installer();
    const slug = kind === "member" ? "cowork-dashboard-member" : "cowork-dashboard-team-dashboard";
    const config = slug + (kind === "member" ? "/config/team_channel.json" : "/config/team_config.json");
    const button = ui.element(kind === "member" ? "downloadBtn" : "downloadMgrBtn");
    await button.listeners.click();
    assert.equal(ui.downloads.length, 1);
    assert.equal(ui.downloads[0].name, slug + ".zip");
    assert.equal(button.disabled, false);
    assert.equal(ui.requests.length, 1);
    assert.equal(ui.requests[0].file, "downloads/" + slug + ".zip");
    const original = await JSZip.loadAsync(fs.readFileSync(path.join(docs, "downloads", slug + ".zip")));
    const baked = await JSZip.loadAsync(await ui.downloads[0].blob.arrayBuffer());
    const files = (zip) => Object.keys(zip.files).filter((name) => !zip.files[name].dir).sort();
    assert.deepEqual(files(baked), files(original));
    for (const name of files(original)) {
      const before = await original.file(name).async("nodebuffer");
      const after = await baked.file(name).async("nodebuffer");
      if (name !== config) {
        assert.deepEqual(after, before, name);
        continue;
      }
      const expected = JSON.parse(before);
      for (const key of ["channel_link", "team_id", "channel_id", "channel_name", "channel_email"]) {
        if (key in expected) expected[key] = key === "channel_link" ? channel.link : channel[key];
      }
      assert.deepEqual(JSON.parse(after), expected);
    }
  });
}

test("invalid channel details prevent fetching or downloading a package", async () => {
  const ui = installer();
  ui.element("channelEmail").value = "not an email";
  await ui.element("downloadBtn").listeners.click();
  assert.equal(ui.requests.length, 0);
  assert.equal(ui.downloads.length, 0);
  assert.match(ui.element("dlStatus").textContent, /valid Teams channel email/);
  assert.equal(ui.api.parseTeamsChannelLink("javascript:alert(1)").ok, false);
});
