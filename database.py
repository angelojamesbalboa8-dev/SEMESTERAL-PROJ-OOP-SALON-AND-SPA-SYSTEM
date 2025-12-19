# database.py
import sqlite3
from datetime import datetime, date
import calendar

def create_connection():
    """Creates and returns a connection to the SQLite database"""
    conn = sqlite3.connect('salon_system.db')
    return conn

def setup_database():
    """Sets up the database by creating all necessary tables if they don't exist and populates them with sample data"""
    conn = create_connection()
    cursor = conn.cursor()
    
    # Create services table to store service information
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS services (
            service_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            duration INTEGER,
            category TEXT,
            is_active INTEGER DEFAULT 1
        )
    ''')
    
    # Create employees table to store employee information
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            specialization TEXT,
            is_active INTEGER DEFAULT 1
        )
    ''')
    
    # Create customers table to store customer information
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create appointments table to store appointment information
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS appointments (
            appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            customer_name TEXT NOT NULL,
            customer_phone TEXT,
            service_ids TEXT,
            service_names TEXT,
            total_amount REAL,
            appointment_date DATE,
            appointment_time TIME,
            type TEXT DEFAULT 'Appointment',
            status TEXT DEFAULT 'Scheduled',
            employee_id INTEGER,
            date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            employee_name TEXT
        )
    ''')
    
    # Create payments table to store payment information
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS payments (
            payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            appointment_id INTEGER,
            customer_name TEXT NOT NULL,
            total_amount REAL NOT NULL,
            payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            payment_method TEXT DEFAULT 'Cash',
            status TEXT DEFAULT 'Pending'
        )
    ''')

    # Create queue table to store walk-in customer queue information
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS queue (
            queue_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            customer_phone TEXT,
            service_ids TEXT,
            service_names TEXT,
            service_categories TEXT,
            total_duration INTEGER,
            total_amount REAL,
            status TEXT DEFAULT 'Waiting',
            assigned_to TEXT,
            employee_id INTEGER,
            employee_name TEXT,
            date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Check and add missing columns to queue table for backward compatibility
    cursor.execute("PRAGMA table_info(queue)")
    columns = [column[1] for column in cursor.fetchall()]
    
    if 'employee_id' not in columns:
        cursor.execute("ALTER TABLE queue ADD COLUMN employee_id INTEGER")
    
    if 'employee_name' not in columns:
        cursor.execute("ALTER TABLE queue ADD COLUMN employee_name TEXT")
    
    # Add 50 sample services if no services exist in the database
    cursor.execute("SELECT COUNT(*) FROM services")
    if cursor.fetchone()[0] == 0:
        sample_services = [
            ("Classic Haircut", "Basic haircut and styling", 250.00, 30, "Hair", 1),
            ("Premium Haircut", "Haircut with wash and blow dry", 350.00, 45, "Hair", 1),
            ("Hair Coloring", "Full hair coloring service", 1200.00, 120, "Hair", 1),
            ("Highlights", "Partial highlights application", 1500.00, 90, "Hair", 1),
            ("Balayage", "Hand-painted highlighting technique", 2500.00, 150, "Hair", 1),
            ("Hair Treatment", "Deep conditioning treatment", 500.00, 45, "Hair", 1),
            ("Keratin Treatment", "Smoothing keratin treatment", 3000.00, 120, "Hair", 1),
            ("Blow Dry", "Hair blow drying and styling", 300.00, 40, "Hair", 1),
            ("Hair Spa", "Relaxing hair spa treatment", 600.00, 75, "Hair", 1),
            ("Updo Styling", "Formal updo hairstyle", 800.00, 60, "Hair", 1),
            
            ("Basic Manicure", "Classic manicure with polish", 200.00, 45, "Nails", 1),
            ("Gel Manicure", "Long-lasting gel polish manicure", 350.00, 60, "Nails", 1),
            ("Acrylic Nails", "Full set of acrylic nails", 600.00, 75, "Nails", 1),
            ("French Manicure", "Classic French tip design", 280.00, 50, "Nails", 1),
            ("Spa Pedicure", "Luxurious foot spa treatment", 400.00, 60, "Nails", 1),
            ("Gel Pedicure", "Long-lasting gel pedicure", 500.00, 70, "Nails", 1),
            ("Nail Art", "Creative nail art design", 150.00, 30, "Nails", 1),
            ("Nail Repair", "Single nail repair service", 80.00, 15, "Nails", 1),
            
            ("Basic Facial", "Cleansing and moisturizing facial", 600.00, 60, "Facial", 1),
            ("Anti-Aging Facial", "Rejuvenating facial treatment", 1000.00, 75, "Facial", 1),
            ("Acne Treatment", "Specialized acne clearing facial", 900.00, 70, "Facial", 1),
            ("Hydrating Facial", "Deep hydration facial treatment", 800.00, 65, "Facial", 1),
            ("Vitamin C Facial", "Brightening vitamin C treatment", 950.00, 70, "Facial", 1),
            ("Microdermabrasion", "Skin exfoliation treatment", 1200.00, 60, "Facial", 1),
            ("Chemical Peel", "Professional chemical peel", 1500.00, 90, "Facial", 1),
            ("LED Therapy", "Light therapy facial treatment", 1100.00, 45, "Facial", 1),
            
            ("Swedish Massage", "Relaxing full body massage", 600.00, 60, "Massage", 1),
            ("Deep Tissue Massage", "Therapeutic deep tissue massage", 750.00, 60, "Massage", 1),
            ("Hot Stone Massage", "Hot stone therapy massage", 1000.00, 75, "Massage", 1),
            ("Aromatherapy", "Essential oil massage therapy", 800.00, 60, "Massage", 1),
            ("Body Scrub", "Exfoliating body scrub treatment", 650.00, 45, "Massage", 1),
            ("Body Wrap", "Detoxifying body wrap", 800.00, 60, "Massage", 1),
            ("Couples Massage", "Side-by-side massage for two", 1800.00, 90, "Massage", 1),
            ("Foot Reflexology", "Pressure point foot massage", 450.00, 45, "Massage", 1),
            
            ("Full Leg Wax", "Complete leg waxing", 450.00, 45, "Waxing", 1),
            ("Bikini Wax", "Basic bikini line wax", 300.00, 30, "Waxing", 1),
            ("Brazilian Wax", "Complete Brazilian wax", 600.00, 45, "Waxing", 1),
            ("Underarm Wax", "Underarm hair removal", 180.00, 20, "Waxing", 1),
            ("Full Face Wax", "Complete facial waxing", 350.00, 30, "Waxing", 1),
            ("Eyebrow Shaping", "Professional eyebrow shaping", 150.00, 20, "Waxing", 1),
            ("Lip Wax", "Upper lip waxing", 100.00, 15, "Waxing", 1),
            ("Chin Wax", "Chin hair removal", 120.00, 15, "Waxing", 1),
            
            ("Bridal Package", "Complete bridal makeover", 5000.00, 180, "Package", 1),
            ("Spa Day Package", "Full day spa experience", 3500.00, 240, "Package", 1),
            ("Men's Grooming", "Complete men's grooming package", 1500.00, 90, "Package", 1),
            
            ("Teen Facial", "Special facial for teenagers", 500.00, 50, "Facial", 1),
            ("Scalp Treatment", "Therapeutic scalp treatment", 450.00, 45, "Hair", 1),
            ("Kids Haircut", "Haircut for children under 12", 180.00, 25, "Hair", 1),
            ("Beard Trim", "Professional beard trimming", 150.00, 20, "Hair", 1),
            ("Hair Wash & Condition", "Basic hair wash with conditioning", 120.00, 20, "Hair", 1)
        ]
        cursor.executemany('''
            INSERT INTO services (name, description, price, duration, category, is_active)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', sample_services)
    
    # Add sample employees if no employees exist in the database
    cursor.execute("SELECT COUNT(*) FROM employees")
    if cursor.fetchone()[0] == 0:
        sample_employees = [
            ("Mike Chen", "mike@salon.com", "555-0102", "Hair"),
            ("Emily Davis", "emily@salon.com", "555-0103", "Nails"),
            ("Lisa Brown", "lisa@salon.com", "555-0105", "Massage"),
            ("Maria Garcia", "maria@salon.com", "555-0106", "Waxing"),
            ("James Wilson", "james@salon.com", "555-0107", "Hair"),
            ("Sophia Lee", "sophia@salon.com", "555-0108", "Facial"),
            ("Jessa Mae", "jessa@salon.com", "555-0109", "All Service")
        ]
        cursor.executemany('''
            INSERT INTO employees (name, email, phone, specialization)
            VALUES (?, ?, ?, ?)
        ''', sample_employees)
    
    conn.commit()
    conn.close()

def format_duration(minutes):
    """Formats duration in minutes to a human-readable string with hours and minutes"""
    if minutes >= 60:
        hours = minutes // 60
        remaining_minutes = minutes % 60
        if remaining_minutes == 0:
            return f"{hours} hour{'s' if hours > 1 else ''}"
        else:
            return f"{hours} hour{'s' if hours > 1 else ''} {remaining_minutes} mins"
    else:
        return f"{minutes} mins"

# =================== DATABASE QUERY FUNCTIONS ===================

def get_all_services(category_filter=None, status_filter=None):
    """Get all services with optional filtering"""
    conn = create_connection()
    cursor = conn.cursor()
    
    query = '''
        SELECT name, description, price, duration, category, 
               CASE WHEN is_active = 1 THEN 'Active' ELSE 'Inactive' END as status,
               service_id
        FROM services 
        WHERE 1=1
    '''
    params = []
    
    if category_filter and category_filter != "All":
        query += " AND category = ?"
        params.append(category_filter)
    
    if status_filter == "Active":
        query += " AND is_active = 1"
    elif status_filter == "Inactive":
        query += " AND is_active = 0"
    
    query += " ORDER BY category, name"
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    return rows

def get_service_categories():
    """Get all distinct service categories"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT category FROM services ORDER BY category")
    categories = [row[0] for row in cursor.fetchall()]
    conn.close()
    return categories

def get_service_by_name(service_name):
    """Get service details by name"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT service_id, name, description, price, duration, category, is_active
        FROM services WHERE name = ?
    ''', (service_name,))
    service = cursor.fetchone()
    conn.close()
    return service

def add_service(name, description, price, duration, category, is_active=1):
    """Add a new service"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO services (name, description, price, duration, category, is_active)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (name, description, price, duration, category, is_active))
    conn.commit()
    conn.close()

def update_service(service_id, name, description, price, duration, category, is_active):
    """Update an existing service"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE services 
        SET name = ?, description = ?, price = ?, duration = ?, category = ?, is_active = ?
        WHERE service_id = ?
    ''', (name, description, price, duration, category, is_active, service_id))
    conn.commit()
    conn.close()

def delete_service(service_id):
    """Delete a service"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM services WHERE service_id = ?", (service_id,))
    conn.commit()
    conn.close()

def get_all_employees():
    """Get all employees"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT name, email, phone, specialization,
               CASE WHEN is_active = 1 THEN 'Active' ELSE 'Inactive' END as status
        FROM employees 
        ORDER BY name
    ''')
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_employee_by_name(employee_name):
    """Get employee details by name"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT employee_id, name, email, phone, specialization, is_active
        FROM employees WHERE name = ?
    ''', (employee_name,))
    employee = cursor.fetchone()
    conn.close()
    return employee

def add_employee(name, email, phone, specialization, is_active=1):
    """Add a new employee"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO employees (name, email, phone, specialization, is_active)
        VALUES (?, ?, ?, ?, ?)
    ''', (name, email, phone, specialization, is_active))
    conn.commit()
    conn.close()

def update_employee(employee_id, name, email, phone, specialization, is_active):
    """Update an existing employee"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE employees 
        SET name = ?, email = ?, phone = ?, specialization = ?, is_active = ?
        WHERE employee_id = ?
    ''', (name, email, phone, specialization, is_active, employee_id))
    conn.commit()
    conn.close()

def delete_employee(employee_id):
    """Delete an employee"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM employees WHERE employee_id = ?", (employee_id,))
    conn.commit()
    conn.close()

def get_active_employees():
    """Get all active employees"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT employee_id, name, specialization FROM employees WHERE is_active = 1 ORDER BY name")
    employees = cursor.fetchall()
    conn.close()
    return employees

def get_queue_items():
    """Get all items in the queue with status 'Waiting'"""
    conn = create_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT queue_id, customer_name, service_names, service_categories, total_duration, status, 
               employee_id, employee_name, date_added
        FROM queue
        WHERE status = 'Waiting'
        ORDER BY employee_id ASC, date_added ASC
    ''')
    
    rows = cursor.fetchall()
    conn.close()
    return rows

def update_queue_status(queue_id, status):
    """Update queue item status"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE queue SET status = ? WHERE queue_id = ?", (status, queue_id))
    conn.commit()
    conn.close()

def get_queue_item_by_customer(customer_name):
    """Get queue item by customer name"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM queue WHERE customer_name = ? AND status = 'Waiting' ORDER BY date_added LIMIT 1", (customer_name,))
    queue_data = cursor.fetchone()
    conn.close()
    return queue_data

def cancel_queue_item(customer_name):
    """Cancel a queue item"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE queue SET status = 'Cancelled' WHERE customer_name = ? AND status = 'Waiting'", (customer_name,))
    conn.commit()
    conn.close()

def add_to_queue(customer_name, customer_phone, service_ids, service_names, service_categories, total_duration, total_amount, employee_id, employee_name):
    """Add a customer to the queue"""
    conn = create_connection()
    cursor = conn.cursor()
    
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute('''
        INSERT INTO queue
        (customer_name, customer_phone, service_ids, service_names, service_categories, total_duration, total_amount, status, employee_id, employee_name, date_added)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (customer_name, customer_phone, service_ids, service_names, 
          service_categories, total_duration, total_amount, 'Waiting', employee_id, employee_name, current_time))
                  
    conn.commit()
    conn.close()

def get_customer_by_name(customer_name):
    """Get customer by name, create if doesn't exist"""
    conn = create_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT customer_id FROM customers WHERE name = ?", (customer_name,))
    row = cursor.fetchone()
    
    if row:
        customer_id = row[0]
    else:
        cursor.execute("INSERT INTO customers (name) VALUES (?)", (customer_name,))
        customer_id = cursor.lastrowid
        conn.commit()
    
    conn.close()
    return customer_id

def create_appointment(customer_id, customer_name, customer_phone, service_ids, service_names, total_amount, 
                       appointment_date, appointment_time, app_type, status, employee_id, employee_name):
    """Create a new appointment"""
    conn = create_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO appointments 
        (customer_id, customer_name, customer_phone, service_ids, service_names, total_amount, 
        appointment_date, appointment_time, type, status, employee_id, employee_name)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (customer_id, customer_name, customer_phone, service_ids, service_names, total_amount, 
          appointment_date, appointment_time, app_type, status, employee_id, employee_name))
    
    appointment_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return appointment_id

def create_payment(appointment_id, customer_name, total_amount):
    """Create a payment record"""
    conn = create_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO payments 
        (appointment_id, customer_name, total_amount, payment_method, status)
        VALUES (?, ?, ?, 'Cash', 'Pending')
    ''', (appointment_id, customer_name, total_amount))
    
    conn.commit()
    conn.close()

def get_all_appointments():
    """Get all appointments"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT a.customer_name, a.customer_phone, a.service_names, a.appointment_date, 
               a.appointment_time, a.type, a.status, COALESCE(a.employee_name, e.name, 'Not Assigned')
        FROM appointments a
        LEFT JOIN employees e ON a.employee_id = e.employee_id
        WHERE a.status != 'Done'
        ORDER BY a.appointment_date DESC, a.appointment_time DESC
    ''')
    rows = cursor.fetchall()
    conn.close()
    return rows

def check_time_conflict(appointment_date, appointment_time, employee_id):
    """Check for time conflicts with existing appointments"""
    conn = create_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT a.customer_name, a.service_names, a.employee_name
        FROM appointments a
        WHERE a.appointment_date = ? 
        AND a.appointment_time = ?
        AND a.employee_id = ?
        AND a.status IN ('Scheduled', 'In Progress')
    ''', (appointment_date, appointment_time, employee_id))
    
    conflicting_appointment = cursor.fetchone()
    conn.close()
    
    if conflicting_appointment:
        cust_name, services, emp_name = conflicting_appointment
        return True, f"Employee ({emp_name}) has appointment at same time.\nExisting appointment at {appointment_time} for: {cust_name} - {services}"
    
    return False, ""

def get_all_payments():
    """Get all payments"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT customer_name, total_amount, payment_date, payment_method, status
        FROM payments
        ORDER BY payment_date DESC
    ''')
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_pending_payment(customer_name):
    """Get pending payment for a customer"""
    conn = create_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT payment_id FROM payments WHERE customer_name = ? AND status = 'Pending' LIMIT 1
    ''', (customer_name,))
    result = cursor.fetchone()
    conn.close()
    return result

def update_payment_status(payment_id):
    """Update payment status to completed"""
    conn = create_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE payments SET status = 'Completed' WHERE payment_id = ?
    ''', (payment_id,))
    
    conn.commit()
    conn.close()

def update_appointment_status(appointment_id):
    """Update appointment status to 'Done'"""
    conn = create_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE appointments SET status = 'Done' WHERE appointment_id = ?
    ''', (appointment_id,))
    
    conn.commit()
    conn.close()

def get_appointment_by_payment(payment_id):
    """Get appointment ID associated with a payment"""
    conn = create_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT appointment_id FROM payments WHERE payment_id = ?
    ''', (payment_id,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else None

def get_customers():
    """Get all customers"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT customer_id, name, phone FROM customers ORDER BY name")
    customers_data = cursor.fetchall()
    conn.close()
    return customers_data

def get_all_appointments_history():
    """Get all appointments for history"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT customer_name, customer_phone, service_names, 
               COALESCE(employee_name, 'Not Assigned') as employee, 
               appointment_date, appointment_time, type, status
        FROM appointments
        ORDER BY appointment_date DESC, appointment_time DESC
    ''')
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_total_sales():
    """Get total sales for last 30 days"""
    conn = create_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT COALESCE(SUM(total_amount), 0) 
        FROM payments 
        WHERE payment_date >= date('now', '-30 days') AND status = 'Completed'
    ''')
    total_sales = cursor.fetchone()[0] or 0.0
    
    conn.close()
    return total_sales