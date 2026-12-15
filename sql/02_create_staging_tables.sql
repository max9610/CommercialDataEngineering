USE CommercialDataEngineering;
GO

IF OBJECT_ID('staging.Products', 'U') IS NULL
BEGIN
    CREATE TABLE staging.Products (
        ProductID INT PRIMARY KEY,
        ProductName NVARCHAR(255) NOT NULL,
        Category NVARCHAR(100) NOT NULL,
        Brand NVARCHAR(150) NOT NULL,
        ListPrice DECIMAL(18,2) NOT NULL,
        Stock INT NOT NULL,
        Rating DECIMAL(4,2) NOT NULL
    );
END;
GO
IF OBJECT_ID('staging.Customers', 'U') IS NULL
BEGIN
    CREATE TABLE staging.Customers (
        CustomerID INT PRIMARY KEY,
        CustomerName NVARCHAR(255) NOT NULL,
        Age INT NOT NULL,
        Gender NVARCHAR(20) NOT NULL,
        City NVARCHAR(100) NOT NULL,
        State NVARCHAR(100) NOT NULL,
        Country NVARCHAR(100) NOT NULL
    );
END;
GO
IF OBJECT_ID('staging.Carts', 'U') IS NULL
BEGIN
    CREATE TABLE staging.Carts (
        CartID INT PRIMARY KEY,
        GrossTotal DECIMAL(18,2) NOT NULL,
        NetTotal DECIMAL(18,2) NOT NULL,
        CustomerID INT NOT NULL,
        TotalProducts INT NOT NULL,
        TotalQuantity INT NOT NULL,

        CONSTRAINT FK_Carts_Customers
            FOREIGN KEY (CustomerID)
            REFERENCES staging.Customers(CustomerID)
    );
END;
GO
IF OBJECT_ID('staging.CartDetails', 'U') IS NULL
BEGIN
    CREATE TABLE staging.CartDetails (
        CartID INT NOT NULL,
        LineNumber INT NOT NULL,
        ProductID INT NOT NULL,
        Quantity INT NOT NULL,
        UnitPrice DECIMAL(18,2) NOT NULL,
        GrossSales DECIMAL(18,2) NOT NULL,
        DiscountPercentage DECIMAL(5,2) NOT NULL,
        NetSales DECIMAL(18,2) NOT NULL,

        CONSTRAINT PK_CartDetails
            PRIMARY KEY (CartID, LineNumber),

        CONSTRAINT FK_CartDetails_Carts
            FOREIGN KEY (CartID)
            REFERENCES staging.Carts(CartID),

        CONSTRAINT FK_CartDetails_Products
            FOREIGN KEY (ProductID)
            REFERENCES staging.Products(ProductID)
    );
END;
GO
