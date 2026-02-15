#!/usr/bin/env python3
"""Build self-contained index.html with embedded cards data (works without server / fetch)."""

import json
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def main():
    with open(os.path.join(SCRIPT_DIR, "cards.json"), "r", encoding="utf-8") as f:
        cards = json.load(f)
    # Use category from cards.json (from card images via OCR). Add if missing.
    for c in cards:
        if not c.get("category"):
            c["category"] = "Other"

    # Embed as JS variable - escape </script> to avoid closing the tag
    json_str = json.dumps(cards, ensure_ascii=False).replace("</script>", "<\\/script>")

    html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Interoperable Digital Health Roadmap — Card Gallery</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
  <style>
    :root{--bg:#0f1419;--surface:#1a2332;--surface-hover:#243044;--text:#e6edf3;--text-muted:#8b9cb3;--accent:#3b82f6;--accent-soft:rgba(59,130,246,.15);--border:#2d3a4d;--radius:12px;--shadow:0 4px 24px rgba(0,0,0,.35)}
    *{box-sizing:border-box}
    body{margin:0;font-family:'DM Sans',system-ui,sans-serif;background:var(--bg);color:var(--text);min-height:100vh;line-height:1.5;display:flex;flex-direction:column}
    .header{padding:1.25rem 1.5rem;border-bottom:1px solid var(--border);background:var(--surface)}
    .header h1{margin:0;font-size:1.35rem;font-weight:700}
    .header p{margin:.35rem 0 0;font-size:.9rem;color:var(--text-muted)}
    .main-layout{display:flex;flex:1;min-height:0}
    .categories{width:200px;flex-shrink:0;display:flex;flex-direction:column;gap:.4rem;padding:1rem;border-right:1px solid var(--border);background:var(--surface);overflow-y:auto}
    .cat-btn{padding:.5rem .75rem;font:inherit;font-size:.8rem;font-weight:600;text-align:left;color:var(--text-muted);background:transparent;border:1px solid transparent;border-radius:8px;cursor:pointer;transition:all .2s}
    .cat-btn:hover{color:var(--text);border-color:var(--text-muted)}
    .cat-btn.active{color:var(--accent);border-color:var(--accent);background:var(--accent-soft)}
    .gallery{flex:1;display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:1.25rem;padding:1.5rem;overflow-y:auto}
    .card-wrap{background:var(--surface);border-radius:var(--radius);border:1px solid var(--border);overflow:hidden;cursor:pointer;transition:border-color .2s,transform .15s}
    .card-wrap:hover{border-color:var(--accent);transform:translateY(-2px)}
    .card-thumb{aspect-ratio:3/4;object-fit:cover;width:100%;display:block;background:var(--bg)}
    .card-info{padding:.75rem .9rem}
    .card-num{font-family:'JetBrains Mono',monospace;font-size:.75rem;color:var(--text-muted)}
    .card-title{font-size:.95rem;font-weight:600;margin:.25rem 0 0;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
    .modal-overlay{position:fixed;inset:0;background:rgba(0,0,0,.8);display:flex;align-items:center;justify-content:center;z-index:100;padding:1rem;opacity:0;visibility:hidden;transition:opacity .2s;pointer-events:none}
    .modal-overlay.open{opacity:1;visibility:visible;pointer-events:auto}
    .modal{position:relative;background:var(--surface);border-radius:var(--radius);border:1px solid var(--border);max-width:700px;width:100%;max-height:92vh;overflow:hidden;display:flex;flex-direction:column;box-shadow:var(--shadow)}
    .modal-nav{position:absolute;top:50%;transform:translateY(-50%);width:48px;height:48px;background:var(--surface-hover);border:1px solid var(--border);border-radius:50%;color:var(--text);font-size:1.5rem;cursor:pointer;display:flex;align-items:center;justify-content:center;z-index:5;transition:background .2s}
    .modal-nav:hover{background:var(--border)}
    .modal-nav.prev{left:1rem}
    .modal-nav.next{right:1rem}
    .modal-nav:disabled{opacity:.4;cursor:not-allowed}
    .modal-close{position:absolute;top:.75rem;right:.75rem;width:36px;height:36px;background:var(--surface-hover);border:none;border-radius:8px;color:var(--text);font-size:1.25rem;cursor:pointer;z-index:5}
    .modal-img-wrap{flex-shrink:0;background:var(--bg);text-align:center}
    .modal-img-wrap img{max-width:100%;max-height:45vh;object-fit:contain}
    .modal-body{padding:1.25rem 1.5rem;overflow-y:auto}
    .modal-body .card-num{margin-bottom:.35rem}
    .modal-body h2{margin:0 0 .75rem;font-size:1.2rem}
    .modal-body .description{font-size:.9rem;color:var(--text-muted);white-space:pre-wrap}
    .modal-counter{font-size:.8rem;color:var(--text-muted);margin-top:.5rem}
    .header{display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap}
    .header-content{flex:1}
    .cart-btn{position:relative;padding:.6rem 1rem;background:var(--surface-hover);border:1px solid var(--border);border-radius:8px;color:var(--text);font:inherit;font-size:.9rem;cursor:pointer;display:flex;align-items:center;gap:.5rem}
    .cart-btn:hover{border-color:var(--accent);background:var(--accent-soft)}
    .cart-badge{background:var(--accent);color:white;min-width:1.4rem;height:1.4rem;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:.75rem;font-weight:700}
    .cart-btn .cart-badge{display:none}
    .cart-btn.has-items .cart-badge{display:flex}
    .cart-panel{position:fixed;top:0;right:0;width:360px;max-width:100%;height:100vh;background:var(--surface);border-left:1px solid var(--border);box-shadow:-4px 0 24px rgba(0,0,0,.4);z-index:101;display:flex;flex-direction:column;transform:translateX(100%);transition:transform .25s;overflow:hidden}
    .cart-panel.open{transform:translateX(0)}
    .cart-panel-header{padding:1rem 1.25rem;border-bottom:1px solid var(--border);display:flex;justify-content:space-between;align-items:center}
    .cart-panel-header h2{margin:0;font-size:1.1rem}
    .cart-panel-close{background:none;border:none;color:var(--text-muted);font-size:1.5rem;cursor:pointer;padding:0 .25rem}
    .cart-panel-body{flex:1;overflow-y:auto;padding:1rem}
    .cart-item{display:flex;align-items:center;gap:.75rem;padding:.75rem;background:var(--bg);border-radius:8px;margin-bottom:.5rem;border:1px solid var(--border)}
    .cart-item-thumb{width:48px;height:64px;object-fit:cover;border-radius:4px;flex-shrink:0}
    .cart-item-info{flex:1;min-width:0}
    .cart-item-title{font-size:.85rem;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
    .cart-item-num{font-size:.7rem;color:var(--text-muted);font-family:monospace}
    .cart-item-remove{padding:.35rem .6rem;background:transparent;border:1px solid var(--border);border-radius:6px;color:var(--text-muted);font-size:.75rem;cursor:pointer}
    .cart-item-remove:hover{color:#f87171;border-color:#f87171}
    .cart-empty{color:var(--text-muted);text-align:center;padding:2rem 1rem}
    .add-cart-btn,.remove-cart-btn{position:absolute;bottom:.6rem;right:.6rem;padding:.3rem .55rem;font-size:.7rem;border-radius:4px;border:none;cursor:pointer;z-index:2;font-weight:600}
    .add-cart-btn{background:var(--accent);color:white}
    .add-cart-btn:hover{opacity:.9}
    .remove-cart-btn{background:#dc2626;color:white}
    .remove-cart-btn:hover{opacity:.9}
    .card-wrap{position:relative}
    .modal-cart-btn{margin-top:.75rem;padding:.5rem 1rem;background:var(--accent);color:white;border:none;border-radius:8px;font:inherit;font-size:.875rem;cursor:pointer}
    .modal-cart-btn.in-cart{background:#16a34a;content:'In cart'}
    .modal-cart-btn.remove{background:#dc2626}
    .footer{padding:.75rem 1.5rem;border-top:1px solid var(--border);background:var(--surface);font-size:.8rem;color:var(--text-muted)}
  </style>
</head>
<body>
  <header class="header">
    <div class="header-content">
      <h1>Interoperable Digital Health Roadmap</h1>
      <p>Browse 74 cards by category. Click a card to view details. Add cards to your shopping cart.</p>
    </div>
    <button type="button" class="cart-btn" id="cart-btn" aria-label="My shopping cart">
      <span>🛒</span> <span>My cart</span> <span class="cart-badge" id="cart-badge">0</span>
    </button>
  </header>
  <div class="main-layout">
    <nav class="categories" id="categories"></nav>
    <main class="gallery" id="gallery"></main>
  </div>
  <footer class="footer">© HL7 International, 2025–2026 — Created by Diego Kaminker — HL7 International DCSIO — <a href="mailto:diego@hl7.org" style="color:var(--accent);text-decoration:none">Feedback to diego@hl7.org</a></footer>
  <div class="modal-overlay" id="modal">
    <div class="modal">
      <button type="button" class="modal-nav prev" id="prev" aria-label="Previous">‹</button>
      <button type="button" class="modal-nav next" id="next" aria-label="Next">›</button>
      <button type="button" class="modal-close" id="modal-close" aria-label="Close">×</button>
      <div class="modal-img-wrap"><img id="modal-img" src="" alt=""></div>
      <div class="modal-body">
        <div class="card-num" id="modal-num"></div>
        <h2 id="modal-title"></h2>
        <div class="description" id="modal-desc"></div>
        <div class="modal-counter" id="modal-counter"></div>
        <button type="button" class="modal-cart-btn" id="modal-cart-btn">Add to cart</button>
      </div>
    </div>
  </div>
  <div class="cart-panel" id="cart-panel">
    <div class="cart-panel-header">
      <h2>My shopping cart</h2>
      <button type="button" class="cart-panel-close" id="cart-panel-close" aria-label="Close">×</button>
    </div>
    <div class="cart-panel-body" id="cart-panel-body"></div>
  </div>
  <div class="modal-overlay" id="cart-overlay" style="z-index:99"></div>
  <script>
    const CARDS_DATA = """ + json_str + """;
    const gallery=document.getElementById('gallery');
    const categoriesEl=document.getElementById('categories');
    const modal=document.getElementById('modal');
    const modalImg=document.getElementById('modal-img');
    const modalNum=document.getElementById('modal-num');
    const modalTitle=document.getElementById('modal-title');
    const modalDesc=document.getElementById('modal-desc');
    const modalCounter=document.getElementById('modal-counter');
    const prevBtn=document.getElementById('prev');
    const nextBtn=document.getElementById('next');
    const modalClose=document.getElementById('modal-close');

    let cards=CARDS_DATA;
    let activeCategory='All';
    let currentCardIndex=0;
    let currentList=[];
    const CART_KEY='roadmap-cart';

    function getCart(){try{return JSON.parse(localStorage.getItem(CART_KEY)||'[]');}catch(e){return [];}}
    function setCart(ids){localStorage.setItem(CART_KEY,JSON.stringify(ids));updateCartUI();}
    function addToCart(id){const c=getCart();if(!c.includes(id)){c.push(id);c.sort((a,b)=>a-b);setCart(c);}}
    function removeFromCart(id){setCart(getCart().filter(x=>x!==id));}
    function isInCart(id){return getCart().includes(id);}

    function updateCartUI(){
      const ids=getCart();
      document.getElementById('cart-badge').textContent=ids.length;
      document.getElementById('cart-btn').classList.toggle('has-items',ids.length>0);
      const body=document.getElementById('cart-panel-body');
      if(ids.length===0){body.innerHTML='<div class="cart-empty">No cards selected. Add cards from the gallery.</div>';return;}
      body.innerHTML=ids.map(id=>{
        const c=cards.find(x=>x.id===id);if(!c)return'';
        return '<div class="cart-item" data-id="'+id+'"><img class="cart-item-thumb" src="card-jpgs/'+String(id).padStart(3,'0')+'.jpg" alt=""><div class="cart-item-info"><div class="cart-item-title">'+escapeHtml(c.title)+'</div><div class="cart-item-num">#'+String(id).padStart(3,'0')+' • '+c.category+'</div></div><button type="button" class="cart-item-remove">Remove</button></div>';
      }).join('');
      body.querySelectorAll('.cart-item-remove').forEach(btn=>{
        btn.onclick=e=>{e.stopPropagation();removeFromCart(+btn.closest('.cart-item').dataset.id);renderGallery();showCard();};
      });
      body.querySelectorAll('.cart-item').forEach(el=>{
        el.onclick=e=>{if(!e.target.closest('.cart-item-remove')){const id=+el.dataset.id;let idx=currentList.findIndex(c=>c.id===id);if(idx<0){activeCategory='All';renderGallery();currentList=getFilteredCards();idx=currentList.findIndex(c=>c.id===id);}if(idx>=0){currentCardIndex=idx;showCard();modal.classList.add('open');document.body.style.overflow='hidden';closeCart();}}};
      });
      document.querySelectorAll('.card-wrap[data-id]').forEach(w=>{
        const id=+w.dataset.id;const btn=w.querySelector('.add-cart-btn');const rm=w.querySelector('.remove-cart-btn');
        if(btn){btn.style.display=isInCart(id)?'none':'block';}if(rm){rm.style.display=isInCart(id)?'block':'none';}
      });
      const modalCart=document.getElementById('modal-cart-btn');if(modalCart){const card=currentList[currentCardIndex];if(card){modalCart.textContent=isInCart(card.id)?'Remove from cart':'Add to cart';modalCart.className='modal-cart-btn '+(isInCart(card.id)?'remove':'');}}
    }

    function getCategories(){
      const set=new Set(['All']);
      cards.forEach(c=>set.add(c.category||'Other'));
      return ['All'].concat([...set].filter(x=>x!=='All').sort());
    }

    function renderCategories(){
      const cats=getCategories();
      categoriesEl.innerHTML=cats.map(cat=>`<button type="button" class="cat-btn ${cat===activeCategory?'active':''}" data-cat="${cat}">${cat}</button>`).join('');
      categoriesEl.querySelectorAll('.cat-btn').forEach(btn=>{
        btn.onclick=()=>{activeCategory=btn.dataset.cat;renderGallery();};
      });
    }

    function getFilteredCards(){
      if(activeCategory==='All')return cards;
      return cards.filter(c=>c.category===activeCategory);
    }

    function renderGallery(){
      currentList=getFilteredCards();
      gallery.innerHTML=currentList.map(c=>{
        const inCart=isInCart(c.id);
        return `<div class="card-wrap" data-id="${c.id}"><img class="card-thumb" src="card-jpgs/${String(c.id).padStart(3,'0')}.jpg" alt="" loading="lazy"><div class="card-info"><div class="card-num">#${String(c.id).padStart(3,'0')}</div><h3 class="card-title">${escapeHtml(c.title)}</h3></div><button type="button" class="add-cart-btn" style="display:${inCart?'none':'block'}" title="Add to cart">+ Add</button><button type="button" class="remove-cart-btn" style="display:${inCart?'block':'none'}" title="Remove from cart">− Remove</button></div>`;
      }).join('');
      gallery.querySelectorAll('.card-wrap').forEach((wrap,i)=>{
        wrap.onclick=e=>{if(!e.target.closest('button'))openModal(i);};
        wrap.querySelector('.add-cart-btn')?.addEventListener('click',e=>{e.stopPropagation();addToCart(currentList[i].id);updateCartUI();renderGallery();});
        wrap.querySelector('.remove-cart-btn')?.addEventListener('click',e=>{e.stopPropagation();removeFromCart(currentList[i].id);updateCartUI();renderGallery();});
      });
      document.querySelectorAll('.cat-btn').forEach(btn=>{btn.classList.toggle('active',btn.dataset.cat===activeCategory);});
    }

    function openModal(index){
      currentCardIndex=index;
      showCard();
      modal.classList.add('open');
      document.body.style.overflow='hidden';
    }

    function showCard(){
      const card=currentList[currentCardIndex];
      if(!card)return;
      modalImg.src='card-jpgs/'+String(card.id).padStart(3,'0')+'.jpg';
      modalImg.alt=card.title;
      modalNum.textContent='#'+String(card.id).padStart(3,'0')+' • '+card.category;
      modalTitle.textContent=card.title;
      modalDesc.textContent=card.description||'No description available.';
      modalCounter.textContent=(currentCardIndex+1)+' / '+currentList.length;
      prevBtn.disabled=currentCardIndex===0;
      nextBtn.disabled=currentCardIndex===currentList.length-1;
      const modalCart=document.getElementById('modal-cart-btn');
      if(modalCart){modalCart.textContent=isInCart(card.id)?'Remove from cart':'Add to cart';modalCart.className='modal-cart-btn '+(isInCart(card.id)?'remove':'');}
    }

    function closeModal(){
      modal.classList.remove('open');
      document.body.style.overflow='';
    }

    prevBtn.onclick=()=>{if(currentCardIndex>0){currentCardIndex--;showCard();}};
    nextBtn.onclick=()=>{if(currentCardIndex<currentList.length-1){currentCardIndex++;showCard();}};
    modalClose.onclick=closeModal;
    document.getElementById('modal-cart-btn').onclick=()=>{
      const card=currentList[currentCardIndex];if(!card)return;
      if(isInCart(card.id)){removeFromCart(card.id);}else{addToCart(card.id);}
      showCard();renderGallery();
    };
    function openCart(){document.getElementById('cart-panel').classList.add('open');document.getElementById('cart-overlay').classList.add('open');document.body.style.overflow='hidden';}
    function closeCart(){document.getElementById('cart-panel').classList.remove('open');document.getElementById('cart-overlay').classList.remove('open');document.body.style.overflow='';}
    document.getElementById('cart-btn').onclick=openCart;
    document.getElementById('cart-panel-close').onclick=closeCart;
    document.getElementById('cart-overlay').onclick=closeCart;
    modal.onclick=e=>{if(e.target===modal)closeModal();};
    document.onkeydown=e=>{
      if(!modal.classList.contains('open'))return;
      if(e.key==='Escape')closeModal();
      if(e.key==='ArrowLeft')prevBtn.click();
      if(e.key==='ArrowRight')nextBtn.click();
    };

    function escapeHtml(s){
      const d=document.createElement('div');
      d.textContent=s;
      return d.innerHTML;
    }

    renderCategories();
    renderGallery();
    updateCartUI();
  </script>
</body>
</html>"""

    out_path = os.path.join(SCRIPT_DIR, "index.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    cats = ["All"] + list(dict.fromkeys(c["category"] for c in cards))
    print(f"Built {out_path} with {len(cards)} cards in {len(cats)} categories.")


if __name__ == "__main__":
    main()
