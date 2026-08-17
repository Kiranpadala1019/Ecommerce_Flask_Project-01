from database.connection import databaseConfig

# get products based on category
def getProductsByCategory(category_name, min_price, max_price,sort):
    # database accesss
    db_config = databaseConfig()
    cursor = db_config.cursor(dictionary=True)
    query = "SELECT * FROM PRODUCTS WHERE category=%s AND ACTIVE=1"
    params = [category_name]

    # Price filter
    if min_price:
        query += " AND PRICE >= %s"
        params.append(min_price)

    if max_price:
        query += " AND PRICE <= %s"
        params.append(max_price)

    # Sorting
    if sort == "low":
        query += " ORDER BY PRICE ASC"
    elif sort == "high":
        query += " ORDER BY PRICE DESC"
    else:
        query += " ORDER BY PRODUCTID DESC"

    cursor.execute(query, tuple(params))
    products = cursor.fetchall()
    cursor.close()
    db_config.close()
    return products