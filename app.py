from flask import Flask, render_template, request, redirect, url_for, flash 
import re
from database import get_db_connection, create_users_table

# Creates a Flask application instance
app = Flask(__name__)       

# Secret key used by Flask to securely store session and flash message data 
app.secret_key = 'your_secret_key'      

# Simple expression to validate email address format
def is_valid_email(email):          
    email_pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"     
    return re.match(email_pattern, email)

# Validates all user input before data is saved to the database
def validate_user_form(full_name, email, phone, bio):

    # Ensures all required fields have been completed
    if not full_name or not email or not phone or not bio:  
        return "All fields are required."
    
    # Ensures that user enters a reasonable full name
    if len(full_name) < 3:      
        return "Full name must be at least 3 characters long."
    
    # Ensures that email adress follows valid format
    if not is_valid_email(email):       
        return "Please enter a valid email address."
    
    # Ensures that phone number contains only digits and is at least 10 digits long
    if not phone.isdigit() or len(phone) < 10:      
        return "Phone number must contain at least 10 digits."
    
    # Returns None when validation passes successfuly 
    return None


# Redirects users visiting the root URL to the registration page 
@app.route("/")
def home():
    return redirect(url_for("register"))        


# Handles displaying and processing the registration form
@ app.route("/register", methods=["GET", "POST"])
def register ():

    # Processes form data when the user submits the registration form
    if request.method == "POST":
        full_name = request.form.get("full_name").strip()
        email = request.form.get("email").strip()
        phone = request.form.get("phone").strip()
        bio = request.form.get("bio").strip()

        # Validates form input
        error = validate_user_form(full_name, email, phone, bio)

        # Display validation errors and retains entered data
        if error:
            flash(error, "error")
            return render_template(
                "register.html",
                full_name=full_name,
                email=email,
                phone=phone,
                bio=bio
            )
        
        # Opens a database connection
        connection = get_db_connection()

        try:

            # Inserts the new user record into the database
            connection.execute(
                """
                INSERT INTO users (full_name, email, phone, bio)
                VALUES (?, ?, ?, ?)
                """,
                (full_name, email, phone, bio)      
            )

            # Saves changes permenantly to the database
            connection.commit()

            # Displays success message to user
            flash("User registered successfully.", "success")

            # Redirects user to the user list page 
            return redirect(url_for("users"))
        
        except Exception:
            # Handles duplicate email adresses or databse errors 
            flash("This email address is already registered.", "error")

        finally:
            # ensures databse connection is always closed
            connection.close()

    # Displays the registration page when accessed through GET request
    return render_template("register.html")


# Displays all registered users
@app.route("/users")
def users():    
    
    # Opens a database connection
    connection = get_db_connection()

    # Retrieves all users ordered by newest record first 
    users_list = connection.execute(            
        "SELECT * FROM users ORDER BY id DESC"
    ).fetchall()

    # Closes the database connection
    connection.close()

    # Sends user data to the template for display 
    return render_template("users.html", users=users_list)


# Displays a specific user profile based on user ID
@app.route("/profile/<int:user_id>")
def profile(user_id):

    # Opens a database connection
    connection = get_db_connection()

    # Retrieves a single user record matching the provided ID
    user = connection.execute(
        "SELECT * FROM users WHERE id = ?",
        (user_id,)
    ).fetchone()

    # Closes the database connection
    connection.close()

    # Handles invalid user IDs
    if user is None:
        flash("User not found.", "error")
        return redirect(url_for("users"))
    
    # Display the selected user's profile
    return render_template("profile.html", user=user)


# Handles editing and updating an existing user profile
@app.route("/update/<int:user_id>", methods = ["GET", "POST"])
def update(user_id):

    # Opens a database connection
    connection = get_db_connection()

    # Retrieves the user to be updated 
    user = connection.execute(
        "SELECT * FROM users WHERE id = ?",
        (user_id,)
    ).fetchone()

    # Handles invalid user IDs
    if user is None:
        connection.close()
        flash("User not found.", "error")
        return redirect(url_for("users"))
    
    # Processes submitted update form data
    if request.method == "POST":
        # Retrieves updated form values
        full_name = request.form.get("full_name").strip()
        email = request.form.get("email").strip()
        phone = request.form.get("phone").strip()
        bio = request.form.get("bio").strip()

        # Validates updated user information 
        error = validate_user_form(full_name, email, phone, bio)

        # Displays validation errors and preserves entered values 
        if error:
            flash(error, "Error")
            return render_template(
                "update.html",
                user=user,
                full_name=full_name,
                email=email,
                phone=phone,
                bio=bio
            )
        
        try:
            # Updates the selected user record in the database
            connection.execute(
                """
                UPDATE users
                SET full_name = ?, email = ?, phone = ?, bio = ?
                WHERE id = ?
                """,
                (full_name, email, phone, bio, user_id)
            )

            # Saves the updated information
            connection.commit()
            
            # Displays confirmation message
            flash("User profile updated successfully.", "Success")

            # Redirects to the updated profile page
            return redirect(url_for("profile", user_id=user_id))
        
        except Exception:
            # Handles duplicate email addresses and database errors 
            flash("This email address os already used by another user.", "Error")

        finally:
            # Ensures that database connection is closed
            connection.close()

    # Closes connection for GET requests 
    connection.close()

    # Displays the updated form with current user data
    return render_template("update.html", user=user)

# Runs the application when executed directly 
if __name__ == "__main__":
    
    # Creates users table if it does not exist already 
    create_users_table()

    # Starts the Flask development server 
    app.run(debug=True)






