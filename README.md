# My-shop
The best shop in the world
# My Shop: Cozy Corner

Student: [your code]

My shop sells: Hoodies, caps, tote bags, and stickers.

## 1. Backend

### What is a backend?

The backend is the hidden part of the website that runs on a server. Users do not see the backend code directly, but it handles logic, checks data, talks to the database, and sends back what the user needs.

### What will the backend of my shop do? (3 things)

- Load the list of products and prices when someone visits the shop.
- Check if enough items are in stock before placing an order.
- Save a new order in the database and update the remaining stock.

### What is a request? Example from my shop.

A request is a message sent from the user's browser to the backend asking to do or get something. For example, when a customer clicks "Buy Now" on a hoodie, the browser sends a request with the user ID, product ID, and quantity.

### What is a response? Example from my shop.

A response is the reply the backend sends back to the browser after handling a request. For example, after saving the order, the backend sends back a confirmation message and order number so the page can show "Order placed."

### A user opens my shop page. What happens? (page -> backend -> database -> backend -> page)

1. The user opens the shop **page** in their browser.
2. The browser sends a request to the **backend** asking for available products.
3. The **backend** queries the **database** to read rows from `products`.
4. The **database** returns the product data to the **backend**.
5. The **backend** sends the data back so the **page** displays the items and prices to the user.

## 2. Database

![My database](database.png)

### What does each table store?

- `users`: Stores customer information such as `id`, `name`, and `email`.
- `products`: Stores item details such as `id`, `name`, `price`, and my extra column `stock` (how many items are left).
- `orders`: Stores each purchase, including who bought it (`user_id`), what they bought (`product_id`), and how many (`quantity`).

### What is a primary key? Example from my tables.

A primary key is a unique number that identifies each row so no two records mix up. In my `products` table, `id` is the primary key—even if two products have a similar name, each has a different `id`.

### How does the table orders connect users and products?

The `orders` table uses foreign keys (`user_id` and `product_id`) linked with `[ref: > ...]` to `users.id` and `products.id`. One user can place many orders, and one product can appear in many orders, while each row in `orders` records one specific purchase by one user for one product.
