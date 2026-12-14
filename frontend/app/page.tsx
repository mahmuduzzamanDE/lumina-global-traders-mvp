"use client";

import { useEffect, useMemo, useState } from "react";

type Market = "DE" | "BD";
type Product = {
  id: number; name: string; description: string; category: string;
  origin_country: string; image_url: string; price: number; currency: string; symbol: string;
  purchase_market: string | null;
  purchase_url: string | null;
};

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const SHOW_PURCHASE_LINK = true;

export default function Home() {
  const [market, setMarket] = useState<Market>("BD");
  const [products, setProducts] = useState<Product[]>([]);
  const [cart, setCart] = useState<Record<number, number>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

useEffect(() => {
  setLoading(true);

  fetch(`${API}/api/v1/products?market=${market}`)
    .then((r) => {
      if (!r.ok) throw new Error("Could not load products");
      return r.json();
    })
    .then((data) => {
      console.log("Products received by frontend:", data);
      setProducts(data);
    })
    .catch(() => setError("The catalogue is temporarily unavailable."))
    .finally(() => setLoading(false));
}, [market]);

  const [heroIndex, setHeroIndex] = useState(0);
  const heroProducts = products.slice(0, 5);

useEffect(() => {
  if (heroProducts.length < 2) return;

  const timer = setInterval(() => {
    setHeroIndex((current: number) => (current + 1) % heroProducts.length);
  }, 5000);

  return () => clearInterval(timer);
}, [heroProducts.length]);

  const cartCount = Object.values(cart).reduce((a, b) => a + b, 0);
  const total = useMemo(() => products.reduce((sum, p) => sum + p.price * (cart[p.id] || 0), 0), [products, cart]);
  const money = (p: Product) => new Intl.NumberFormat(market === "DE" ? "de-DE" : "en-BD", {
    style: "currency", currency: p.currency, maximumFractionDigits: market === "DE" ? 2 : 0
  }).format(p.price);

  function add(id: number) {
    setCart((current) => ({ ...current, [id]: (current[id] || 0) + 1 }));
  }

  return (
    <main>
      <div className="announcement">A world of thoughtful finds · Discover Germany & Bangladesh</div>
      <header className="header">
        <a className="brand" href="#" aria-label="Lumina Global Traders home">
          <img
            src="/lumina-logo.png"
            alt="Lumina Global Traders"
            className="brand-logo"
          />
        </a>
        <nav><a href="#shop">Shop</a><a href="#story">Our story</a><a href="#origins">Our origins</a></nav>
        <div className="header-actions">
          <label className="market-select"><span className="sr-only">Choose market</span>
            <select value={market} onChange={(e) => { setMarket(e.target.value as Market); setCart({}); }}>
              <option value="BD">🇧🇩 Bangladesh · BDT</option>
              <option value="DE">🇩🇪 Germany · EUR</option>  
            </select>
          </label>
          <button className="cart-button" onClick={() => document.getElementById("cart")?.scrollIntoView({ behavior: "smooth" })}>Bag ({cartCount})</button>
        </div>
      </header>

      <section className="hero">
        <div className="hero-copy">
          <p className="eyebrow">
            GOODS WITH A STORY · GERMANY × BANGLADESH
          </p>

          <h1>
            Thoughtful finds,<br />
            <em>from near & far.</em>
          </h1>

          <p className="hero-description">
            A considered collection of everyday pieces, useful objects and
            handcrafted details — bringing together inspiration from two places.
          </p>

          <a className="primary-button" href="#shop">
            Explore the collection <span>↗</span>
          </a>

          <div className="hero-note">
            <span className="dot" /> Curated across two cultures
          </div>
        </div>

        <div
          className="hero-image"
          style={{
            backgroundImage: heroProducts[heroIndex]
              ? `url("${heroProducts[heroIndex].image_url}")`
              : "none",
          }}
        >
          <div className="hero-image-overlay">
            <span>{heroProducts[heroIndex]?.name || "LUMINA COLLECTION"}</span>

            <div className="hero-controls">
              <button
                onClick={() =>
                  setHeroIndex(
                    (heroIndex - 1 + heroProducts.length) % heroProducts.length
                  )
                }
                aria-label="Previous product"
              >
                ‹
              </button>

              <span>
                {heroProducts.length ? heroIndex + 1 : 0} / {heroProducts.length}
              </span>

              <button
                onClick={() =>
                  setHeroIndex((heroIndex + 1) % heroProducts.length)
                }
                aria-label="Next product"
                disabled={heroProducts.length < 2}
              >
                ›
              </button>
            </div>
          </div>
        </div>
      </section>
      <section className="intro-strip" id="origins">
        <div><span className="eyebrow">TWO PLACES, ONE POINT OF VIEW</span><h2>Made meaningful by<br/>where it comes from.</h2></div>
        <p>From the practical simplicity of Germany to the warmth of Bangladeshi craft, Lumina brings together products chosen for their usefulness, character and story.</p>
      </section>

      <section className="shop-section" id="shop">
        <div className="section-heading"><div><p className="eyebrow">THE FIRST COLLECTION</p><h2>Find your everyday favourite.</h2></div><span className="product-count">{products.length} curated pieces</span></div>
        {loading && <p className="status">Loading the collection…</p>}
        {error && <p className="status error">{error}</p>}
        {!loading && !error && <div className="product-grid">
          {products.map((p, index) => <article className="product-card" key={p.id}>
            <div className={`product-image product-image-${index % 4}`} style={{ backgroundImage: `url("${p.image_url}")` }}>
              <span className="origin-tag">{p.origin_country === "BD" ? "BANGLADESH" : "GERMANY"}</span>
              <button className="quick-add" onClick={() => add(p.id)} aria-label={`Add ${p.name} to bag`}>+</button>
            </div>
            <div className="product-meta"><span>{p.category}</span><span>{money(p)}</span></div>
            <h3>{p.name}</h3>
            <p className="product-description">{p.description}</p>
            <div className="product-actions">
              {SHOW_PURCHASE_LINK && p.purchase_url && (
                <a
                  href={p.purchase_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-link"
                >
                  View original purchase
                  {p.purchase_market && ` · ${p.purchase_market}`}
                  ↗
                </a>
              )}
              <button className="text-button" onClick={() => add(p.id)}>Add to bag <span>＋</span></button>
            </div>
          </article>)}
        </div>}
      </section>

      <section className="story-section" id="story">
        <div className="story-image"/>
        <div className="story-copy"><p className="eyebrow">A MORE CONNECTED WAY TO SHOP</p><h2>Good things<br/><em>travel well.</em></h2><p>Lumina Global Traders is built around a simple idea: thoughtful products can connect places, makers and people. We are beginning with Germany and Bangladesh, with more stories to discover.</p><a href="#shop" className="text-link">Discover the collection ↗</a></div>
      </section>

      <section className="cart-section" id="cart">
        <div><p className="eyebrow">YOUR SELECTION</p><h2>Your shopping bag</h2></div>
        {cartCount === 0 ? <p className="empty-cart">Your bag is waiting for something lovely.</p> :
          <div className="cart-items">{products.filter(p => cart[p.id]).map(p => <div className="cart-row" key={p.id}><span>{p.name} × {cart[p.id]}</span><strong>{new Intl.NumberFormat(market === "DE" ? "de-DE" : "en-BD", {style:"currency",currency:p.currency,maximumFractionDigits:market==="DE"?2:0}).format(p.price * cart[p.id])}</strong></div>)}<div className="cart-total"><span>Subtotal (sample prices)</span><strong>{new Intl.NumberFormat(market === "DE" ? "de-DE" : "en-BD", {style:"currency",currency:market==="DE"?"EUR":"BDT",maximumFractionDigits:market==="DE"?2:0}).format(total)}</strong></div><p className="cart-note">Demo only — checkout and payment are not enabled in this version.</p></div>}
      </section>

      <footer><a className="brand footer-brand" href="#"><span className="brand-mark">L</span><span>LUMINA <small>GLOBAL TRADERS</small></span></a><span>Thoughtful finds, from near & far.</span><span>Germany · Bangladesh · More to come</span><small>© {new Date().getFullYear()} Lumina Global Traders. Demo storefront.</small></footer>
    </main>
  );
}
