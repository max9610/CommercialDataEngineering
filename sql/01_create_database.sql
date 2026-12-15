USE master;
GO

IF DB_ID('CommercialDataEngineering') IS NULL
BEGIN
    CREATE DATABASE CommercialDataEngineering;
END;
GO

USE CommercialDataEngineering;
GO

IF SCHEMA_ID('staging') IS NULL
BEGIN
    EXEC('CREATE SCHEMA staging AUTHORIZATION dbo;');
END;
GO
