from database.connection import databaseConfig


# tables creation function defination
def createTables():

    # database connection access
    db_config = databaseConfig()
    cursor = db_config.cursor()

    users_table_query = """
        CREATE TABLE IF NOT EXISTS USERS (
        USERID BIGINT AUTO_INCREMENT PRIMARY KEY,

        NAME VARCHAR(100) NOT NULL,
        EMAIL VARCHAR(150) NOT NULL UNIQUE,
        PHONE_NUMBER VARCHAR(15) UNIQUE,

        PASSWORD VARCHAR(255) NOT NULL,

        PROFILE_IMAGE VARCHAR(255),   -- image path or URL

        ROLE ENUM('admin','user') DEFAULT 'admin',
        STATUS TINYINT(1) DEFAULT 1,

        CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UPDATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ON UPDATE CURRENT_TIMESTAMP
    );"""


    cursor.execute(users_table_query)

    products_table_query = """
        CREATE TABLE IF NOT EXISTS PRODUCTS (
        PRODUCTID BIGINT AUTO_INCREMENT PRIMARY KEY,

        NAME VARCHAR(150) NOT NULL,
        DESCRIPTION TEXT,

        CATEGORY varchar(100) NOT NULL,

        IMAGE_URL VARCHAR(255),   -- image path or CDN URL

        PRICE DECIMAL(10,2) NOT NULL CHECK (PRICE >= 0),
        STOCK INT DEFAULT 0 CHECK (STOCK >= 0),

        ACTIVE TINYINT(1) DEFAULT 1,

        CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UPDATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ON UPDATE CURRENT_TIMESTAMP
    );"""
    
    cursor.execute(products_table_query)
    # categories_table_query = """
    #     CREATE TABLE IF NOT EXISTS CATEGORIES (
    #     CATEGORY_ID BIGINT AUTO_INCREMENT PRIMARY KEY,
    #     CATEGORY_NAME VARCHAR(100) UNIQUE NOT NULL,
    #     ACTIVE TINYINT(1) DEFAULT 1
    # );
    # """
    # cursor.execute(categories_table_query)



    orders_table_query = """
        CREATE TABLE IF NOT EXISTS ORDERS (
    ID BIGINT AUTO_INCREMENT PRIMARY KEY,

    ORDER_ID BIGINT NOT NULL,          -- Same for all items in one order
    USER_ID BIGINT NOT NULL,

    PRODUCT_ID BIGINT NOT NULL,
    PRODUCT_NAME VARCHAR(100) NOT NULL,   -- snapshot at order time
    PRODUCT_PRICE DECIMAL(10,2) NOT NULL,
    QUANTITY INT NOT NULL DEFAULT 1,
    TOTAL_PRICE DECIMAL(12,2) GENERATED ALWAYS AS (PRODUCT_PRICE * QUANTITY) STORED,
    ORDER_STATUS ENUM('PENDING','DELIVERED', 'CANCELLED') DEFAULT 'PENDING',
    PAYMENT_METHOD ENUM('COD','UPI','CARD','NETBANKING'),
    PAYMENT_STATUS ENUM('PENDING','SUCCESS','FAILED') DEFAULT 'PENDING',
    CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UPDATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP
    );"""
    cursor.execute(orders_table_query)
    cursor.close()
    db_config.close()