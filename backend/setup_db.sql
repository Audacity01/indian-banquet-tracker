-- Run this script in SQL Server Management Studio or sqlcmd
-- to create the database before starting the backend

-- Create Database
IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = 'IndianBanquetTracker')
BEGIN
    CREATE DATABASE IndianBanquetTracker;
END
GO

USE IndianBanquetTracker;
GO

-- Tables will be auto-created by SQLAlchemy on first run.
-- This script just ensures the database exists.

PRINT 'Database IndianBanquetTracker is ready.';
GO
