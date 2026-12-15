USE CommercialDataEngineering;
GO

SELECT 'Products' AS TableName, COUNT(*) AS TotalRows
FROM staging.Products

UNION ALL

SELECT 'Customers', COUNT(*)
FROM staging.Customers

UNION ALL

SELECT 'Carts', COUNT(*)
FROM staging.Carts

UNION ALL

SELECT 'CartDetails', COUNT(*)
FROM staging.CartDetails;


SELECT
    'Header' AS DataSource,
    SUM(GrossTotal) AS GrossTotal,
    SUM(NetTotal) AS NetTotal,
    SUM(TotalQuantity) AS TotalQuantity,
    SUM(TotalProducts) AS TotalLines
FROM staging.Carts

UNION ALL

SELECT
    'Detail',
    SUM(GrossSales),
    SUM(NetSales),
    SUM(Quantity),
    COUNT(*)
FROM staging.CartDetails;

WITH DetailTotals AS (
    SELECT
        CartID,
        SUM(GrossSales) AS GrossTotal,
        SUM(NetSales) AS NetTotal,
        SUM(Quantity) AS TotalQuantity,
        COUNT(*) AS TotalLines
    FROM staging.CartDetails
    GROUP BY CartID
)

SELECT
    c.CartID,
    c.GrossTotal - d.GrossTotal AS GrossDifference,
    c.NetTotal - d.NetTotal AS NetDifference,
    c.TotalQuantity - d.TotalQuantity AS QuantityDifference,
    c.TotalProducts - d.TotalLines AS LineDifference

FROM staging.Carts c

LEFT JOIN DetailTotals d
    ON c.CartID = d.CartID

WHERE
    d.CartID IS NULL
    OR ABS(c.GrossTotal - d.GrossTotal) > 0.01
    OR ABS(c.NetTotal - d.NetTotal) > 0.01
    OR c.TotalQuantity <> d.TotalQuantity
    OR c.TotalProducts <> d.TotalLines;