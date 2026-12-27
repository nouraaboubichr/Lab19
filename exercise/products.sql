CREATE TABLE IF NOT EXISTS products (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  price DECIMAL(10,2) NOT NULL
);
INSERT INTO products(name,price) VALUES ('Clavier',100.00),('Souris',50.00);
SELECT * FROM products;
