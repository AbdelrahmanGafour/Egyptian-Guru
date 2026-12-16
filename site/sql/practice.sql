-- قاعدة بيانات التدريب: محل صغير (عملاء، موظفين، منتجات، طلبات)
DROP DATABASE IF EXISTS shop;
CREATE DATABASE shop CHARACTER SET utf8mb4;
USE shop;

CREATE TABLE customers (
  id        INT PRIMARY KEY AUTO_INCREMENT,
  name      VARCHAR(60) NOT NULL,
  city      VARCHAR(30) NOT NULL,
  email     VARCHAR(100),
  joined_on DATE NOT NULL
);
CREATE TABLE employees (
  id         INT PRIMARY KEY AUTO_INCREMENT,
  name       VARCHAR(60) NOT NULL,
  dept       VARCHAR(30) NOT NULL,
  salary     INT NOT NULL,
  manager_id INT,
  hired_on   DATE NOT NULL,
  FOREIGN KEY (manager_id) REFERENCES employees(id)
);
CREATE TABLE categories (
  id        INT PRIMARY KEY,
  name      VARCHAR(40) NOT NULL,
  parent_id INT,
  FOREIGN KEY (parent_id) REFERENCES categories(id)
);
CREATE TABLE products (
  id          INT PRIMARY KEY AUTO_INCREMENT,
  name        VARCHAR(60) NOT NULL,
  category_id INT NOT NULL,
  price       DECIMAL(10,2) NOT NULL,
  stock       INT NOT NULL DEFAULT 0,
  FOREIGN KEY (category_id) REFERENCES categories(id)
);
CREATE TABLE orders (
  id          INT PRIMARY KEY AUTO_INCREMENT,
  customer_id INT NOT NULL,
  employee_id INT,
  ordered_on  DATE NOT NULL,
  status      VARCHAR(12) NOT NULL DEFAULT 'pending',
  FOREIGN KEY (customer_id) REFERENCES customers(id),
  FOREIGN KEY (employee_id) REFERENCES employees(id)
);
CREATE TABLE order_items (
  order_id   INT NOT NULL,
  product_id INT NOT NULL,
  qty        INT NOT NULL,
  unit_price DECIMAL(10,2) NOT NULL,
  PRIMARY KEY (order_id, product_id),
  FOREIGN KEY (order_id) REFERENCES orders(id),
  FOREIGN KEY (product_id) REFERENCES products(id)
);
CREATE TABLE accounts (
  id      INT PRIMARY KEY,
  owner   VARCHAR(40) NOT NULL,
  balance DECIMAL(10,2) NOT NULL CHECK (balance >= 0)
);
CREATE TABLE product_specs (
  product_id INT PRIMARY KEY,
  specs      JSON NOT NULL,
  FOREIGN KEY (product_id) REFERENCES products(id)
);

INSERT INTO customers (id, name, city, email, joined_on) VALUES
(1,'Ahmed Ali','Cairo','ahmed@example.com','2025-01-10'),
(2,'Mona Adel','Giza','mona@example.com','2025-02-03'),
(3,'Omar Samy','Alex',NULL,'2025-03-15'),
(4,'Sara Nabil','Cairo','sara@example.com','2025-05-20'),
(5,'Youssef Hany','Mansoura','youssef@example.com','2025-07-01'),
(6,'Nour Emad','Alex','nour@example.com','2025-09-12'),
(7,'Karim Fathy','Cairo',NULL,'2025-11-30'),
(8,'Laila Magdy','Giza','laila@example.com','2026-01-18');

INSERT INTO employees (id, name, dept, salary, manager_id, hired_on) VALUES
(1,'Hala Mostafa','Management',40000,NULL,'2019-04-01'),
(2,'Tarek Said','Sales',25000,1,'2020-06-15'),
(3,'Dina Kamal','Sales',15000,2,'2022-02-01'),
(4,'Mahmoud Reda','Sales',14000,2,'2023-08-20'),
(5,'Rania Fouad','IT',28000,1,'2020-01-10'),
(6,'Hassan Zaki','IT',18000,5,'2021-11-05'),
(7,'Salma Ashraf','IT',18000,5,'2024-03-17'),
(8,'Amr Lotfy','Support',11000,1,'2025-05-09');

INSERT INTO categories (id, name, parent_id) VALUES
(1,'Electronics',NULL),(2,'Computers',1),(3,'Laptops',2),(4,'Accessories',2),
(5,'Phones',1),(6,'Furniture',NULL),(7,'Chairs',6);

INSERT INTO products (id, name, category_id, price, stock) VALUES
(1,'Laptop Pro 14',3,42000,5),(2,'Laptop Air 13',3,31000,8),(3,'Wireless Mouse',4,450,60),
(4,'Mech Keyboard',4,1800,25),(5,'Phone X',5,17000,12),(6,'Phone Lite',5,7500,0),
(7,'Office Chair',7,3200,10),(8,'USB-C Hub',4,950,40),(9,'Gaming Chair',7,6800,3),
(10,'Webcam HD',4,1200,15);

INSERT INTO orders (id, customer_id, employee_id, ordered_on, status) VALUES
(101,1,3,'2026-01-05','paid'),(102,2,4,'2026-01-12','paid'),(103,1,3,'2026-02-02','paid'),
(104,3,NULL,'2026-02-14','cancelled'),(105,4,4,'2026-02-20','paid'),(106,5,3,'2026-03-03','pending'),
(107,1,4,'2026-03-15','paid'),(108,6,3,'2026-03-28','paid'),(109,2,NULL,'2026-04-02','pending'),
(110,7,4,'2026-04-10','paid'),(111,3,3,'2026-04-21','paid'),(112,4,4,'2026-05-06','paid');

INSERT INTO order_items (order_id, product_id, qty, unit_price) VALUES
(101,3,2,450),(101,4,1,1800),(102,5,1,17000),(103,1,1,42000),(103,8,1,950),(104,7,2,3200),
(105,2,1,31000),(105,3,1,450),(106,6,1,7500),(107,9,1,6800),(107,7,1,3200),(108,4,2,1800),
(108,8,3,950),(109,3,5,450),(110,5,2,17000),(111,2,1,31000),(112,8,2,950),(112,3,1,450);

INSERT INTO accounts (id, owner, balance) VALUES (1,'Ahmed',5000),(2,'Mona',1000);

INSERT INTO product_specs (product_id, specs) VALUES
(1,'{"ram": 16, "storage": 512, "colors": ["silver", "gray"]}'),
(2,'{"ram": 8, "storage": 256, "colors": ["silver"]}'),
(5,'{"ram": 8, "storage": 128, "colors": ["black", "blue"]}');
