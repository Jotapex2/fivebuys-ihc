import json, sys
from playwright.sync_api import sync_playwright

BASE = "http://localhost:3000"
OUT = "/home/claude/evid"
AXE = open("/home/claude/tools/node_modules/axe-core/axe.min.js").read()
import os; os.makedirs(OUT, exist_ok=True)
res = {}

def axe(page, name):
    page.add_script_tag(content=AXE)
    r = page.evaluate("""async () => { const r = await axe.run(document, {runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});
      return r.violations.map(v => ({id:v.id, impact:v.impact, help:v.help, n:v.nodes.length,
        nodes:v.nodes.slice(0,6).map(n=>({t:n.target.join(' '), s:n.failureSummary.slice(0,300)}))})) }""")
    res["axe_" + name] = r

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1366, "height": 800}, locale="es-CL")
    page = ctx.new_page()
    page.goto(BASE + "/"); page.wait_for_timeout(800)
    page.screenshot(path=f"{OUT}/01_inicio.png")
    axe(page, "inicio")
    # keyboard tab order on home
    order = []
    for i in range(40):
        page.keyboard.press("Tab")
        info = page.evaluate("""() => { const e=document.activeElement; const cs=getComputedStyle(e);
          return {tag:e.tagName, txt:(e.getAttribute('aria-label')||e.innerText||e.value||e.placeholder||'').trim().slice(0,40),
            outline:cs.outlineStyle+' '+cs.outlineWidth+' '+cs.outlineColor, shadow:cs.boxShadow.slice(0,60),
            visible: !!(e.offsetWidth||e.offsetHeight)} }""")
        order.append(info)
        if i == 0: page.screenshot(path=f"{OUT}/02_tab_skip.png")
        if i == 4: page.screenshot(path=f"{OUT}/03_tab_foco.png")
    res["taborder_inicio"] = order
    # agregar con teclado: focus first "+" and Enter
    page.goto(BASE + "/"); page.wait_for_timeout(500)
    plus = page.locator("[data-qty-increase='2']")
    plus.scroll_into_view_if_needed(); plus.focus(); page.keyboard.press("Enter")
    page.wait_for_timeout(300)
    page.screenshot(path=f"{OUT}/04_agregar_toast.png")
    res["toast"] = page.locator("[data-toast]").inner_text()
    res["cart_count"] = page.locator("[data-cart-count]").inner_text()
    # search sin resultados
    page.fill("[data-search]", "notebook oficina"); page.wait_for_timeout(400)
    page.screenshot(path=f"{OUT}/05_busqueda_vacia.png")
    res["empty_state"] = page.locator("[data-empty]").inner_text()
    page.fill("[data-search]", "")
    # open cart
    page.locator(".cart-btn").click(); page.wait_for_timeout(500)
    page.screenshot(path=f"{OUT}/06_carrito.png", full_page=False)
    axe(page, "carrito")
    # checkout with dummy key -> error
    page.locator("[data-checkout]").click(); page.wait_for_timeout(3500)
    page.screenshot(path=f"{OUT}/07_error_pago.png")
    res["checkout_status"] = page.locator("[data-checkout-status]").inner_text()
    # survey
    page.locator("[data-survey-open]").click(); page.wait_for_timeout(600)
    page.screenshot(path=f"{OUT}/08_encuesta.png")
    axe(page, "encuesta")
    page.keyboard.press("Escape"); page.wait_for_timeout(300)
    # vaciar carrito (sin confirmación?)
    dialogs = []
    page.on("dialog", lambda d: (dialogs.append(d.message), d.dismiss()))
    page.locator("[data-clear-cart]").click(); page.wait_for_timeout(400)
    res["vaciar_dialog"] = dialogs
    res["vaciar_status"] = page.locator("[data-checkout-status]").inner_text()
    page.screenshot(path=f"{OUT}/09_vaciado.png")
    # contacto
    page.goto(BASE + "/contacto"); page.wait_for_timeout(500)
    page.screenshot(path=f"{OUT}/10_contacto.png")
    axe(page, "contacto")
    btn = page.locator("form button[type=submit]").first
    btn.click(); page.wait_for_timeout(400)
    page.screenshot(path=f"{OUT}/11_contacto_errores.png")
    res["contact_errors"] = page.evaluate("() => [...document.querySelectorAll('[aria-invalid=true], .error, [role=alert]')].map(e=>e.id+':'+(e.innerText||'').slice(0,80))")
    page.goto(BASE + "/acercade"); page.wait_for_timeout(400); axe(page, "acercade")
    # zoom 200% / reflow 320px
    m = b.new_context(viewport={"width": 320, "height": 640}, locale="es-CL").new_page()
    m.goto(BASE + "/"); m.wait_for_timeout(600)
    res["reflow_320_scrollX"] = m.evaluate("() => document.documentElement.scrollWidth")
    m.screenshot(path=f"{OUT}/12_movil_320.png")
    b.close()
json.dump(res, open(f"{OUT}/resultados.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1)[:9000])
