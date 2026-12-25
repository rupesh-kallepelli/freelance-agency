# Architecture outline: Bakery pre-orders

FICTIONAL EXAMPLE

Choice: one static page with plain HTML, CSS and JavaScript. It prepares an email in the customer's own mail app.

| Option | Fit | Monthly cost | Decision |
| :- | :- | :- | :- |
| Static page and customer's mail app | Meets every requirement, stores nothing | 0 on the client's existing hosting (assumption) | Chosen |
| Page with server and database | Adds a customer database the client does not want | Hosting needed | Rejected |
| Online shop product | Payment and accounts are out of scope | Subscription | Rejected |

Main risk: some customers have no mail app. The page therefore shows the order text as well.
The choice would change if the client wants payment or automatic confirmation.
