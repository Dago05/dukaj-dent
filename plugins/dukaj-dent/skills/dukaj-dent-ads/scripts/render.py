"""Render ads from brand/ads.json as post (1080x1350) and story (1080x1920) PNGs."""
import glob, html, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent


def find_chrome():
    if os.environ.get("CHROME"):
        return os.environ["CHROME"]
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge"):
        if shutil.which(name):
            return shutil.which(name)
    patterns = [
        "C:/Program Files*/Google/Chrome/Application/chrome.exe",
        "C:/Program Files*/Microsoft/Edge/Application/msedge.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome"),
        "/opt/pw-browsers/chromium-*/chrome-linux*/chrome",
    ]
    for p in patterns:
        if glob.glob(p):
            return glob.glob(p)[0]
    sys.exit("Chrome was not found. Install it or set the CHROME variable to its path.")


def text(s):
    return html.escape(s).replace("\n", "<br>")


def headline(s, colour):  # *word* is printed in the accent colour
    return re.sub(r"\*(.+?)\*", rf'<span style="color:{colour}">\1</span>', text(s))


def build(c, ad, story, client, tmp):
    height = 1920 if story else 1350
    footer = 520 if story else 172
    top = 190 if story else 0
    shift = 250 if story else 0
    uri = lambda p: Path(p).resolve().as_uri()
    layers = ""
    panel = ad.get("layout") == "panel"  # any photo: text on a plain panel, photo below it
    if panel:
        edge = ad.get("edge", "fade")  # fade, navy, curve or card
        back = c["brand"] if edge == "navy" else ad.get("panel", f'radial-gradient(1100px 800px at 100% 0,{c["glow"]},{c["light"]} 75%)')
        ptop = {"fade": 370, "navy": 370, "curve": 430, "card": 440}[edge] + shift
        side, h, css = 0, height - footer - ptop, ""
        if edge in ("fade", "navy"):
            fade = "linear-gradient(to bottom,transparent 0,rgba(0,0,0,.18) 12%,rgba(0,0,0,.6) 28%,#000 46%)"
            if edge == "navy":
                fade = "linear-gradient(to bottom,transparent 0,rgba(0,0,0,.18) 12%,rgba(0,0,0,.6) 28%,#000 46%,#000 80%,transparent)"
            css = f"-webkit-mask-image:{fade};mask-image:{fade}"
        elif edge == "curve":
            css = "clip-path:ellipse(900px 1100px at 50% 1100px)"
        else:
            side, h, css = 48, h - 48, "border-radius:44px"
        layers += (f'<div style="position:absolute;inset:0;background:{back}"></div>'
                   f'<img src="{uri(client / ad["photo"])}" style="position:absolute;left:{side}px;top:{ptop}px;width:{1080 - 2 * side}px;'
                   f'height:{h}px;object-fit:cover;object-position:{ad.get("focus", "50% 50%")};{css}">')
    elif ad.get("photo"):
        src = client / ad["photo"]
        if story:  # continue the photo's top edge upwards
            im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
            ext = Path(tmp) / "ext.png"
            im.crop((0, 0, im.width, 12)).resize((im.width, 1), Image.BOX).resize((1080, 200)).save(ext)
            layers += f'<img src="{uri(ext)}" style="position:absolute;left:0;top:0;width:1080px;height:200px">'
        layers += f'<img src="{uri(src)}" style="position:absolute;left:0;top:{top}px;width:1080px;height:1350px;object-fit:cover">'
    ink = ad.get("ink", "#ffffff" if panel and ad.get("edge") == "navy" else c["ink"])
    x = ad.get("x", 64)
    if ad.get("layout") == "list":  # tips: headline and up to four numbered rows
        rows = "".join(f'<div class=l><b>{n}</b><span>{text(t)}</span></div>' for n, t in enumerate(ad["items"], 1))
        layers += (f'<div style="position:absolute;inset:0;background:radial-gradient(1100px 800px at 100% 0,{c["glow"]},{c["light"]} 75%)"></div>'
                   f'<div class=t style="left:64px;right:64px;top:{72 + shift - 40 * story}px"><h1 style="font-size:{ad.get("size", 104)}px">'
                   f'{headline(ad["headline"], c["highlight"])}</h1><div style="margin-top:44px">{rows}</div></div>')
    elif ad.get("review"):
        r = ad["review"]
        layers += f'<div style="position:absolute;inset:0;background:radial-gradient(1100px 800px at 100% 0,{c["glow"]},{c["light"]} 75%)"></div>'
        layers += (f'<div class=t style="left:64px;top:{64+shift-44*story}px;width:480px">'
                   f'<div style="font:600 250px/1 Head;letter-spacing:-8px">{text(r["score"])}</div>'
                   f'<div style="font-size:70px;letter-spacing:6px;margin-top:26px;color:{c["highlight"]}">★★★★★</div><p>{text(r["source"])}</p></div>'
                   f'<img src="{uri(client / r["portrait"])}" style="position:absolute;width:570px;right:16px;top:{40+shift-44*story}px">'
                   f'<div class=t style="left:64px;right:64px;top:{664+shift-44*story}px">'
                   f'<h1 style="font-size:62px;line-height:1.2;font-weight:500">{text(r["quote"])}</h1>'
                   f'<p style="font-size:36px">{text(r["author"])}</p></div>')
    else:
        layers += (f'<div class=t style="left:{x}px;right:40px;top:{72+shift}px;color:{ink}">'
                   f'<h1 style="font-size:{ad.get("size", 112)}px">{headline(ad["headline"], ad.get("highlight", c["highlight"]))}</h1>'
                   + (f'<p>{text(ad["sub"])}</p>' if ad.get("sub") else "")
                   + (f'<div class=b>{text(ad["button"])}</div>' if ad.get("button") else "") + '</div>')
        if ad.get("price"):
            layers += f'<div class=o style="bottom:{footer + 60}px"><small>{text(ad.get("price_label", ""))}</small>{text(ad["price"])}</div>'
        if ad.get("badge"):
            layers += (f'<div class=g style="bottom:{footer + 64}px"><b>{text(c["rating"])}</b>'
                       f'<div><i>★★★★★</i>{text(c["rating_source"])}</div></div>')
    # soft curved top edge on the footer
    layers += (f'<svg width=1080 height=70 viewBox="0 0 1080 70" preserveAspectRatio="none" style="position:absolute;left:0;bottom:{footer - 1}px">'
               f'<path d="M0 34C300 -18 700 84 1080 18V70H0Z" fill="{c["highlight"]}" opacity=".55"/>'
               f'<path d="M0 50C300 0 700 96 1080 36V70H0Z" fill="{c["brand"]}"/></svg>')
    return f'''<!DOCTYPE html><meta charset="utf-8"><style>
@font-face{{font-family:Head;src:url("{uri(ROOT / "fonts" / c["font_head"])}");font-weight:400 900}}
@font-face{{font-family:Body;src:url("{uri(ROOT / "fonts" / c["font_body"])}");font-weight:400 900}}
*{{margin:0;box-sizing:border-box}}
body{{width:1080px;height:{height}px;position:relative;overflow:hidden;background:{c["brand"]};font-family:Body;color:{c["ink"]}}}
.t{{position:absolute}}h1{{font:600 112px/1.04 Head;letter-spacing:-1px;font-variant-numeric:lining-nums}}p{{font:500 40px/1.35 Body;margin-top:26px}}
.b{{display:inline-block;margin-top:34px;padding:20px 40px;border-radius:60px;background:{c["brand"]};color:#fff;font:600 38px/1.2 Body}}
.l{{display:flex;align-items:center;gap:32px;padding:26px 0;border-top:2px solid rgba(6,21,55,.14)}}
.l b{{flex:none;width:92px;font:600 84px/1 Head;font-variant-numeric:lining-nums;color:{c["highlight"]}}}.l span{{font:500 40px/1.3 Body}}
.o{{position:absolute;right:56px;padding:26px 44px 30px;border-radius:32px;background:{c["highlight"]};color:#fff;font:600 104px/1 Head;font-variant-numeric:lining-nums;text-align:center;box-shadow:0 14px 40px rgba(6,21,55,.25)}}
.o small{{display:block;font:500 32px/1.3 Body;margin-bottom:6px}}
.g{{position:absolute;left:64px;display:flex;align-items:center;gap:22px;padding:20px 32px 20px 26px;border-radius:26px;background:#fff;box-shadow:0 14px 40px rgba(6,21,55,.18);font:500 27px/1.3 Body}}
.g b{{font:600 76px/1 Head;font-variant-numeric:lining-nums}}.g i{{display:block;font-style:normal;font-size:34px;line-height:1.15;letter-spacing:3px;color:{c["highlight"]}}}
.f{{position:absolute;left:0;right:0;bottom:0;height:{footer}px;background:{c["brand"]};color:#fff;padding:{48 if story else 40}px 64px}}
.r{{display:flex;justify-content:space-between;align-items:center}}.r img{{height:92px}}
.c{{text-align:right;font:600 38px/1.25 Body}}.c small{{display:block;font:500 27px/1.3 Body;color:{c["accent"]}}}
</style><body>{layers}<div class=f><div class=r><img src="{uri(client / c["logo"])}"><div class=c>{text(c["phone"])}<small>{text(c["address"])}</small></div></div></div>'''


def main():
    client = Path(sys.argv[1]).resolve()
    c = json.loads((client / "ads.json").read_text(encoding="utf-8"))
    out = client / "out"
    out.mkdir(exist_ok=True)
    chrome = find_chrome()
    for ad in c["ads"]:
        for story in (False, True):
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
                page = Path(tmp) / "ad.html"
                page.write_text(build(c, ad, story, client, tmp), encoding="utf-8")
                png = out / (ad["name"] + ("-story" if story else "") + ".png")
                png.unlink(missing_ok=True)
                run = subprocess.run([chrome, "--headless", "--no-sandbox", "--hide-scrollbars",
                                      "--allow-file-access-from-files", f"--user-data-dir={tmp}/profile",
                                      f"--window-size=1080,{1920 if story else 1350}",
                                      f"--screenshot={png}", page.as_uri()], capture_output=True, text=True)
                if not png.exists():
                    sys.exit(f"Chrome did not write {png.name}:\n{run.stderr[-800:]}")
                print(png)


main()
