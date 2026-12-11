import json
from playwright.sync_api import sync_playwright
JS = r"""
() => {
 const parse=c=>{const m=c.match(/[\d.]+/g).map(Number);return m.length>3?m:[...m,1]};
 const lum=([r,g,b])=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(r)+.7152*f(g)+.0722*f(b)};
 const bgOf=e=>{while(e){const c=parse(getComputedStyle(e).backgroundColor);if(c[3]>0.5)return c;e=e.parentElement}return [255,255,255,1]};
 const ratio=(a,b)=>{const A=lum(a),B=lum(b);return (Math.max(A,B)+.05)/(Math.min(A,B)+.05)};
 const sel={'Descripción producto':'.product-desc','Etiqueta "Precio"':'.price-label','Insignia categoría (Gama media)':'.badge-teal','Insignia (Entrada gaming)':'.badge-green','Insignia (Gama media-alta)':'.badge-orange','Subtítulo hero':'.hero p','Enlaces navegación':'.nav-page-link','Botón primario "Ver computadores"':'.hero-btn','Cantidad (output)':'[data-qty-catalog-display]'};
 const out=[];
 for(const [k,s] of Object.entries(sel)){const e=document.querySelector(s);if(!e)continue;const cs=getComputedStyle(e);out.push({k,fg:cs.color,bg:'rgb('+bgOf(e).slice(0,3)+')',size:cs.fontSize,weight:cs.fontWeight,r:+ratio(parse(cs.color),bgOf(e)).toFixed(2)})}
 const inp=document.querySelector('[data-search]');const ph=getComputedStyle(inp,'::placeholder').color;out.push({k:'Placeholder buscador',fg:ph,bg:'rgb('+bgOf(inp).slice(0,3)+')',size:getComputedStyle(inp).fontSize,r:+ratio(parse(ph),bgOf(inp)).toFixed(2)});
 const q=document.querySelector('.qty-ctrl-catalog');const qc=getComputedStyle(q);out.push({k:'Borde del control de cantidad (no textual)',fg:qc.borderTopColor,bg:'rgb('+bgOf(q.parentElement).slice(0,3)+')',r:+ratio(parse(qc.borderTopColor),bgOf(q.parentElement)).toFixed(2)});
 const d=document.querySelector('.btn-qty-catalog[aria-disabled=true]');if(d){const dc=getComputedStyle(d);out.push({k:'Botón "−" deshabilitado',fg:dc.color,bg:'rgb('+bgOf(d).slice(0,3)+')',size:dc.fontSize,r:+ratio(parse(dc.color),bgOf(d)).toFixed(2)})}
 return out;
}"""
JS2 = r"""
() => {
 const parse=c=>{const m=c.match(/[\d.]+/g).map(Number);return m.length>3?m:[...m,1]};
 const lum=([r,g,b])=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(r)+.7152*f(g)+.0722*f(b)};
 const bgOf=e=>{while(e){const c=parse(getComputedStyle(e).backgroundColor);if(c[3]>0.5)return c;e=e.parentElement}return [255,255,255,1]};
 const ratio=(a,b)=>{const A=lum(a),B=lum(b);return (Math.max(A,B)+.05)/(Math.min(A,B)+.05)};
 const sel={'Descuento por encuesta (verde)':'.purchase-discount','Nota de pago':'.purchase-note','Botón "Eliminar"':'.cart-table-wrap button:last-child','Botón "Ir a pagar"':'.btn-checkout','Créditos del pie':'footer p:last-child, footer small, .footer p'};
 const out=[];
 for(const [k,s] of Object.entries(sel)){const e=document.querySelector(s);if(!e)continue;const cs=getComputedStyle(e);out.push({k,fg:cs.color,bg:'rgb('+bgOf(e).slice(0,3)+')',size:cs.fontSize,weight:cs.fontWeight,r:+ratio(parse(cs.color),bgOf(e)).toFixed(2)})}
 return out;
}"""
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1366,'height':800})
    pg.goto('http://localhost:3000/'); pg.wait_for_timeout(500)
    a=pg.evaluate(JS)
    pg.locator("[data-qty-increase='2']").click(); pg.locator('.cart-btn').click(); pg.wait_for_timeout(400)
    a+=pg.evaluate(JS2)
    b.close()
json.dump(a,open('/home/claude/evid/contraste.json','w'),ensure_ascii=False,indent=1)
for x in a: print(x)
