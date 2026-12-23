-- Local demo account only. Change the password anywhere else.
CREATE USER IF NOT EXISTS 'shopsphere'@'localhost' IDENTIFIED BY 'shopsphere';
GRANT ALL ON ShopSphere_Ecommerce_DB.* TO 'shopsphere'@'localhost';
GRANT ALL ON ShopSphere_Test.* TO 'shopsphere'@'localhost';
