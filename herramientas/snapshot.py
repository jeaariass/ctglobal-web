#!/usr/bin/env python3
"""Copia estatica del sitio: descarga las paginas y copia solo los recursos que usan,
tomados de la descarga del hosting (o del sitio en vivo si alli no estan).
uso: snapshot.py <carpeta_public_html> <destino>"""
import sys, re, os, shutil, urllib.request, urllib.parse, html, posixpath
SRC, OUT = sys.argv[1], sys.argv[2]
HOST = "https://ctglobal.com.co"
PAGES = {"/": "index.html", "/quienes-somos/": "quienes-somos/index.html"}
OKEXT = ("css","js","png","jpg","jpeg","gif","svg","webp","avif","ico","woff","woff2","ttf","eot","otf","mp4","webm","pdf","json","map")
seen, missing, fetched = set(), [], []
def get(u):
    r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (site snapshot)"})
    return urllib.request.urlopen(r, timeout=40).read()
def save(p, b):
    d = os.path.join(OUT, p.lstrip("/")); os.makedirs(os.path.dirname(d), exist_ok=True)
    open(d, "wb").write(b)
def asset(path):
    path = posixpath.normpath(urllib.parse.unquote(path.split("?")[0].split("#")[0]))
    if path in seen or path.rsplit(".",1)[-1].lower() not in OKEXT or ".." in path: return
    seen.add(path)
    f = os.path.join(SRC, path.lstrip("/"))
    if os.path.isfile(f): b = open(f, "rb").read()
    else:
        try: b = get(HOST + urllib.parse.quote(path)); fetched.append(path)
        except Exception as e: missing.append((path, str(e))); return
    if path.endswith(".css"):
        t = b.decode("utf-8", "replace")
        for u in re.findall(r"url\(\s*['\"]?([^'\")]+)", t) + re.findall(r"@import\s+['\"]([^'\"]+)", t):
            if u.startswith("data:"): continue
            if u.startswith(HOST): asset(u[len(HOST):])
            elif not re.match(r"(https?:)?//", u): asset(posixpath.join(posixpath.dirname(path), u) if not u.startswith("/") else u)
        b = t.replace(HOST + "/", "/").replace("http://fonts.googleapis.com", "https://fonts.googleapis.com").encode()
    save(path, b)
MAILTO = """<script>
document.querySelectorAll('form.wpcf7-form').forEach(function (f) {
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    if (!f.reportValidity()) return;
    var v = function (n) { var c = f.querySelector('[name="' + n + '"]'); return c ? c.value : ''; };
    location.href = 'mailto:contactenos@ctglobal.com.co?subject=' + encodeURIComponent(v('your-subject') || 'Contacto desde la web') +
      '&body=' + encodeURIComponent(v('your-message') + '\\n\\n' + v('your-name') + '\\n' + v('your-email'));
  });
});
</script>"""
def clean(t, dest):
    """Quita lo que solo funciona con WordPress detras: API, reCAPTCHA, tienda, boletin."""
    t = re.sub(r"<link[^>]*(?:api\.w\.org|oembed|EditURI|shortlink|wp-json|pingback)[^>]*>\s*", "", t)
    t = re.sub(r"<meta[^>]*name=[\"']generator[\"'][^>]*>\s*", "", t)
    dead = r"recaptcha|contact-form-7|mailchimp-for-wp|sourcebuster|order-attribution|add-to-cart|single-product|woocommerce\.min\.js|wc-order|wc-single|woocommerce-js|speculationrules|wp-emoji"
    t = re.sub(r"<script[^>]*(?:%s)[^>]*>.*?</script>\s*" % dead, "", t, flags=re.S)
    t = re.sub(r"<script type=\"module\">.*?</script>\s*", lambda m: "" if "emoji" in m.group() else m.group(), t, flags=re.S)
    t = re.sub(r"<link[^>]*envolve/style\.min\.css[^>]*>\s*", "", t)  # ya da 404 en el sitio original
    t = re.sub(r"<form id=\"mc4wp.*?</form>", "", t, flags=re.S)
    if dest == "index.html": t = re.sub(r"<form action=\"/#wpcf7.*?</form>", "", t, flags=re.S)
    else:
        t = re.sub(r"(<form [^>]*wpcf7-form[^>]*?) novalidate=\"novalidate\"", r"\1", t)
        t = re.sub(r"<input type=\"hidden\" name=\"_wpcf7[^>]*>\s*", "", t)
        t = re.sub(r"(<(?:input|textarea)[^>]*aria-required=\"true\")", r"\1 required", t)
        t = t.replace("</body>", MAILTO + "\n</body>")
    return t
def page(p, dest):
    t = clean(get(HOST + p).decode("utf-8", "replace"), dest)
    t = t.replace("https:\\/\\/ctglobal.com.co", "").replace("http://ctglobal.com.co", HOST)
    t = re.sub(r"(?<!:)//ctglobal\.com\.co/", "/", t)
    for u in re.findall(r"https://ctglobal\.com\.co(/[^\s\"'<>)\\,]*)", t): asset(html.unescape(u))
    for u in re.findall(r"[\"'(](/wp-(?:content|includes)/[^\s\"'<>)\\,]*)", t): asset(html.unescape(u))
    open("/tmp/work/raw_" + dest.replace("/", "_"), "w").write(t)
    t = t.replace(HOST + "/", "/")
    save("/" + dest, t.encode())
for p, d in PAGES.items(): page(p, d)
# Elementor carga estos trozos desde JavaScript, no aparecen en el HTML.
J = "/wp-content/plugins/elementor/assets/js"
for f in sorted(os.listdir(SRC + J)):
    if f.endswith(".bundle.min.js"): asset(J + "/" + f)
save("/404.html", ('<!DOCTYPE html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Pagina no encontrada | CTGlobal</title><body style="font-family:sans-serif;text-align:center;padding:15vh 1rem"><h1>No encontramos esa página</h1><p><a href="/">Ir al inicio de CTGlobal</a></p></body></html>').encode())
print("recursos", len(seen), "| del vivo", fetched, "| faltan", missing)
