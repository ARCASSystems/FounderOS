"""Self-contained review page served by the local workspace."""
HTML = r'''<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Review work · FounderOS</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#f5f6f8;color:#14263c;font:16px/1.5 "Google Sans Flex",Inter,system-ui,sans-serif}
header,nav,.controls{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
header{background:white;border-bottom:1px solid #dce1e7;padding:15px 3vw;justify-content:space-between}
header a{color:#364559;font-weight:600;text-decoration:none}
main{display:grid;grid-template-columns:minmax(0,1fr) minmax(300px,340px);gap:22px;padding:22px 3vw;max-width:1800px;margin:auto}
section,aside{min-width:0}
aside{background:white;padding:22px;border:1px solid #dce1e7;border-radius:16px;align-self:start}
h1{font-size:22px;line-height:1.24;margin:6px 0 14px;letter-spacing:-.5px}
h1,p,small,article{overflow-wrap:anywhere}
p,article{white-space:pre-wrap}
small{color:#56647a;font-size:14px}
nav{justify-content:space-between;margin:0 0 12px}
button,.open,input,textarea{font:inherit;color:inherit;border:1px solid #cbd3df;border-radius:9px;background:white;padding:9px 12px}
button,.open{font-size:14px;font-weight:600;cursor:pointer;min-height:42px;text-decoration:none}
button:hover,.open:hover{background:#edf1fa}
button:disabled{opacity:.48;cursor:default}
#approve{background:#155e50;color:white;border-color:#155e50}
#approve:hover{background:#114a41}
input{width:70px}
textarea{resize:vertical;width:100%;margin:7px 0 12px}
#canvas{overflow:auto;height:calc(100dvh - 168px);min-height:340px;background:#e2e7ed;border-radius:12px;display:flex}
img,iframe,video,audio{margin:auto;width:100%;flex:none;border:none}
video,iframe{height:100%;background:white}
article{max-width:680px;margin:auto;background:white;padding:clamp(18px,4vw,48px);border-radius:12px}
#last{font-size:14px;color:#79430d;background:#fff4de;padding:12px;border-radius:8px}
#status{color:#154c43;font-weight:600}
#error{color:#9b2736}
:empty:is(#last,#error,#status,#context,#copy){display:none}
[hidden]{display:none!important}
@media(max-width:790px){
 main{grid-template-columns:1fr;gap:14px;padding:14px}
 aside{padding:16px}
 #canvas{height:54dvh}
 header{padding:12px 14px}
}
</style>
<header><a id="back" href="/">← Queue</a><strong>Review work</strong><small id="version"></small></header>
<main>
<section>
<nav><div id="pages" class="controls" hidden>
<button id="prev" aria-label="Previous page">‹</button>
<label>Page <input type="number" min="1" value="1" id="page"></label>
<span id="total"></span>
<button id="next" aria-label="Next page">›</button>
<button id="zoom" aria-label="Toggle zoom">Zoom</button>
</div><a id="open" class="open" target="_blank" rel="noopener" hidden>Open original ↗</a></nav>
<div id="canvas"></div>
</section>
<aside>
<small id="name"></small>
<h1 id="title">Loading review…</h1>
<p id="status" role="status"></p>
<p id="context"></p>
<p id="copy"></p>
<p id="last"></p>
<div id="form" hidden>
<label for="note">Feedback</label>
<textarea id="note" rows="4" maxlength="2000" placeholder="What should change?"></textarea>
<div class="controls"><button id="changes">Request changes</button><button id="approve">Approve</button></div>
<p><small>Approval marks this version ready. Publishing is a separate action.</small></p>
</div>
<p id="error" role="alert"></p>
<button id="reload" onclick="location.reload()">Reload review</button>
</aside>
</main>
<script>
const $ = id => document.getElementById(id);
const query = new URLSearchParams(location.search);
const item = query.get("id");
const scope = query.get("scope") || "";
const api = "/api/review?" + new URLSearchParams({id:item,scope});
let record, file, medium, busy = false;

function error(message) {
  $("error").textContent = message;
  $("reload").hidden = false;
}
function displayPage(page) {
  const number = Math.min(record.pages || 100000, Math.max(1, Math.floor(page) || 1));
  $("page").value = number;
  $("prev").disabled = number <= 1;
  $("next").disabled = number === (record.pages || 100000);
  query.set("page", number);
  history.replaceState(null, "", "?" + query);
  $("canvas").scrollTop = 0;
  $("canvas").scrollLeft = 0;
  if (record.pages) $("approve").disabled = $("changes").disabled = true;
  medium.src = record.pages ? file + "&page=" + number : file + "#page=" + number;
  $("open").href = file + "#page=" + number;
}
function preview() {
  const pdf = record.mime === "application/pdf";
  const kind = record.mime.split("/")[0];
  const tag = pdf ? (record.pages ? "img" : "iframe") :
    ({image:"img", video:"video", audio:"audio", text:"article"})[kind];
  medium = document.createElement(tag);
  medium.title = record.title;
  medium.alt = record.title;
  medium.controls = true;
  const ready = () => {
    if (!busy) $("approve").disabled = $("changes").disabled = false;
  };
  if (tag !== "article") {
    $("approve").disabled = $("changes").disabled = true;
    medium.onload = medium.onloadedmetadata = ready;
  }
  medium.onerror = () => {
    $("form").hidden = true;
    error("Preview unavailable. Check the original and reload.");
  };
  $("canvas").append(medium);
  $("open").hidden = false;
  $("open").href = file;
  if (kind === "video" || kind === "audio") {
    $("note").maxLength = 1960;
    $("note").placeholder = "Pause at a moment. Describe the cut, speech or sound you checked.";
  }
  if (pdf) {
    $("pages").hidden = false;
    $("total").textContent = record.pages ? "of " + record.pages : "for feedback";
    $("prev").onclick = () => displayPage(Number($("page").value) - 1);
    $("next").onclick = () => displayPage(Number($("page").value) + 1);
    $("page").onchange = () => displayPage(Number($("page").value));
    $("zoom").hidden = !record.pages;
    $("zoom").onclick = () => {
      medium.style.width = medium.style.width === "165%" ? "100%" : "165%";
    };
    displayPage(Number(query.get("page")));
  } else if (tag === "article") {
    medium.textContent = record.text;
  } else {
    medium.src = file;
  }
}
async function load() {
  $("reload").hidden = true;
  const response = await fetch(api);
  record = await response.json();
  if (!response.ok) {
    $("title").textContent = "Review unavailable";
    return error(record.message);
  }
  file = "/api/review/file?" + new URLSearchParams({id:item,scope,revision:record.revision});
  $("name").textContent = record.name;
  $("title").textContent = record.title;
  $("version").textContent = "Version " + record.revision.slice(0,8);
  $("context").textContent = typeof record.context === "string" ? record.context : "";
  const destination = record.context?.destination;
  $("copy").textContent = [destination && "For " + destination + " · Review only", record.draft]
    .filter(Boolean).join("\n\n");
  $("status").textContent = query.has("continued") ? "Previous decision saved" : "";
  const last = record.last;
  if (last) {
    const where = last.page ? " · Page " + last.page : "";
    $("last").textContent = (last.action === "changes" ? "Changes requested" : "Approved")
      + where + " · " + last.revision.slice(0,8) + "\n" + last.note;
  }
  const decided = last && last.revision === record.revision;
  $("form").hidden = Boolean(decided);
  $("reload").hidden = !decided;
  preview();
}
async function submit(action) {
  if (busy) return;
  let note = $("note").value.trim();
  if (action === "changes" && !note) {
    $("note").focus();
    return error("Describe the change you need.");
  }
  if (!note && /^(video|audio)\//.test(record.mime)) {
    $("note").focus();
    return error("Describe a moment you watched or heard. The play time will be saved.");
  }
  if (note && /^(video|audio)\//.test(record.mime)) {
    note = "[" + medium.currentTime.toFixed(2) + "s] " + note;
  }
  busy = true;
  $("changes").disabled = $("approve").disabled = true;
  try {
    const data = {id:item, scope, action, note, sequence:record.sequence, revision:record.revision,
                  page:$("pages").hidden ? null : Number($("page").value)};
    const response = await fetch("/api/review", {method:"POST",
      headers:{"Content-Type":"application/json"}, body:JSON.stringify(data)});
    const result = await response.json();
    if (!response.ok) return error(result.message);
    if (result.next) {
      location.replace("?" + new URLSearchParams({scope,id:result.next,continued:"1"}));
    } else {
      location.reload();
    }
  } catch {
    error("Connection interrupted. Reload to check the saved decision.");
  } finally {
    busy = false;
    $("changes").disabled = $("approve").disabled = false;
  }
}
$("approve").onclick = () => submit("approve");
$("changes").onclick = () => submit("changes");
load().catch(() => error("Could not load this item. Check the connection."));
</script>
</html>'''
