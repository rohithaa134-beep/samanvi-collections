from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from typing import Optional
import pandas as pd

app = FastAPI(title="Samanvi Collections – Women's Jewellery")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# ---------- Sample DataFrame ----------
# Replace this with your own DataFrame. Columns must include:
#   product_id, product_name, avg_rating, number_of_votes, img_url, category, price, badge
df = pd.DataFrame({
    "product_id": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
    "product_name": [
        "Kundan Bridal Necklace",
        "Gold Layered Chain",
        "Pearl Drop Earrings",
        "Jhumka Gold Earrings",
        "Diamond Stud Earrings",
        "Rose Gold Bangle Set",
        "Meenakari Bangle Pair",
        "Silver Kada (Heavy)",
        "Solitaire Diamond Ring",
        "Floral Gold Ring",
        "Silver Anklet with Bells",
        "Kundan Maang Tikka",
    ],
    "avg_rating": [4.9, 4.7, 4.8, 4.6, 4.9, 4.7, 4.5, 4.6, 4.9, 4.7, 4.5, 4.8],
    "number_of_votes": [1823, 954, 2341, 3012, 412, 1567, 2089, 789, 301, 678, 4510, 1124],
    "img_url": [
        "https://picsum.photos/seed/necklace1/400/400",
        "https://picsum.photos/seed/chain2/400/400",
        "https://picsum.photos/seed/pearl3/400/400",
        "https://picsum.photos/seed/jhumka4/400/400",
        "https://picsum.photos/seed/diamond5/400/400",
        "https://picsum.photos/seed/bangle6/400/400",
        "https://picsum.photos/seed/meena7/400/400",
        "https://picsum.photos/seed/kada8/400/400",
        "https://picsum.photos/seed/ring9/400/400",
        "https://picsum.photos/seed/floral10/400/400",
        "https://picsum.photos/seed/anklet11/400/400",
        "https://picsum.photos/seed/tikka12/400/400",
    ],
    "category": [
        "Necklaces", "Necklaces",
        "Earrings", "Earrings", "Earrings",
        "Bangles", "Bangles", "Bangles",
        "Rings", "Rings",
        "Anklets",
        "Maang Tikka",
    ],
    "price": [2499, 1299, 799, 999, 4999, 1599, 899, 1199, 6999, 2199, 599, 1899],
    "badge": [
        "Best Seller", "Trending",
        "Hot", "Best Seller", "New",
        "Trending", "Popular", "Sale",
        "New", "Hot",
        "Best Seller",
        "Trending",
    ],
})

# Convert DataFrame → list of dicts (easy to use in Jinja2 templates)
PRODUCTS = df.to_dict("records")

CART: dict[int, int] = {}   # { product_id: quantity }

# ---------- Helper ----------
def _get_product(pid: int):
    return next((p for p in PRODUCTS if p["product_id"] == pid), None)

# ---------- Pages ----------
@app.get("/", response_class=HTMLResponse)
async def home(
    request: Request,
    category: Optional[str] = None,
    search: Optional[str] = None,
):
    products = PRODUCTS
    if category and category != "All":
        products = [p for p in products if p["category"] == category]
    if search:
        products = [p for p in products if search.lower() in p["product_name"].lower()]
    categories = ["All"] + sorted(set(p["category"] for p in PRODUCTS))
    return templates.TemplateResponse("index.html", {
        "request": request,
        "products": products,
        "categories": categories,
        "selected_category": category or "All",
        "search": search or "",
        "cart_count": sum(CART.values()),
        "cart": CART,
    })


@app.get("/cart", response_class=HTMLResponse)
async def cart_page(request: Request):
    cart_items = []
    for pid, qty in CART.items():
        product = _get_product(pid)
        if product:
            cart_items.append({
                **product,
                "quantity": qty,
                "subtotal": round(product["price"] * qty, 2),
            })
    total = round(sum(i["subtotal"] for i in cart_items), 2)
    return templates.TemplateResponse("cart.html", {
        "request": request,
        "cart_items": cart_items,
        "total": total,
        "cart_count": sum(CART.values()),
    })


# ---------- API ----------
@app.get("/api/products")
async def get_products(category: Optional[str] = None, search: Optional[str] = None):
    products = PRODUCTS
    if category and category != "All":
        products = [p for p in products if p["category"] == category]
    if search:
        products = [p for p in products if search.lower() in p["product_name"].lower()]
    return {"products": products, "total": len(products)}


@app.post("/api/cart/add/{product_id}")
async def add_to_cart(product_id: int):
    product = _get_product(product_id)
    if not product:
        return {"error": "Product not found"}
    CART[product_id] = CART.get(product_id, 0) + 1
    return {
        "message": "Added to cart",
        "cart_count": sum(CART.values()),
        "product": product["product_name"],
    }


@app.delete("/api/cart/remove/{product_id}")
async def remove_from_cart(product_id: int):
    if product_id in CART:
        del CART[product_id]
    return {"message": "Removed from cart", "cart_count": sum(CART.values())}


@app.patch("/api/cart/update/{product_id}")
async def update_cart_quantity(product_id: int, delta: int = 1):
    """delta=+1 to increase, delta=-1 to decrease. Removes item when qty reaches 0."""
    if product_id not in CART:
        return {"error": "Item not in cart", "cart_count": sum(CART.values()), "quantity": 0}
    CART[product_id] = max(0, CART[product_id] + delta)
    if CART[product_id] == 0:
        del CART[product_id]
    return {
        "cart_count": sum(CART.values()),
        "quantity": CART.get(product_id, 0),
    }


@app.get("/api/cart")
async def get_cart():
    cart_items = []
    for pid, qty in CART.items():
        product = _get_product(pid)
        if product:
            cart_items.append({
                **product,
                "quantity": qty,
                "subtotal": round(product["price"] * qty, 2),
            })
    total = round(sum(i["subtotal"] for i in cart_items), 2)
    return {"items": cart_items, "total": total, "cart_count": sum(CART.values())}
