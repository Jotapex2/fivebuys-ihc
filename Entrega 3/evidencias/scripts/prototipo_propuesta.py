from playwright.sync_api import sync_playwright
OUT='/home/claude/fig/'
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1366,'height':800},device_scale_factor=1.5)
    pg.goto('http://localhost:3000/'); pg.wait_for_timeout(600)
    card=pg.locator('[data-product-card][data-product-id="2"]')
    card.scroll_into_view_if_needed(); pg.wait_for_timeout(300)
    card.screenshot(path=OUT+'antes_tarjeta.png')
    # MOCKUP R1 + R3
    pg.evaluate("""() => {
      const c=document.querySelector('[data-product-card][data-product-id="2"]');
      const help={'Procesador':'ejecuta los programas y juegos','Graficos':'define la calidad de imagen en los juegos','Memoria':'permite tener varias cosas abiertas a la vez','Almacenamiento':'espacio para juegos y archivos'};
      c.querySelectorAll('.product-specs span').forEach(s=>{const k=s.querySelector('strong').textContent.replace(':','');
        if(k==='Graficos'){s.querySelector('strong').textContent='Gráficos:'};
        const h=document.createElement('small');h.textContent=help[k];h.style.cssText='display:block;color:#53535d;font-size:12px;margin:0 0 4px';s.appendChild(h)});
      const sp=c.querySelector('.product-specs');const ideal=document.createElement('p');
      ideal.innerHTML='<strong>Ideal para:</strong> jugar en calidad alta a 1080p';ideal.style.cssText='margin:6px 0;font-size:13px;color:#1d1d1f;background:#eef4ff;padding:6px 8px;border-radius:6px';sp.before(ideal);
      const ctr=c.querySelector('.catalog-controls');
      ctr.innerHTML='<button style="background:#0066cc;color:#fff;border:0;border-radius:8px;padding:10px 16px;font-weight:600;font-size:14px">Agregar al carrito</button><button style="background:#fff;color:#0066cc;border:1px solid #0066cc;border-radius:8px;padding:9px 12px;font-size:13px">Ver carrito</button>';
      ctr.style.gap='8px';
    }""")
    pg.wait_for_timeout(200); card.screenshot(path=OUT+'propuesta_tarjeta.png')
    # toast antes / propuesta
    pg.goto('http://localhost:3000/'); pg.wait_for_timeout(500)
    pg.locator("[data-qty-increase='2']").click(); pg.wait_for_timeout(250)
    pg.locator('[data-toast]').screenshot(path=OUT+'antes_toast.png')
    pg.evaluate("""() => {const t=document.querySelector('[data-toast]');clearTimeout(window.__t);t.classList.add('show');
      t.innerHTML='<strong>PC Gamer SP Labs Hex</strong> agregado al carrito (1 unidad). <a href="#" style="color:#9cc3ff;margin-left:8px">Ver carrito</a>';t.style.maxWidth='520px'}""")
    pg.wait_for_timeout(100); pg.locator('[data-toast]').screenshot(path=OUT+'propuesta_toast.png')
    # carrito antes/propuesta (vaciar con deshacer)
    pg.locator('.cart-btn').click(); pg.wait_for_timeout(400)
    pg.locator('.cart-summary').screenshot(path=OUT+'antes_resumen.png')
    pg.evaluate("""() => {const a=document.querySelector('.cart-actions');const clr=a.querySelector('[data-clear-cart]');
      const sv=a.querySelector('[data-survey-open]');const co=a.querySelector('[data-checkout]');
      a.innerHTML='';a.style.cssText='display:flex;flex-direction:column;gap:10px;align-items:stretch';
      sv.textContent='1. Obtener 5 % de descuento (opcional)';co.textContent='2. Ir a pagar';
      co.style.background='#fff';co.style.color='#0066cc';co.style.border='1px solid #0066cc';
      a.append(sv,co);clr.style.cssText='background:none;border:0;color:#991b1b;text-decoration:underline;font-size:13px;margin-top:6px;align-self:flex-start';
      clr.textContent='Vaciar carrito';a.append(clr);
      document.querySelector('.purchase-discount').innerHTML='Descuento por encuesta: <span style="color:#53535d;font-weight:400">responde la encuesta para obtener 5 %</span>';}""")
    pg.locator('.cart-summary').screenshot(path=OUT+'propuesta_resumen.png')
    pg.evaluate("""() => {const s=document.querySelector('[data-checkout-status]');s.innerHTML='Se vació el carrito (1 producto). <button style="margin-left:8px;border:1px solid #0066cc;color:#0066cc;background:#fff;border-radius:6px;padding:4px 10px">Deshacer</button>';s.style.cssText='display:block;padding:10px;background:#f4f6fa;border-radius:8px;margin-top:8px;font-size:14px'}""")
    pg.locator('[data-checkout-status]').screenshot(path=OUT+'propuesta_deshacer.png')
    b.close()
