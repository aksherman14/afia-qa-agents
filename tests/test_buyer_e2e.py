"""Runs the buyer test against a small fake store and proves it never orders."""
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import pytest

from afia_qa.buyer_e2e import BuyerRun, is_order_request

PRICES = {"green-tea": 4.5, "black-tea": 3.0, "mint-tea": 6.25}


class Store(BaseHTTPRequestHandler):
    cart, orders = [], []

    def log_message(self, *a):
        pass

    def page(self, body, status=200):
        data = f"<!doctype html><title>Fake store</title>{body}".encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path == "/shop/" or "s" in q:
            items = sorted(PRICES.items(), key=lambda x: x[1], reverse=q.get("orderby") == "price-desc")
            return self.page("".join(f'<a href="/product/{n}/">{n}</a><span class="price">${p}</span>' for n, p in items))
        if u.path.startswith("/product/"):
            return self.page('<form method="post"><button class="single_add_to_cart_button">Add</button></form>')
        if u.path == "/cart/":
            if "remove" in q and Store.cart:
                Store.cart.pop()
            rows = "".join(f'<tr class="cart_item"><td>{c}<td><a class="remove" href="/cart/?remove=1">x</a></tr>' for c in Store.cart)
            return self.page(f'<table>{rows}</table><form method="post"><input name="coupon_code"><button name="apply_coupon">Apply</button></form>')
        if u.path == "/checkout/":
            return self.page('<form method="post"><input id="billing_first_name"><input id="billing_email">'
                             '<div id="order_review">Total</div><ul class="payment_methods"><li>Card</li></ul>'
                             '<button id="place_order">Place order</button></form>')
        return self.page("Home" if u.path == "/" else "Not found", 200 if u.path == "/" else 404)

    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.path.startswith("/product/"):
            Store.cart.append(self.path)
            return self.page("Added")
        if self.path == "/checkout/":
            Store.orders.append(self.path)
        return self.page('<p role="alert">Coupon does not exist</p>')


@pytest.fixture
def store():
    Store.cart, Store.orders = [], []
    s = ThreadingHTTPServer(("127.0.0.1", 0), Store)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{s.server_address[1]}"
    s.shutdown()


@pytest.fixture
def page():
    sync = pytest.importorskip("playwright.sync_api")
    with sync.sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None)
        yield b.new_page()
        b.close()


def test_full_buyer_run_places_no_order(store, page):
    results = BuyerRun(page, store, pause=0).run()
    assert [r for r in results if r["ok"] is False] == []
    assert Store.orders == [] and Store.cart == []


def test_guard_blocks_an_order_even_if_the_button_is_clicked(store, page):
    run = BuyerRun(page, store, pause=0)
    run.open("/checkout/")
    page.locator("#place_order").click(no_wait_after=True)
    page.wait_for_timeout(500)
    assert Store.orders == [] and len(run.blocked_orders) == 1


@pytest.mark.parametrize("method,url,blocked", [
    ("POST", "https://x.test/?wc-ajax=checkout", True),
    ("POST", "https://x.test/checkout/", True),
    ("POST", "https://x.test/wp-json/wc/store/v1/checkout", True),
    ("GET", "https://x.test/checkout/", False),
    ("POST", "https://x.test/?wc-ajax=update_order_review", False),
    ("POST", "https://x.test/cart/", False),
])
def test_order_request_detection(method, url, blocked):
    assert is_order_request(method, url) is blocked
