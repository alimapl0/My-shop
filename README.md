# My Shop: STRIKER

Student: [your code]

My shop sells football jerseys for clubs, national teams and retro fans.

## 1. Backend

### What is a backend?

The backend is the part of a website that runs on the server. Users do not see it. It receives requests from the page, checks the data, saves or reads information in the database, and sends a response back to the page.

My backend is a Python server with Flask. It keeps the data in a SQL database: a SQLite database file (`data/shop.db`). Python has the `sqlite3` module built in, so the database needs no extra server.

### What will the backend of my shop do? (3 things)

- Show the list of jerseys with their prices on the page (`GET /api/products`).
- Save a new customer in the `users` table (`POST /api/users`).
- Save a new order in the `orders` table, check the stock, and lower the stock by the quantity the customer bought (`POST /api/orders`).

### What is a request? Example from my shop.

A request is a message that the page or an app sends to the backend and asks for something. Example: the page sends `GET /api/products` to the backend: "Give me all jerseys with their name, team and price."

Another example: a customer buys 2 Volt Strike jerseys. The page sends `POST /api/orders` with `{ "user_id": 1, "product_id": 2, "quantity": 2 }`.

### What is a response? Example from my shop.

A response is the answer that the backend sends back. Example: for `GET /api/products`, the backend reads the `products` table and sends back a list in JSON:

```json
[{ "id": 1, "name": "Crimson Stripes Home Kit", "team": "Crimson FC", "price_usd": "$89.99", "stock": 25 }]
```

For an order, the backend sends back the new order and the stock left: `{ "id": 1, "total_usd": "$189.98", "stock_left": 38 }`.

### A user opens my shop page. What happens? (page → backend → database → backend → page)

1. The user opens the page. The Python backend sends the HTML and CSS files, and the page shows the jerseys.
2. When the page asks for the products, it sends a request to the backend: `GET /api/products`.
3. The backend asks the database to read all rows from the `products` table.
4. The database finds the products and sends them to the backend.
5. The backend sends the data back to the page as a response in JSON, and the page can show the names and prices.

When a customer buys a jersey: the page sends `POST /api/orders` → the backend checks the user and the stock → the backend writes the order in `orders` and lowers `stock` in `products` → the database saves it → the backend sends the order back to the page.

## 2. Database

![My database](database.png)

### What does each table store?

- `users` stores the customers of the shop: name, email and password.
- `products` stores the jerseys of the shop: name, price, team, size and stock.
- `orders` stores each purchase: which user bought which product and how many.

Note: `price` is a whole number in cents, so $89.99 is stored as `8999`.

### What is a primary key? Example from my tables.

A primary key is a column with a different number for every row. It helps find one row fast. Example: `products.id`. The Crimson Stripes Home Kit can have id 1, and the Volt Strike can have id 2.

### How does the table orders connect users and products?

`orders` has two links. `user_id` is a link to `users.id` and shows who bought. `product_id` is a link to `products.id` and shows what was bought. The `quantity` column shows how many. So one order row connects one user with one product.

## dbdiagram.io code

Paste this code into [dbdiagram.io](https://dbdiagram.io) to get the same diagram:

```dbml
Table users {
  id integer [primary key]
  name text
  email text
  password text
}

Table products {
  id integer [primary key]
  name text
  price integer
  team text
  size text
  stock integer
}

Table orders {
  id integer [primary key]
  user_id integer [ref: > users.id]
  product_id integer [ref: > products.id]
  quantity integer
  order_date text
}
```

## Shop website (HTML + CSS)

- `index.html` — home page with the big hero, categories and the 6 new jerseys.
- `catalogue.html` — all jerseys from the database. Search by name or team, filter by team, sort by price.
- `login.html` — login form.
- `register.html` — register form.
- `styles.css` — all the design, light and dark theme.
- `app.js` — small script for the theme toggle, the login and register forms, the login name in the header, and the catalogue.

Jersey images are in `assets/`. Pages use only HTML, CSS and one small JS file. No framework.

### Login, register and dark theme

- Register sends `POST /api/register` and makes a row in the `users` table.
- Login sends `POST /api/login`. The backend checks the password and sends back the user.
- The password is never saved as plain text. The backend saves a salt and a hash (made with `hashlib.scrypt`).
- The browser keeps the logged-in user in `localStorage`, so the header shows "Hi, name" on every page. Log out clears it.
- The moon / sun button in the header switches between white and dark theme. The choice is saved in `localStorage`.

## Backend files (Python)

- `app.py` — the Flask server and the API routes.
- `database.py` — opens the SQLite database and fills `products` the first time.
- `schema.sql` — the three tables.
- `seed.py` — resets the database and puts the 6 jerseys back.
- `requirements.txt` — the Python package list (Flask).

### How to run

Needs Python 3.10 or newer.

```bash
pip install -r requirements.txt
python app.py
```

Open `http://localhost:3000`. Run `python seed.py` to reset the database.

### API routes

| Method | Route | What it does |
| --- | --- | --- |
| GET | `/api/products` | List all jerseys. Optional `?search=` and `?team=` |
| GET | `/api/products/:id` | One jersey |
| POST | `/api/register` | Make a user: `{ name, email, password }` (also `/api/users`) |
| POST | `/api/login` | Check the email and password. Returns the user |
| POST | `/api/orders` | Make an order: `{ user_id, product_id, quantity }` |
| GET | `/api/orders` | List orders. Optional `?user_id=` |
| GET | `/api/health` | Check that the server is on |
