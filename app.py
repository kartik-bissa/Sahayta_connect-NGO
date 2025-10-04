from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector

app = Flask(__name__)
# IMPORTANT: Keep this secret key for flash messages to work
app.secret_key = 'a_secure_random_key_for_sessions' 

# --- MySQL Database Configuration ---
# !!! CRUCIAL: Ensure this password is correct !!!
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '#Sitaram3', # REPLACE with your actual MySQL password
    'database': 'sahayata_db' 
}

def get_db_connection():
    """Establishes a connection to the MySQL database."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as err:
        print(f"FATAL: Error connecting to MySQL: {err}")
        return None

def fetch_impact_stats(conn):
    """Fetches key statistics for display on the homepage."""
    stats = {}
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT stat_name, stat_value FROM impact_stats")
            results = cursor.fetchall()
            for name, value in results:
                # Format numbers for better display (e.g., $45,380.50)
                stats[name] = f"{value:,.0f}" if name != 'TotalRaised' else f"${value:,.2f}"
            cursor.close()
        except mysql.connector.Error as err:
            print(f"Error fetching stats: {err}")
    
    # Provide defaults in case of database failure
    return stats if stats else {
        'TotalRaised': '$0.00', 
        'ProjectsCompleted': '0', 
        'PeopleHelped': '0'
    }

# ------------------------------------
# ROUTING AND LOGIC
# ------------------------------------

@app.route('/')
def home():
    """Renders the main homepage and displays fetched stats."""
    conn = get_db_connection()
    stats = fetch_impact_stats(conn)
    if conn and conn.is_connected():
        conn.close()
        
    return render_template('index.html', stats=stats)


@app.route('/donors')
def donors_list():
    """Fetches all donation records and renders the donors page."""
    donations = []
    conn = get_db_connection()
    
    if conn:
        # returns results as dictionaries (easier to use)
        cursor = conn.cursor(dictionary=True) 
        # Select all data, ordering by latest donation first
        sql_select = "SELECT donor_name, amount, donation_date FROM donations ORDER BY donation_date DESC"
        
        try:
            cursor.execute(sql_select)
            donations = cursor.fetchall()
            cursor.close()
            
        except mysql.connector.Error as err:
            print(f"Error fetching donations list: {err}")
        finally:
             if conn.is_connected(): conn.close()
    
    # Render the new donors template, passing the list of donations
    return render_template('donors.html', donations=donations)


@app.route('/donate', methods=['POST'])
def donate():
    """Handles the donation form submission."""
    
    name = request.form.get('name')
    email = request.form.get('email')
    amount_str = request.form.get('amount')

    if not all([name, email, amount_str]):
        flash('Please fill out all required fields.', 'error')
        return redirect(url_for('home'))

    try:
        amount = float(amount_str)
        if amount < 5.0:
            flash('Minimum donation amount is $5.00.', 'error')
            return redirect(url_for('home'))
    except ValueError:
        flash('Invalid donation amount entered.', 'error')
        return redirect(url_for('home'))

    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        sql_insert = "INSERT INTO donations (donor_name, donor_email, amount) VALUES (%s, %s, %s)"
        sql_update_impact = "UPDATE impact_stats SET stat_value = stat_value + %s WHERE stat_name = 'TotalRaised'"

        try:
            cursor.execute(sql_insert, (name, email, amount))
            cursor.execute(sql_update_impact, (amount,))
            conn.commit()
            cursor.close()
            
            return render_template('success.html', 
                                   donor_name=name, 
                                   donation_amount=f"{amount:,.2f}")

        except mysql.connector.Error as err:
            print(f"Database insertion error: {err}")
            flash('A database error occurred. Please try again.', 'error')
            if conn.is_connected(): conn.close()
            return redirect(url_for('home'))
    else:
        flash('Could not connect to the database. Check server configuration.', 'error')
        return redirect(url_for('home'))


if __name__ == '__main__':
    app.run(debug=True, port=8000)
from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
import os # Used for robust password handling (recommended, though we hardcode here)

app = Flask(__name__)
app.secret_key = 'a_secure_random_key_for_sessions' # Used for flashing messages

# --- MySQL Database Configuration ---
# !!! CRUCIAL: Replace 'your_mysql_password' with your actual MySQL root password !!!
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '#Sitaram3', 
    'database': 'sahayata_db' 
}

def get_db_connection():
    """Establishes a connection to the MySQL database."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as err:
        print(f"FATAL: Error connecting to MySQL: {err}")
        return None

def fetch_impact_stats(conn):
    """Fetches key statistics for display on the homepage."""
    stats = {}
    if conn:
        cursor = conn.cursor()
        try:
            # Query the table created in sahayata_setup.sql
            cursor.execute("SELECT stat_name, stat_value FROM impact_stats")
            results = cursor.fetchall()
            for name, value in results:
                stats[name] = f"{value:,.0f}" if name != 'TotalRaised' else f"${value:,.2f}"
            cursor.close()
        except mysql.connector.Error as err:
            print(f"Error fetching stats: {err}")
    
    # Provide defaults in case of database failure
    return stats if stats else {
        'TotalRaised': '$0.00', 
        'ProjectsCompleted': '0', 
        'PeopleHelped': '0'
    }

# ------------------------------------
# ROUTING AND LOGIC
# ------------------------------------

@app.route('/')
def home():
    """Renders the main homepage and displays fetched stats."""
    conn = get_db_connection()
    stats = fetch_impact_stats(conn)
    if conn and conn.is_connected():
        conn.close()
        
    return render_template('index.html', stats=stats)

@app.route('/donate', methods=['POST'])
def donate():
    """Handles the donation form submission."""
    
    name = request.form.get('name')
    email = request.form.get('email')
    amount_str = request.form.get('amount')

    # Basic input validation
    if not all([name, email, amount_str]):
        flash('Please fill out all required fields.', 'error')
        return redirect(url_for('home'))

    try:
        amount = float(amount_str)
        if amount < 5.0:
            flash('Minimum donation amount is $5.00.', 'error')
            return redirect(url_for('home'))
    except ValueError:
        flash('Invalid donation amount entered.', 'error')
        return redirect(url_for('home'))

    # Database insertion
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        # SQL to insert new donation
        sql_insert = "INSERT INTO donations (donor_name, donor_email, amount) VALUES (%s, %s, %s)"
        # SQL to update total raised
        sql_update_impact = "UPDATE impact_stats SET stat_value = stat_value + %s WHERE stat_name = 'TotalRaised'"

        try:
            cursor.execute(sql_insert, (name, email, amount))
            cursor.execute(sql_update_impact, (amount,))
            conn.commit()
            cursor.close()
            conn.close()
            
            # Success: Render the confirmation page
            return render_template('success.html', 
                                   donor_name=name, 
                                   donation_amount=f"{amount:,.2f}")

        except mysql.connector.Error as err:
            print(f"Database insertion error: {err}")
            flash('A database error occurred. Please try again.', 'error')
            if conn.is_connected(): conn.close()
            return redirect(url_for('home'))
    else:
        flash('Could not connect to the database. Check server configuration.', 'error')
        return redirect(url_for('home'))


if __name__ == '__main__':
    # Running on port 8000 for visibility
    app.run(debug=True, port=8000)
