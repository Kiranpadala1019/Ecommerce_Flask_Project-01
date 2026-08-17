from flask import (
    Flask,
    render_template,
    redirect,
    url_for,
    request,
    make_response,
    flash,
    send_from_directory
)

import jwt

from datetime import datetime, timedelta, timezone
from functools import wraps

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from werkzeug.utils import secure_filename

import os
import uuid


# ============================================================
# DATABASE IMPORTS
# ============================================================

from database.tables import createTables

from database.utility import (
    checkUserExists,
    addUser,
    getUserDetails,
    getCatagoriesFromDB,
    getProductsFromDB,
    addProductToDB,
    usersDetails,
    getUserDetailsByID,
    updateAdminProfile,
    getProductDetailsByID,
    updateProductInfo,
    updateProductStatus,
    viewUserByAdmin
)

from database.userUtility import getProductsByCategory


# ============================================================
# APPLICATION
# ============================================================

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY",
    "change-this-secret-key-to-a-long-random-secret-32-chars"
)


# ============================================================
# BASE DIRECTORIES
# ============================================================

BASE_DIR = os.path.abspath(
    os.path.dirname(__file__)
)

STATIC_FOLDER = os.path.join(
    BASE_DIR,
    "static"
)

UPLOAD_FOLDER = os.path.join(
    STATIC_FOLDER,
    "uploads"
)

PROFILE_UPLOAD_FOLDER = os.path.join(
    UPLOAD_FOLDER,
    "profile"
)

PRODUCT_UPLOAD_FOLDER = os.path.join(
    UPLOAD_FOLDER,
    "products"
)


# ============================================================
# FLASK CONFIGURATION
# ============================================================

app.config["PROFILE_UPLOAD_FOLDER"] = PROFILE_UPLOAD_FOLDER
app.config["PRODUCT_UPLOAD_FOLDER"] = PRODUCT_UPLOAD_FOLDER

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


# ============================================================
# ALLOWED IMAGE EXTENSIONS
# ============================================================

ALLOWED_EXTENSIONS = {
    "png",
    "jpg",
    "jpeg",
    "webp"
}


def allowed_file(filename):
    if not filename:
        return False

    if "." not in filename:
        return False

    extension = filename.rsplit(
        ".",
        1
    )[1].lower()

    return extension in ALLOWED_EXTENSIONS


# ============================================================
# CREATE UPLOAD DIRECTORIES
# ============================================================

os.makedirs(
    PROFILE_UPLOAD_FOLDER,
    exist_ok=True
)

os.makedirs(
    PRODUCT_UPLOAD_FOLDER,
    exist_ok=True
)


# ============================================================
# PRODUCT IMAGE PATH NORMALIZATION
# ============================================================

def normalize_product_image_path(image_path):
    """
    Converts any supported image path into:

        uploads/products/filename.jpg

    Supported values:

        filename.jpg

        uploads/products/filename.jpg

        /uploads/products/filename.jpg

        static/uploads/products/filename.jpg

        /static/uploads/products/filename.jpg

        C:/project/static/uploads/products/filename.jpg

        C:\\project\\static\\uploads\\products\\filename.jpg
    """

    if image_path is None:
        return None

    image_path = str(image_path).strip()

    if not image_path:
        return None

    # Convert Windows backslashes
    image_path = image_path.replace("\\", "/")

    # Remove leading /
    image_path = image_path.lstrip("/")

    # --------------------------------------------------------
    # Remove static/
    # --------------------------------------------------------

    if image_path.startswith("static/"):
        image_path = image_path[len("static/"):]

    # --------------------------------------------------------
    # Find uploads/products anywhere in the path
    # --------------------------------------------------------

    marker = "uploads/products/"

    if marker in image_path:

        filename = image_path.split(
            marker,
            1
        )[1]

        filename = os.path.basename(
            filename
        )

        if filename:
            return (
                "uploads/products/"
                + filename
            )

        return None

    # --------------------------------------------------------
    # If only filename was stored
    # --------------------------------------------------------

    filename = os.path.basename(
        image_path
    )

    if not filename:
        return None

    return (
        "uploads/products/"
        + filename
    )


# ============================================================
# GET PHYSICAL PRODUCT IMAGE PATH
# ============================================================

def get_product_image_file_path(image_path):

    normalized = normalize_product_image_path(
        image_path
    )

    if not normalized:
        return None

    filename = os.path.basename(
        normalized
    )

    if not filename:
        return None

    return os.path.join(
        PRODUCT_UPLOAD_FOLDER,
        filename
    )


# ============================================================
# CHECK PRODUCT IMAGE EXISTS
# ============================================================

def product_image_exists(image_path):

    file_path = get_product_image_file_path(
        image_path
    )

    if not file_path:
        return False

    return os.path.isfile(
        file_path
    )


# ============================================================
# CREATE PRODUCT IMAGE URL
# ============================================================

def product_image_url(image_path):
    """
    Returns:

        /static/uploads/products/filename.jpg

    only when the image actually exists.
    """

    normalized = normalize_product_image_path(
        image_path
    )

    if not normalized:
        return None

    if not product_image_exists(
        normalized
    ):
        return None

    return url_for(
        "static",
        filename=normalized
    )


# ============================================================
# PREPARE SINGLE PRODUCT
# ============================================================

def prepare_product(product):

    if not product:
        return product

    try:
        image_url = product.get(
            "IMAGE_URL"
        )
    except AttributeError:
        return product

    try:

        image_src = product_image_url(
            image_url
        )

        # ----------------------------------------------------
        # IMAGE_SRC is what templates should use
        # ----------------------------------------------------

        product["IMAGE_SRC"] = image_src

    except Exception as e:

        print(
            "PRODUCT IMAGE ERROR:",
            e
        )

        product["IMAGE_SRC"] = None

    return product


# ============================================================
# PREPARE ALL PRODUCTS
# ============================================================

def prepare_products(products):

    if not products:
        return []

    prepared_products = []

    for product in products:

        try:

            prepared_product = prepare_product(
                product
            )

            prepared_products.append(
                prepared_product
            )

        except Exception as e:

            print(
                "PRODUCT PREPARATION ERROR:",
                e
            )

            prepared_products.append(
                product
            )

    return prepared_products


# ============================================================
# PRODUCT IMAGE DEBUG
# ============================================================

def print_product_image_debug(product):

    if not product:
        return

    try:
        image_value = product.get(
            "IMAGE_URL"
        )
    except AttributeError:
        return

    normalized = normalize_product_image_path(
        image_value
    )

    physical_path = get_product_image_file_path(
        image_value
    )

    image_exists = product_image_exists(
        image_value
    )

    image_url = product_image_url(
        image_value
    )

    print(
        "=================================================="
    )

    print(
        "PRODUCT:",
        product.get("NAME")
    )

    print(
        "DATABASE IMAGE_URL:",
        image_value
    )

    print(
        "NORMALIZED IMAGE:",
        normalized
    )

    print(
        "PHYSICAL IMAGE PATH:",
        physical_path
    )

    print(
        "IMAGE EXISTS:",
        image_exists
    )

    print(
        "IMAGE_SRC:",
        image_url
    )

    print(
        "=================================================="
    )


# ============================================================
# DIRECT PRODUCT IMAGE ROUTE
# ============================================================

@app.route(
    "/uploads/products/<path:filename>"
)
def uploaded_product_image(filename):

    return send_from_directory(
        PRODUCT_UPLOAD_FOLDER,
        filename
    )


# ============================================================
# JWT DECORATOR
# ============================================================

def token_required(role=None):

    def decorator(function):

        @wraps(function)
        def wrapper(*args, **kwargs):

            token = request.cookies.get(
                "token"
            )

            if not token:

                flash(
                    "Please login first.",
                    "warning"
                )

                return redirect(
                    url_for("login")
                )

            try:

                data = jwt.decode(
                    token,
                    app.config["SECRET_KEY"],
                    algorithms=["HS256"]
                )

            except jwt.ExpiredSignatureError:

                flash(
                    "Your session has expired. Please login again.",
                    "warning"
                )

                return redirect(
                    url_for("login")
                )

            except jwt.InvalidTokenError:

                flash(
                    "Invalid session. Please login again.",
                    "danger"
                )

                return redirect(
                    url_for("login")
                )

            if role:

                if data.get("role") != role:

                    return (
                        "Unauthorized access",
                        403
                    )

            return function(
                *args,
                **kwargs
            )

        return wrapper

    return decorator


# ============================================================
# GET USER FROM TOKEN
# ============================================================

def getUserByToken():

    token = request.cookies.get(
        "token"
    )

    if not token:
        return None

    try:

        data = jwt.decode(
            token,
            app.config["SECRET_KEY"],
            algorithms=["HS256"]
        )

        userid = data.get(
            "userid"
        )

        if not userid:
            return None

        return getUserDetailsByID(
            userid=userid
        )

    except (
        jwt.ExpiredSignatureError,
        jwt.InvalidTokenError
    ):

        return None


# ============================================================
# HOME
# ============================================================

@app.route("/")
def index():

    return render_template(
        "index.html"
    )


# ============================================================
# LOGIN
# ============================================================

@app.route(
    "/login",
    methods=["GET", "POST"]
)
def login():

    if request.method == "POST":

        username = request.form.get(
            "email",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        )

        if not username or not password:

            flash(
                "Email and password are required.",
                "warning"
            )

            return redirect(
                url_for("login")
            )

        data = getUserDetails(
            email=username
        )

        print(
            "LOGIN USER:",
            data
        )

        if data:

            stored_password = data.get(
                "password"
            )

            if (
                stored_password
                and check_password_hash(
                    stored_password,
                    password
                )
            ):

                exp_time = (
                    datetime.now(
                        timezone.utc
                    )
                    + timedelta(hours=2)
                )

                token = jwt.encode(
                    {
                        "userid": data["userid"],
                        "role": data["role"],
                        "exp": exp_time
                    },
                    app.config["SECRET_KEY"],
                    algorithm="HS256"
                )

                if data["role"] == "admin":

                    destination = url_for(
                        "admin"
                    )

                else:

                    destination = url_for(
                        "user_home"
                    )

                response = make_response(
                    redirect(destination)
                )

                response.set_cookie(
                    "token",
                    token,
                    httponly=True,
                    secure=False,
                    samesite="Lax",
                    max_age=7200
                )

                return response

        flash(
            "User Credentials incorrect",
            "danger"
        )

        return redirect(
            url_for("login")
        )

    return render_template(
        "auth/login.html"
    )


# ============================================================
# REGISTER
# ============================================================

@app.route(
    "/register",
    methods=["GET", "POST"]
)
def register():

    if request.method == "POST":

        name = request.form.get(
            "name",
            ""
        ).strip()

        email = request.form.get(
            "email",
            ""
        ).strip()

        phone = request.form.get(
            "phone",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        )

        profile_image = request.files.get(
            "profile_image"
        )

        if (
            not name
            or not email
            or not phone
            or not password
        ):

            flash(
                "All required fields must be filled.",
                "warning"
            )

            return redirect(
                url_for("register")
            )

        if checkUserExists(
            email=email
        ):

            flash(
                "Email already registered.",
                "warning"
            )

            return redirect(
                url_for("register")
            )

        hashed_password = generate_password_hash(
            password
        )

        image_path = None

        if (
            profile_image
            and profile_image.filename
        ):

            if not allowed_file(
                profile_image.filename
            ):

                flash(
                    "Invalid image format.",
                    "danger"
                )

                return redirect(
                    url_for("register")
                )

            filename = (
                str(uuid.uuid4())
                + "_"
                + secure_filename(
                    profile_image.filename
                )
            )

            save_path = os.path.join(
                PROFILE_UPLOAD_FOLDER,
                filename
            )

            profile_image.save(
                save_path
            )

            image_path = (
                "uploads/profile/"
                + filename
            )

        addUser(
            name=name,
            email=email,
            phone_number=phone,
            password=hashed_password,
            profile_image=image_path
        )

        flash(
            "Registration successful. Please login.",
            "success"
        )

        return redirect(
            url_for("login")
        )

    return render_template(
        "auth/register.html"
    )


# ============================================================
# FORGOT PASSWORD
# ============================================================

@app.route("/forgotpassword")
def forgotpassword():

    return "Forgot Password Page"


# ============================================================
# ADMIN DASHBOARD
# ============================================================

@app.route("/admin")
@token_required(role="admin")
def admin():

    from database.connection import databaseConfig

    db = databaseConfig()
    cursor = db.cursor()

    try:

        cursor.execute(
            "SELECT COUNT(*) FROM products"
        )

        total_products = cursor.fetchone()[0]

        cursor.execute(
            """
            SELECT COUNT(DISTINCT ORDER_ID)
            FROM orders
            """
        )

        total_orders = cursor.fetchone()[0]

        cursor.execute(
            """
            SELECT COUNT(DISTINCT ORDER_ID)
            FROM orders
            WHERE ORDER_STATUS = 'PENDING'
            """
        )

        pending_orders = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM users"
        )

        total_users = cursor.fetchone()[0]

    finally:

        cursor.close()
        db.close()

    return render_template(
        "admin/dashboard.html",
        total_products=total_products,
        total_orders=total_orders,
        pending_orders=pending_orders,
        total_users=total_users
    )


# ============================================================
# ADMIN PRODUCTS
# ============================================================

@app.route("/admin/products")
@token_required(role="admin")
def adminproducts():

    categories = getCatagoriesFromDB()

    product_name = request.args.get(
        "name",
        ""
    ).strip()

    category = request.args.get(
        "category",
        ""
    ).strip()

    status = request.args.get(
        "status",
        ""
    ).strip()

    products = getProductsFromDB(
        name=product_name,
        category=category,
        status=status
    )

    # ========================================================
    # IMPORTANT
    # Prepare IMAGE_SRC here.
    # ========================================================

    products = prepare_products(
        products
    )

    # ========================================================
    # DEBUG
    # ========================================================

    for product in products:

        print_product_image_debug(
            product
        )

    return render_template(
        "admin/products.html",
        categories=categories,
        products=products
    )


# ============================================================
# ADD PRODUCT
# ============================================================

@app.route(
    "/admin/addproduct",
    methods=["GET", "POST"]
)
@token_required(role="admin")
def adminaddproduct():

    if request.method == "POST":

        name = request.form.get(
            "name",
            ""
        ).strip()

        description = request.form.get(
            "description",
            ""
        ).strip()

        category = request.form.get(
            "category",
            ""
        ).strip()

        new_category = request.form.get(
            "new_category",
            ""
        ).strip()

        active = request.form.get(
            "active",
            "1"
        )

        price = request.form.get(
            "price",
            ""
        ).strip()

        stock = request.form.get(
            "stock",
            "0"
        ).strip()

        image = request.files.get(
            "image"
        )

        # ----------------------------------------------------
        # VALIDATE NAME
        # ----------------------------------------------------

        if not name:

            flash(
                "Product name is required.",
                "warning"
            )

            return redirect(
                url_for("adminaddproduct")
            )

        # ----------------------------------------------------
        # VALIDATE PRICE
        # ----------------------------------------------------

        if not price:

            flash(
                "Product price is required.",
                "warning"
            )

            return redirect(
                url_for("adminaddproduct")
            )

        try:

            price_value = float(
                price
            )

            if price_value < 0:
                raise ValueError

        except (
            ValueError,
            TypeError
        ):

            flash(
                "Please enter a valid product price.",
                "warning"
            )

            return redirect(
                url_for("adminaddproduct")
            )

        # ----------------------------------------------------
        # VALIDATE STOCK
        # ----------------------------------------------------

        try:

            stock_value = int(
                stock or 0
            )

            if stock_value < 0:
                raise ValueError

        except (
            ValueError,
            TypeError
        ):

            flash(
                "Stock must be a valid non-negative number.",
                "warning"
            )

            return redirect(
                url_for("adminaddproduct")
            )

        # ----------------------------------------------------
        # CATEGORY
        # ----------------------------------------------------

        if category == "new":

            if not new_category:

                flash(
                    "Please enter a new category.",
                    "warning"
                )

                return redirect(
                    url_for("adminaddproduct")
                )

            category = new_category

        if not category:

            flash(
                "Please select a category.",
                "warning"
            )

            return redirect(
                url_for("adminaddproduct")
            )

        # ----------------------------------------------------
        # ACTIVE
        # ----------------------------------------------------

        active_value = (
            1
            if str(active) == "1"
            else 0
        )

        # ----------------------------------------------------
        # PRODUCT IMAGE
        # ----------------------------------------------------

        image_path = None

        if (
            image
            and image.filename
        ):

            if not allowed_file(
                image.filename
            ):

                flash(
                    "Invalid image format. Use JPG, JPEG, PNG or WEBP.",
                    "danger"
                )

                return redirect(
                    url_for("adminaddproduct")
                )

            original_filename = secure_filename(
                image.filename
            )

            filename = (
                str(uuid.uuid4())
                + "_"
                + original_filename
            )

            save_path = os.path.join(
                PRODUCT_UPLOAD_FOLDER,
                filename
            )

            image.save(
                save_path
            )

            image_path = (
                "uploads/products/"
                + filename
            )

            print(
                "=========================================="
            )

            print(
                "PRODUCT IMAGE SAVED"
            )

            print(
                "FILE:",
                save_path
            )

            print(
                "DATABASE PATH:",
                image_path
            )

            print(
                "EXISTS:",
                os.path.isfile(
                    save_path
                )
            )

            print(
                "=========================================="
            )

        # ----------------------------------------------------
        # INSERT PRODUCT
        # ----------------------------------------------------

        addProductToDB(
            name=name,
            description=description,
            category=category,
            price=price_value,
            stock=stock_value,
            active=active_value,
            image_url=image_path
        )

        flash(
            "Product added successfully.",
            "success"
        )

        return redirect(
            url_for("adminproducts")
        )

    return render_template(
        "admin/addproduct.html",
        categories=getCatagoriesFromDB()
    )


# ============================================================
# EDIT PRODUCT
# ============================================================

@app.route(
    "/admin/editproduct/<int:productid>",
    methods=["GET", "POST"]
)
@token_required(role="admin")
def editproduct(productid):

    product = getProductDetailsByID(
        productid=productid
    )

    if not product:

        flash(
            "Product not found.",
            "danger"
        )

        return redirect(
            url_for("adminproducts")
        )

    if request.method == "POST":

        name = request.form.get(
            "name",
            ""
        ).strip()

        description = request.form.get(
            "description",
            ""
        ).strip()

        category = request.form.get(
            "category",
            ""
        ).strip()

        price = request.form.get(
            "price",
            ""
        ).strip()

        stock = request.form.get(
            "stock",
            "0"
        ).strip()

        active = request.form.get(
            "active",
            "1"
        )

        image = request.files.get(
            "image"
        )

        # ----------------------------------------------------
        # NAME
        # ----------------------------------------------------

        if not name:

            flash(
                "Product name is required.",
                "warning"
            )

            return redirect(
                url_for(
                    "editproduct",
                    productid=productid
                )
            )

        # ----------------------------------------------------
        # PRICE
        # ----------------------------------------------------

        try:

            price_value = float(
                price
            )

            if price_value < 0:
                raise ValueError

        except (
            ValueError,
            TypeError
        ):

            flash(
                "Invalid price.",
                "danger"
            )

            return redirect(
                url_for(
                    "editproduct",
                    productid=productid
                )
            )

        # ----------------------------------------------------
        # STOCK
        # ----------------------------------------------------

        try:

            stock_value = int(
                stock
            )

            if stock_value < 0:
                raise ValueError

        except (
            ValueError,
            TypeError
        ):

            flash(
                "Invalid stock.",
                "danger"
            )

            return redirect(
                url_for(
                    "editproduct",
                    productid=productid
                )
            )

        # ----------------------------------------------------
        # ACTIVE
        # ----------------------------------------------------

        active_value = (
            1
            if str(active) == "1"
            else 0
        )

        # ----------------------------------------------------
        # NEW IMAGE
        # ----------------------------------------------------

        new_image_path = None

        if (
            image
            and image.filename
        ):

            if not allowed_file(
                image.filename
            ):

                flash(
                    "Invalid image format. Use JPG, JPEG, PNG or WEBP.",
                    "danger"
                )

                return redirect(
                    url_for(
                        "editproduct",
                        productid=productid
                    )
                )

            filename = (
                str(uuid.uuid4())
                + "_"
                + secure_filename(
                    image.filename
                )
            )

            save_path = os.path.join(
                PRODUCT_UPLOAD_FOLDER,
                filename
            )

            image.save(
                save_path
            )

            new_image_path = (
                "uploads/products/"
                + filename
            )

            print(
                "NEW PRODUCT IMAGE:",
                new_image_path
            )

        # ----------------------------------------------------
        # UPDATE DATABASE
        # ----------------------------------------------------

        try:

            if new_image_path:

                updated = updateProductInfo(
                    name,
                    description,
                    category,
                    price_value,
                    stock_value,
                    active_value,
                    productid,
                    image_url=new_image_path
                )

            else:

                updated = updateProductInfo(
                    name,
                    description,
                    category,
                    price_value,
                    stock_value,
                    active_value,
                    productid
                )

        except TypeError:

            # Older database utility without image_url
            updated = updateProductInfo(
                name,
                description,
                category,
                price_value,
                stock_value,
                active_value,
                productid
            )

        except Exception as e:

            print(
                "UPDATE PRODUCT ERROR:",
                e
            )

            updated = False

        if updated:

            flash(
                "Product updated successfully.",
                "success"
            )

        else:

            flash(
                "Product not updated.",
                "danger"
            )

        return redirect(
            url_for("adminproducts")
        )

    # ========================================================
    # EDIT PAGE IMAGE
    # ========================================================

    if isinstance(
        product,
        dict
    ):

        product["IMAGE_SRC"] = product_image_url(
            product.get("IMAGE_URL")
        )

    return render_template(
        "admin/edit_product.html",
        product=product,
        categories=getCatagoriesFromDB()
    )


# ============================================================
# DEACTIVATE PRODUCT
# ============================================================

@app.route(
    "/admin/deactivate_product/<int:productid>",
    methods=["POST"]
)
@token_required(role="admin")
def deactivate_product(productid):

    status = updateProductStatus(
        productid=productid,
        status=0
    )

    if status:

        flash(
            "Product deactivated successfully.",
            "warning"
        )

    else:

        flash(
            "Product not deactivated.",
            "danger"
        )

    return redirect(
        url_for("adminproducts")
    )


# ============================================================
# ACTIVATE PRODUCT
# ============================================================

@app.route(
    "/admin/activate_product/<int:productid>",
    methods=["POST"]
)
@token_required(role="admin")
def activate_product(productid):

    status = updateProductStatus(
        productid=productid,
        status=1
    )

    if status:

        flash(
            "Product activated successfully.",
            "success"
        )

    else:

        flash(
            "Product not activated.",
            "danger"
        )

    return redirect(
        url_for("adminproducts")
    )


# ============================================================
# ADMIN USERS
# ============================================================

@app.route("/admin/users")
@token_required(role="admin")
def adminusers():

    name = request.args.get(
        "name",
        ""
    ).strip()

    email = request.args.get(
        "email",
        ""
    ).strip()

    role = request.args.get(
        "role",
        ""
    ).strip()

    users = usersDetails(
        name=name,
        email=email,
        role=role
    )

    return render_template(
        "admin/users.html",
        users=users,
        total_users=len(users)
    )


# ============================================================
# ADMIN ORDERS
# ============================================================

@app.route("/admin/orders")
@token_required(role="admin")
def adminorders():

    from database.connection import databaseConfig

    orderid = request.args.get(
        "orderid",
        ""
    ).strip()

    product_name = request.args.get(
        "productname",
        ""
    ).strip()

    from_date = request.args.get(
        "fromdate",
        ""
    ).strip()

    to_date = request.args.get(
        "todate",
        ""
    ).strip()

    db = databaseConfig()

    cursor = db.cursor(
        dictionary=True
    )

    try:

        cursor.execute(
            """
            SELECT COUNT(DISTINCT ORDER_ID) AS total
            FROM orders
            """
        )

        result = cursor.fetchone()

        total_orders = (
            result["total"]
            if result
            else 0
        )

        query = """
            SELECT
                MIN(ID) AS ID,
                ORDER_ID,
                USER_ID,
                PRODUCT_ID,
                PRODUCT_NAME,
                PRODUCT_PRICE,
                QUANTITY,
                TOTAL_PRICE,
                ORDER_STATUS,
                PAYMENT_METHOD,
                PAYMENT_STATUS,
                MIN(CREATED_AT) AS CREATED_AT,
                MAX(UPDATED_AT) AS UPDATED_AT
            FROM orders
            WHERE 1 = 1
        """

        params = []

        if orderid:

            query += """
                AND CAST(ORDER_ID AS CHAR) LIKE %s
            """

            params.append(
                f"%{orderid}%"
            )

        if product_name:

            query += """
                AND PRODUCT_NAME LIKE %s
            """

            params.append(
                f"%{product_name}%"
            )

        if from_date:

            query += """
                AND DATE(CREATED_AT) >= %s
            """

            params.append(
                from_date
            )

        if to_date:

            query += """
                AND DATE(CREATED_AT) <= %s
            """

            params.append(
                to_date
            )

        query += """
            GROUP BY
                ORDER_ID,
                USER_ID,
                PRODUCT_ID,
                PRODUCT_NAME,
                PRODUCT_PRICE,
                QUANTITY,
                TOTAL_PRICE,
                ORDER_STATUS,
                PAYMENT_METHOD,
                PAYMENT_STATUS

            ORDER BY MIN(CREATED_AT) DESC
        """

        cursor.execute(
            query,
            tuple(params)
        )

        orders = cursor.fetchall()

    except Exception as e:

        print(
            "ADMIN ORDERS ERROR:",
            e
        )

        orders = []

        flash(
            "Unable to load orders.",
            "danger"
        )

    finally:

        cursor.close()
        db.close()

    normalized_orders = []

    for order in orders:

        normalized_orders.append(
            {
                "ID": order.get("ID"),

                "ORDER_ID": order.get(
                    "ORDER_ID"
                ),

                "USER_ID": (
                    order.get("USER_ID")
                    or "N/A"
                ),

                "PRODUCT_ID": order.get(
                    "PRODUCT_ID"
                ),

                "PRODUCT_NAME": (
                    order.get("PRODUCT_NAME")
                    or "N/A"
                ),

                "PRODUCT_PRICE": order.get(
                    "PRODUCT_PRICE"
                ),

                "QUANTITY": order.get(
                    "QUANTITY"
                ),

                "TOTAL_PRICE": (
                    order.get("TOTAL_PRICE")
                    or 0
                ),

                "ORDER_STATUS": (
                    order.get("ORDER_STATUS")
                    or "PENDING"
                ),

                "PAYMENT_METHOD": order.get(
                    "PAYMENT_METHOD"
                ),

                "PAYMENT_STATUS": order.get(
                    "PAYMENT_STATUS"
                ),

                "CREATED_AT": order.get(
                    "CREATED_AT"
                ),

                "UPDATED_AT": order.get(
                    "UPDATED_AT"
                )
            }
        )

    return render_template(
        "admin/orders.html",
        total_orders=total_orders,
        filtered_order_count=len(
            normalized_orders
        ),
        orders=normalized_orders
    )


# ============================================================
# VIEW ORDER
# ============================================================

@app.route(
    "/admin/order/<int:order_id>"
)
@token_required(role="admin")
def view_order(order_id):

    from database.connection import databaseConfig

    db = databaseConfig()

    cursor = db.cursor(
        dictionary=True
    )

    try:

        cursor.execute(
            """
            SELECT
                ID,
                ORDER_ID,
                USER_ID,
                PRODUCT_ID,
                PRODUCT_NAME,
                PRODUCT_PRICE,
                QUANTITY,
                TOTAL_PRICE,
                ORDER_STATUS,
                PAYMENT_METHOD,
                PAYMENT_STATUS,
                CREATED_AT,
                UPDATED_AT
            FROM orders
            WHERE ORDER_ID = %s
            ORDER BY ID
            """,
            (order_id,)
        )

        orders = cursor.fetchall()

    except Exception as e:

        print(
            "VIEW ORDER ERROR:",
            e
        )

        orders = []

    finally:

        cursor.close()
        db.close()

    if not orders:

        flash(
            "Order not found.",
            "danger"
        )

        return redirect(
            url_for("adminorders")
        )

    order_total = 0

    for item in orders:

        try:

            order_total += float(
                item.get(
                    "TOTAL_PRICE"
                )
                or 0
            )

        except (
            ValueError,
            TypeError
        ):

            pass

    return render_template(
        "admin/view_order.html",
        orders=orders,
        order_id=order_id,
        order_total=order_total,
        order=orders[0]
    )


# ============================================================
# VIEW USER
# ============================================================

@app.route(
    "/admin/viewuser/<int:userid>",
    methods=["GET", "POST"]
)
@token_required(role="admin")
def view_user(userid):

    user = viewUserByAdmin(
        userid=userid
    )

    if not user:

        flash(
            "User not found.",
            "danger"
        )

        return redirect(
            url_for("adminusers")
        )

    return render_template(
        "admin/view_user.html",
        user=user
    )


# ============================================================
# DEACTIVATE USER
# ============================================================

@app.route(
    "/admin/deactivate/<int:userid>",
    methods=["GET", "POST"]
)
@token_required(role="admin")
def deactivate_user(userid):

    return "Deactivate user"


# ============================================================
# ADMIN PROFILE
# ============================================================

@app.route(
    "/admin/profile",
    methods=["GET", "POST"]
)
@token_required(role="admin")
def adminprofile():

    user = getUserByToken()

    if not user:

        return redirect(
            url_for("login")
        )

    if request.method == "POST":

        name = request.form.get(
            "name"
        )

        phone = request.form.get(
            "phone"
        )

        updateAdminProfile(
            userid=user["userid"],
            name=name,
            phone=phone
        )

        flash(
            "Profile updated successfully.",
            "success"
        )

        return redirect(
            url_for("adminprofile")
        )

    return render_template(
        "admin/profile.html",
        user=user
    )


# ============================================================
# ADMIN CHANGE PASSWORD
# ============================================================

@app.route(
    "/admin/change-password",
    methods=["POST"]
)
@token_required(role="admin")
def admin_change_password():

    user = getUserByToken()

    if not user:

        return redirect(
            url_for("login")
        )

    current_password = request.form.get(
        "current_password"
    )

    new_password = request.form.get(
        "new_password"
    )

    if (
        not current_password
        or not new_password
    ):

        flash(
            "Password fields are required.",
            "warning"
        )

        return redirect(
            url_for("adminprofile")
        )

    stored_password = user.get(
        "password"
    )

    if not stored_password:

        stored_password = user.get(
            "PASSWORD"
        )

    if not stored_password:

        flash(
            "Password information not found.",
            "danger"
        )

        return redirect(
            url_for("adminprofile")
        )

    if not check_password_hash(
        stored_password,
        current_password
    ):

        flash(
            "Current password is incorrect.",
            "danger"
        )

        return redirect(
            url_for("adminprofile")
        )

    hashed_password = generate_password_hash(
        new_password
    )

    userid = user.get(
        "userid"
    )

    if not userid:

        userid = user.get(
            "USERID"
        )

    updateAdminProfile(
        new_password=hashed_password,
        userid=userid
    )

    flash(
        "Password changed successfully.",
        "success"
    )

    return redirect(
        url_for("adminprofile")
    )


# ============================================================
# LOGOUT
# ============================================================

@app.route("/admin/logout")
def adminlogout():

    response = make_response(
        redirect(
            url_for("login")
        )
    )

    response.set_cookie(
        "token",
        "",
        expires=0,
        httponly=True
    )

    return response


# ============================================================
# USER HOME
# ============================================================

@app.route("/user/home")
@token_required(role="user")
def user_home():

    return "User Home Page"


# ============================================================
# PRODUCTS BY CATEGORY
# ============================================================

@app.route(
    "/category/<string:category_name>"
)
def category_products(category_name):

    sort = request.args.get(
        "sort"
    )

    min_price = request.args.get(
        "min_price"
    )

    max_price = request.args.get(
        "max_price"
    )

    products = getProductsByCategory(
        category_name,
        min_price,
        max_price,
        sort
    )

    # ========================================================
    # IMPORTANT
    # User product templates also receive IMAGE_SRC
    # ========================================================

    products = prepare_products(
        products
    )

    return render_template(
        "user/category_products.html",
        products=products,
        category=category_name
    )


# ============================================================
# USER PRODUCT DETAILS
# ============================================================

@app.route(
    "/user/products/<string:category_name>/<int:product_id>"
)
def user_product_details(
    category_name,
    product_id
):

    return "Product Info"


# ============================================================
# USER CATEGORIES
# ============================================================

@app.route("/user/categories")
@token_required(role="user")
def user_categories():

    return "User Categories Page"


# ============================================================
# USER ORDERS
# ============================================================

@app.route("/users/orders")
@token_required(role="user")
def user_orders():

    return "Users Orders Page"


# ============================================================
# USER CART
# ============================================================

@app.route("/user/cart")
@token_required(role="user")
def user_cart():

    return "User Cart Page"


# ============================================================
# USER PROFILE
# ============================================================

@app.route("/user/profile")
@token_required(role="user")
def user_profile():

    return "User Profile Page"


# ============================================================
# CUSTOM 404
# ============================================================

@app.errorhandler(404)
def page_not_found(error):

    return (
        """
        <!DOCTYPE html>
        <html>

        <head>

            <title>
                404 - Page Not Found
            </title>

            <style>

                body {
                    font-family: Arial, sans-serif;
                    background: #f5f5f5;
                    text-align: center;
                    padding: 80px 20px;
                }

                .box {
                    background: white;
                    max-width: 600px;
                    margin: auto;
                    padding: 40px;
                    border-radius: 10px;
                    box-shadow:
                        0 2px 10px
                        rgba(0,0,0,.1);
                }

                h1 {
                    font-size: 60px;
                    margin: 0;
                    color: #dc3545;
                }

                a {
                    display: inline-block;
                    margin-top: 20px;
                    padding: 10px 18px;
                    background: #007bff;
                    color: white;
                    text-decoration: none;
                    border-radius: 5px;
                }

            </style>

        </head>

        <body>

            <div class="box">

                <h1>
                    404
                </h1>

                <h2>
                    Page Not Found
                </h2>

                <p>
                    The requested page or file
                    could not be found.
                </p>

                <a href="/">
                    Go Home
                </a>

            </div>

        </body>

        </html>
        """,
        404
    )


# ============================================================
# CUSTOM 500
# ============================================================

@app.errorhandler(500)
def internal_server_error(error):

    return (
        """
        <!DOCTYPE html>
        <html>

        <head>

            <title>
                500 - Server Error
            </title>

        </head>

        <body
            style="
                font-family:Arial;
                text-align:center;
                padding:80px;
            "
        >

            <h1>
                500
            </h1>

            <h2>
                Internal Server Error
            </h2>

            <p>
                Something went wrong on the server.
            </p>

            <a href="/">
                Go Home
            </a>

        </body>

        </html>
        """,
        500
    )


# ============================================================
# APPLICATION START
# ============================================================

if __name__ == "__main__":

    # --------------------------------------------------------
    # CREATE DIRECTORIES
    # --------------------------------------------------------

    os.makedirs(
        PROFILE_UPLOAD_FOLDER,
        exist_ok=True
    )

    os.makedirs(
        PRODUCT_UPLOAD_FOLDER,
        exist_ok=True
    )

    # --------------------------------------------------------
    # CREATE DATABASE TABLES
    # --------------------------------------------------------

    createTables()

    # --------------------------------------------------------
    # DEBUG INFORMATION
    # --------------------------------------------------------

    print(
        "=============================================="
    )

    print(
        "PRODUCT UPLOAD FOLDER:"
    )

    print(
        PRODUCT_UPLOAD_FOLDER
    )

    print(
        "PRODUCT UPLOAD FOLDER EXISTS:",
        os.path.exists(
            PRODUCT_UPLOAD_FOLDER
        )
    )

    print(
        "STATIC FOLDER:"
    )

    print(
        STATIC_FOLDER
    )

    print(
        "STATIC FOLDER EXISTS:",
        os.path.exists(
            STATIC_FOLDER
        )
    )

    print(
        "=============================================="
    )

    # --------------------------------------------------------
    # START FLASK
    # --------------------------------------------------------

    app.run(
        debug=True,
        port=5006
    )