# Usage: ye file server.py ke bagal wale folder me rakho (jaha common-nav.js bhi hai), phir chalao:
#   python apply_all_changes.py
# Ye sab changes khud kar deta hai (pehle .bak backup banata hai):
#   1) server.py  -> har section (english/gk/math/reasoning) ke HTML me /language.js khud inject hota hai
#   2) language.js -> naya: language sirf ek baar puchhta hai, upar bar nahi, Hindi me English flash nahi
#   3) common-nav.js -> top header hata diya
# Dobara chalane par koi nuksan nahi (safe to re-run).
from pathlib import Path
import shutil, sys

here = Path(__file__).resolve().parent

def backup(path):
    bak = path.with_name(path.name + ".bak")
    if path.exists() and not bak.exists():
        shutil.copy2(path, bak)

# ---------- 1) server.py ----------
server = here / "server.py"
if not server.exists():
    sys.exit("server.py nahi mila. Is file ko server.py wale folder me rakho.")
src = server.read_text(encoding="utf-8")
backup(server)

METHOD = '''    def serve_html_with_scripts(self):
        """Subject HTML pages me language chooser script inject karta hai."""
        if not self.static_root or self.static_root == ROOT:
            return False
        file_path = Path(self.translate_path(self.path))
        if file_path.suffix.lower() not in (".html", ".htm") or not file_path.is_file():
            return False
        html = file_path.read_text(encoding="utf-8", errors="replace")
        tags = "".join(
            '<script src="%s"></script>\\n' % src_url
            for src_url in ("/language.js",)
            if src_url not in html
        )
        if tags:
            index = html.lower().rfind("</body>")
            html = html + tags if index == -1 else html[:index] + tags + html[index:]
        body = html.encode("utf-8")
        try:
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except ConnectionError:
            pass
        return True

    def do_GET(self):'''

if "serve_html_with_scripts" in src:
    # purana patch laga hai: bas injection list me se common-nav hata do
    src = src.replace('for src_url in ("/common-nav.js", "/language.js")', 'for src_url in ("/language.js",)')
    print("server.py: pehle se patched, injection update kiya.")
else:
    if src.count("    def do_GET(self):") != 1:
        sys.exit("server.py me 'def do_GET' exactly ek baar nahi mila.")
    old_call = "        self.select_static_root()\n        super().do_GET()\n"
    if src.count(old_call) != 1:
        sys.exit("server.py me select_static_root()/super().do_GET() wali jagah nahi mili.")
    src = src.replace("    def do_GET(self):", METHOD, 1)
    src = src.replace(old_call,
        "        self.select_static_root()\n        if self.serve_html_with_scripts():\n            return\n        super().do_GET()\n", 1)
    print("server.py: patched.")
server.write_text(src, encoding="utf-8")

# ---------- 2) language.js ----------
LANGUAGE_JS = r'''
(() => {
  const section = location.pathname.split("/").filter(Boolean)[0] || "home";
  if (section === "home") return;

  const labels = { english: "English", gk: "G.K.", math: "Math", reasoning: "Reasoning" };
  const storageKey = `study-app-language:${section}`;
  const readLanguage = () => { try { return localStorage.getItem(storageKey); } catch { return null; } };
  const writeLanguage = (language) => { try { localStorage.setItem(storageKey, language); } catch {} };

  // Top header (study-app-switcher) hata do, agar kisi page me ab bhi aa raha ho.
  document.querySelectorAll('nav[aria-label="Study apps"]').forEach((n) => n.remove());
  if (document.body.style.paddingTop === "50px") document.body.style.paddingTop = "";

  const style = document.createElement("style");
  style.textContent = `
    #study-language-shade{position:fixed;inset:0;z-index:10010;display:grid;place-items:center;padding:20px;background:#050b12d9;font:16px/1.5 system-ui,sans-serif}
    #study-language-dialog{width:min(440px,100%);padding:26px;border:1px solid #55e6d2;border-radius:16px;background:#101a27;color:#edf4f7;box-shadow:0 20px 70px #0009}
    #study-language-dialog h2{margin:0 0 8px;font-size:24px}#study-language-dialog p{color:#a9bac9}
    #study-language-dialog .choices{display:flex;gap:10px;margin-top:20px}
    #study-language-dialog button{flex:1;padding:12px;font:inherit;font-weight:700;cursor:pointer;border:1px solid #526276;border-radius:7px;background:#1b2939;color:inherit}
    #study-language-dialog button:hover{background:#176b61;border-color:#55e6d2}
    .goog-te-banner-frame,.goog-te-banner-frame.skiptranslate,iframe.skiptranslate{display:none!important}
    body{top:0!important}
    [data-tr-wait]{visibility:hidden!important}
  `;
  document.head.append(style);

  // ---- Flash fix: naya English text Hindi hone tak chhupa rahe ----
  let observer = null, waiting = new Map(), clearTimer = null;
  const isUi = (el) => el.closest && el.closest("#study-language-shade,#google_translate_element,.skiptranslate");
  const clearWaits = () => { waiting.forEach((t, el) => { clearTimeout(t); el.removeAttribute("data-tr-wait"); }); waiting.clear(); };
  const startGuard = () => {
    if (observer) return;
    observer = new MutationObserver((records) => {
      let googleChanged = false;
      for (const r of records) {
        const el = r.type === "characterData" ? r.target.parentElement : r.target;
        if (!el || el.nodeType !== 1 || isUi(el)) continue;
        const byGoogle = el.tagName === "FONT" || el.closest("font") ||
          [...r.addedNodes].some((n) => n.nodeType === 1 && n.tagName === "FONT");
        if (byGoogle) { googleChanged = true; continue; }
        const added = r.type === "characterData" ? r.target.data : [...r.addedNodes].map((n) => n.textContent || "").join(" ");
        if (!/[A-Za-z]{3,}/.test(added)) continue;            // timer/numbers ko mat chhupao
        if (el === document.body || el === document.documentElement) continue;
        el.setAttribute("data-tr-wait", "1");
        clearTimeout(waiting.get(el));
        waiting.set(el, setTimeout(() => { el.removeAttribute("data-tr-wait"); waiting.delete(el); }, 1500)); // safety
      }
      if (googleChanged) {                                     // translate ho gaya -> thodi der baad dikhao
        clearTimeout(clearTimer);
        clearTimer = setTimeout(clearWaits, 120);
      }
    });
    observer.observe(document.body, { childList: true, characterData: true, subtree: true });
  };
  const stopGuard = () => { if (observer) observer.disconnect(); observer = null; clearWaits(); };

  const applyHindi = () => {
    document.documentElement.lang = "hi";
    startGuard();
    const select = document.querySelector(".goog-te-combo");
    if (select) {
      select.value = "hi";
      select.dispatchEvent(new Event("change", { bubbles: true }));
      return;
    }
    if (!window.googleTranslateElementInit) {
      window.googleTranslateElementInit = () => {
        if (!window.google?.translate?.TranslateElement) return;
        new google.translate.TranslateElement({ pageLanguage: "en", includedLanguages: "hi", autoDisplay: false }, "google_translate_element");
        setTimeout(applyHindi, 350);
      };
      const mount = document.createElement("div");
      mount.id = "google_translate_element";
      mount.hidden = true;
      document.body.append(mount);
      const script = document.createElement("script");
      script.src = "https://translate.google.com/translate_a/element.js?cb=googleTranslateElementInit";
      script.async = true;
      document.head.append(script);
    }
  };

  const choose = (language) => {
    writeLanguage(language);
    document.getElementById("study-language-shade")?.remove();
    if (language === "hi") applyHindi();
    else {
      stopGuard();
      document.documentElement.lang = "en";
      document.cookie = "googtrans=/en/en;path=/";
      location.reload();
    }
  };

  const selected = readLanguage();
  if (selected === "hi") applyHindi();

  // Language sirf ek baar puchho. Dobara chahiye to URL me ?lang=choose lagao.
  const forceAsk = new URLSearchParams(location.search).get("lang") === "choose";
  if (!selected || forceAsk) {
    const shade = document.createElement("div");
    shade.id = "study-language-shade";
    shade.className = "notranslate";
    shade.setAttribute("translate", "no");
    shade.innerHTML = `<section id="study-language-dialog" role="dialog" aria-modal="true" aria-labelledby="study-language-title"><h2 id="study-language-title">${labels[section] || "Study app"} — भाषा चुनें</h2><p>Is section ko kis language mein padhna chahenge?</p><div class="choices"><button type="button" data-lang="en">English</button><button type="button" data-lang="hi">हिन्दी</button></div></section>`;
    shade.addEventListener("click", (event) => {
      const button = event.target.closest("button[data-lang]");
      if (button) choose(button.dataset.lang);
    });
    document.body.append(shade);
  }
})();
'''

lj = here / "language.js"
backup(lj)
lj.write_text(LANGUAGE_JS.lstrip("\n"), encoding="utf-8")
print("language.js: naya likh diya.")

# ---------- 3) common-nav.js (header hatao) ----------
cn = here / "common-nav.js"
backup(cn)
cn.write_text("// Top header hata diya gaya hai. Ye file ab kuch nahi karti.\n", encoding="utf-8")
print("common-nav.js: header hata diya.")

print()
print("Ho gaya! Ab server restart karo:  python server.py")
print("Phir browser me Ctrl+F5 dabao.")
