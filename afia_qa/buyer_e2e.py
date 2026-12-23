"""Buyer end-to-end test for a WooCommerce store.

Acts as a guest buyer: search, sort, product page, cart, invalid coupon, checkout with
test data. It stops at the payment step and always empties the cart.

Two layers keep it from ever placing an order:
  1. No step clicks "Place order" or touches a card field.
  2. The browser blocks the store's order-submission requests.

    QA_BASE_URL=https://staging.example.com python -m afia_qa.buyer_e2e
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from urllib.parse import parse_qs, urlparse

TEST_BUYER = {
    "#billing_first_name": "QA",
    "#billing_last_name": "Test",
    "#billing_address_1": "100 Test Street",
    "#billing_city": "Arlington",
    "#billing_postcode": "22201",
    "#billing_phone": "5555550100",
    "#billing_email": "qa-test@example.com",
}
SORTS = ("popularity", "date", "price", "price-desc")


def is_order_request(method: str, url: str) -> bool:
    """True for requests that would create an order in WooCommerce."""
    if method.upper() != "POST":
        return False
    u = urlparse(url)
    q = parse_qs(u.query)
    path = u.path.rstrip("/")
    return (q.get("wc-ajax") == ["checkout"]
            or path.endswith("/checkout")
            or "/order-pay" in path
            or bool(re.search(r"/wc/store(/v\d+)?/checkout", path + q.get("rest_route", [""])[0])))


class BuyerRun:
    def __init__(self, page, base: str, pause: float = 1.0):
        self.pg, self.base, self.pause = page, base.rstrip("/"), pause
        self.results: list[dict] = []
        self.console_errors: list[str] = []
        self.blocked_orders: list[str] = []
        page.on("console", lambda m: self.console_errors.append(m.text[:250]) if m.type == "error" else None)
        page.route("**/*", self._guard)

    def _guard(self, route):
        r = route.request
        if is_order_request(r.method, r.url):
            self.blocked_orders.append(r.url)
            return route.abort()
        return route.continue_()

    def log(self, step, ok, detail=""):
        """ok is True, False or None. None means recorded for information only."""
        self.results.append({"step": step, "ok": ok, "detail": str(detail)[:300]})
        print({True: "PASS", False: "FAIL", None: "INFO"}[ok], step, "-", str(detail)[:200])

    def step(self, name, fn):
        """Run one step. A crash is recorded as a failure and the run goes on."""
        try:
            self.log(name, *fn())
        except Exception as e:
            self.log(name, False, f"{type(e).__name__}: {e}")
        time.sleep(self.pause)

    def open(self, path):
        return self.pg.goto(self.base + path, wait_until="domcontentloaded", timeout=60000)

    def product_links(self):
        return self.pg.locator('a[href*="/product/"]').evaluate_all("as=>[...new Set(as.map(a=>a.href))]")

    # --- steps -----------------------------------------------------------
    def home(self):
        r = self.open("/")
        return r.status == 200, r.status

    def search(self, term):
        self.open("/?post_type=product&s=" + term)
        n = len(self.product_links())
        return n > 0, f"{n} products for {term!r}"

    def sort(self, order):
        self.open("/shop/?orderby=" + order)
        prices = self.pg.eval_on_selector_all(".price", """ps=>ps.slice(0,6).map(p=>{
            const i=p.querySelector('ins')||p;
            return parseFloat((i.innerText.match(/[\\d.,]+/)||['0'])[0].replace(/,/g,''))})""")
        ok = bool(prices)
        if order == "price":
            ok = ok and prices == sorted(prices)
        if order == "price-desc":
            ok = ok and prices == sorted(prices, reverse=True)
        return ok, prices

    def add_to_cart(self):
        self.open("/shop/")
        self.pg.goto(self.product_links()[0], wait_until="domcontentloaded")
        self.pg.locator("button.single_add_to_cart_button").first.click()
        self.pg.wait_for_load_state("domcontentloaded")
        self.open("/cart/")
        n = self.pg.locator("tr.cart_item").count()
        return n > 0, f"{n} cart lines"

    def invalid_coupon(self):
        self.pg.fill("input[name=coupon_code]", "QATEST-INVALID")
        self.pg.locator("button[name=apply_coupon]").click()
        err = self.pg.locator(".woocommerce-error, [role=alert]").first
        err.wait_for(timeout=8000)
        return "coupon" in err.inner_text().lower(), err.inner_text()

    def checkout(self):
        self.open("/checkout/")
        filled = 0
        for sel, val in TEST_BUYER.items():
            if self.pg.locator(sel).count():
                self.pg.fill(sel, val)
                filled += 1
        total = self.pg.locator("#order_review, .woocommerce-checkout-review-order").count()
        return filled > 0 and total > 0, f"{filled} fields filled, order summary shown={total > 0}"

    def payment_step(self):
        """Look at the payment step without using it."""
        methods = self.pg.locator(".payment_methods li").count()
        button = self.pg.locator("#place_order").count()
        return methods > 0 and button > 0, f"{methods} payment methods, order button present and not clicked"

    def empty_cart(self):
        self.open("/cart/")
        for _ in range(20):
            link = self.pg.locator("a.remove").first
            if not link.count():
                break
            link.click()
            self.pg.wait_for_load_state("domcontentloaded")
            time.sleep(self.pause)
        self.open("/cart/")
        left = self.pg.locator("tr.cart_item").count()
        return left == 0, f"{left} lines left"

    def run(self, term="tea"):
        try:
            self.step("Home page loads", self.home)
            self.step("Search finds products", lambda: self.search(term))
            for order in SORTS:
                self.step(f"Sort by {order}", lambda order=order: self.sort(order))
            self.step("Add to cart", self.add_to_cart)
            self.step("Invalid coupon shows an error", self.invalid_coupon)
            self.step("Checkout accepts test data", self.checkout)
            self.step("Payment step is reachable", self.payment_step)
        finally:
            self.step("Cart is emptied", self.empty_cart)
        self.log("No order was attempted", not self.blocked_orders, self.blocked_orders or "none")
        return self.results


def main() -> int:
    from playwright.sync_api import sync_playwright
    base = os.environ.get("QA_BASE_URL")
    if not base:
        print("Set QA_BASE_URL to a store you own or have permission to test.", file=sys.stderr)
        return 2
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None)
        run = BuyerRun(b.new_page(user_agent="Mozilla/5.0 (compatible; QA-E2E)"), base)
        results = run.run(os.environ.get("QA_SEARCH_TERM", "tea"))
        b.close()
    with open("buyer-e2e-results.json", "w", encoding="utf-8") as f:
        json.dump({"results": results, "console_errors": run.console_errors[:50]}, f, indent=2)
    return 1 if any(r["ok"] is False for r in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
