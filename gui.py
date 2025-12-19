# gui.py
import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime, date
import calendar 

# Import database functions
from database import (
    create_connection, format_duration,
    get_all_services, get_service_categories, get_service_by_name, 
    add_service, update_service, delete_service,
    get_all_employees, get_employee_by_name, get_active_employees,
    add_employee, update_employee, delete_employee,
    get_queue_items, update_queue_status, get_queue_item_by_customer,
    cancel_queue_item, add_to_queue as db_add_to_queue,  # IMPORTANT: Renamed here
    get_customer_by_name,
    create_appointment, create_payment, get_all_appointments,
    check_time_conflict, get_all_payments, get_pending_payment,
    update_payment_status, update_appointment_status, get_appointment_by_payment,
    get_customers, get_all_appointments_history, get_total_sales
)

# =================== CALENDAR POPUP ===================
class CalendarPopup:
    """Popup calendar widget for date selection in appointment creation"""
    def __init__(self, parent, callback):
        """Initializes the calendar popup with parent window and callback function"""
        self.top = tk.Toplevel(parent)
        self.top.title("📅 Select Date")
        self.top.geometry("350x280")
        self.top.resizable(False, False)
        self.callback = callback
        
        self.center_popup(parent)
        self.top.grab_set()
        
        self.today = date.today()
        self.current_year = self.today.year
        self.current_month = self.today.month
        self.selected_date = None
        
        self.create_widgets()
        self.update_calendar()
        
    def center_popup(self, parent):
        """Centers the popup window relative to its parent window"""
        parent_x = parent.winfo_rootx()
        parent_y = parent.winfo_rooty()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        
        popup_width = 350
        popup_height = 280
        
        x = parent_x + (parent_width - popup_width) // 2
        y = parent_y + (parent_height - popup_height) // 2
        
        self.top.geometry(f"{popup_width}x{popup_height}+{x}+{y}")
    
    def create_widgets(self):
        """Creates all UI widgets for the calendar popup"""
        header_frame = tk.Frame(self.top, bg='#8B4513')
        header_frame.pack(fill='x', padx=5, pady=5)
        \
        self.prev_btn = tk.Button(header_frame, text="⬅️", font=("Arial", 10, "bold"),
                                 bg='#D2B48C', fg='black', relief='flat',
                                 command=self.prev_month)
        self.prev_btn.pack(side='left', padx=5)
        
        self.month_label = tk.Label(header_frame, text="", font=("Arial", 14, "bold"),
                                   bg='#8B4513', fg='white')
        self.month_label.pack(side='left', expand=True)
        
        self.next_btn = tk.Button(header_frame, text="➡️", font=("Arial", 10, "bold"),
                                 bg='#D2B48C', fg='black', relief='flat',
                                 command=self.next_month)
        self.next_btn.pack(side='right', padx=5)
        
        days_frame = tk.Frame(self.top, bg='white')
        days_frame.pack(fill='x', padx=5, pady=(0, 5))
        
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        for day in days:
            tk.Label(days_frame, text=day, font=("Arial", 10, "bold"),
                    bg='white', fg='#8B4513', width=6).pack(side='left')
        
        self.calendar_frame = tk.Frame(self.top, bg='white')
        self.calendar_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        button_frame = tk.Frame(self.top, bg='white')
        button_frame.pack(fill='x', padx=5, pady=5)
        
        tk.Button(button_frame, text="📅 Today", font=("Arial", 10),
                 bg='#8B4513', fg='white', relief='raised',
                 command=self.select_today).pack(side='left', padx=5)
        
        tk.Button(button_frame, text="❌ Cancel", font=("Arial", 10),
                 bg='#666666', fg='white', relief='raised',
                 command=self.top.destroy).pack(side='right', padx=5)
        
        self.ok_btn = tk.Button(button_frame, text="✅ OK", font=("Arial", 10),
                               bg='#8B4513', fg='white', relief='raised',
                               command=self.confirm_selection, state='disabled')
        self.ok_btn.pack(side='right', padx=5)
    
    def update_calendar(self):
        """Updates the calendar display with the current month and year"""
        for widget in self.calendar_frame.winfo_children():
            widget.destroy()
        
        month_names = ["January", "February", "March", "April", "May", "June",
                      "July", "August", "September", "October", "November", "December"]
        self.month_label.config(text=f"{month_names[self.current_month-1]} {self.current_year}")
        
        first_day, num_days = calendar.monthrange(self.current_year, self.current_month)
        
        for i in range(first_day):
            tk.Label(self.calendar_frame, text="", bg='white', width=4).grid(
                row=0, column=i, padx=2, pady=2)
        
        row = 0
        col = first_day
        
        for day in range(1, num_days + 1):
            current_date = date(self.current_year, self.current_month, day)
            is_past = current_date < self.today
            is_today = current_date == self.today
            
            btn = tk.Button(self.calendar_frame, text=str(day), font=("Arial", 10),
                           width=4, relief='flat',
                           command=lambda d=day: self.select_date(d))
            
            if is_today:
                btn.config(bg='#FFD700', fg='black')
            elif is_past:
                btn.config(bg='#f0f0f0', fg='#999999', state='disabled')
            else:
                btn.config(bg='white', fg='black')
            
            btn.grid(row=row, column=col, padx=2, pady=2)
            
            col += 1
            if col > 6:
                col = 0
                row += 1
    
    def prev_month(self):
        """Navigates to the previous month in the calendar"""
        if self.current_month == 1:
            self.current_month = 12
            self.current_year -= 1
        else:
            self.current_month -= 1
        self.update_calendar()
    
    def next_month(self):
        """Navigates to the next month in the calendar"""
        if self.current_month == 12:
            self.current_month = 1
            self.current_year += 1
        else:
            self.current_month += 1
        self.update_calendar()
    
    def select_date(self, day):
        """Handles date selection when a day button is clicked"""
        for widget in self.calendar_frame.winfo_children():
            if isinstance(widget, tk.Button):
                btn_day = int(widget.cget('text'))
                current_date = date(self.current_year, self.current_month, btn_day)
                is_today = current_date == self.today
                
                if is_today:
                    widget.config(bg='#FFD700', fg='black')
                elif current_date >= self.today:
                    widget.config(bg='white', fg='black')
        
        for widget in self.calendar_frame.winfo_children():
            if isinstance(widget, tk.Button) and widget.cget('text') == str(day):
                widget.config(bg='#8B4513', fg='white')
                self.selected_date = date(self.current_year, self.current_month, day)
                self.ok_btn.config(state='normal')
                break
    
    def select_today(self):
        """Selects today's date and updates the calendar display"""
        today = date.today()
        self.current_year = today.year
        self.current_month = today.month
        self.update_calendar()
        self.select_date(today.day)
    
    def confirm_selection(self):
        """Confirms the selected date and calls the callback function with the date string"""
        if self.selected_date:
            date_str = self.selected_date.strftime("%Y-%m-%d")
            self.callback(date_str)
            self.top.destroy()

# =================== MAIN APPLICATION ===================
class SalonManagementSystem:
    """Main salon management system application class"""
    def __init__(self, root):
        """Initializes the main application window and shows the appointments screen"""
        self.root = root
        self.root.title("💇 Salon & Spa Management System")
        self.root.geometry("1200x700")
        self.root.configure(bg='#f8f9fa')
        self.center_window(1200, 700)
        self.show_appointments()
    
    def center_window(self, width, height):
        """Centers the main application window on the screen"""
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def clear_window(self):
        """Clears all widgets from the main window to prepare for new content"""
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def create_navigation_buttons(self, nav_frame):
        """Creates the navigation button bar with links to different system modules"""
        nav_buttons = [
            ("📅 Appointments", self.show_appointments),
            ("👥 Queue", self.show_queue),
            ("💰 Payments", self.show_payments),
            ("📊 History", self.show_history),
            ("✂️ Services", self.show_services),
            ("👨‍💼 Employees", self.show_employees),
            ("🚪 Exit", self.root.quit)
        ]
        
        for text, command in nav_buttons:
            btn = tk.Button(nav_frame, text=text, font=("Arial", 9, "bold"),
                            bg='#D2B48C', fg='black', relief='raised',
                            command=command, padx=8, pady=6, bd=2)
            btn.pack(side='left', padx=2)

    # =================== QUEUE MANAGEMENT ===================
    def show_queue(self):
        """Displays the queue management screen showing all walk-in customers waiting for service"""
        self.clear_window()
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        header = tk.Frame(self.root, bg='#8B4513', height=80)
        header.grid(row=0, column=0, sticky='ew', padx=10, pady=10)
        header.grid_propagate(False)
        header.grid_columnconfigure(1, weight=1)
        
        tk.Label(header, text="💇 Salon & Spa Management System", font=("Arial", 20, "bold"), 
                 bg='#8B4513', fg='white').grid(row=0, column=0, padx=20, pady=20, sticky='w')
        
        nav_frame = tk.Frame(header, bg='#8B4513')
        nav_frame.grid(row=0, column=1, padx=20, sticky='e')
        
        self.create_navigation_buttons(nav_frame)
        
        self.content_frame = tk.Frame(self.root, bg='#f8f9fa')
        self.content_frame.grid(row=1, column=0, sticky='nsew', padx=10, pady=10)
        
        header_frame = tk.Frame(self.content_frame, bg='#f8f9fa')
        header_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(header_frame, text="👥 Current Queue (Walk-ins)", font=("Arial", 18, "bold"), bg='#f8f9fa').pack(side='left')
        
        button_frame = tk.Frame(header_frame, bg='#f8f9fa')
        button_frame.pack(side='right')
                  
        tk.Button(button_frame, text="▶️ Start Service", bg='#4CAF50', fg='white',
                  font=("Arial", 10, "bold"), command=self.process_queue_item, padx=15, pady=8).pack(side='left', padx=5)
        
        tk.Button(button_frame, text="❌ Cancel Queue", bg='#f44336', fg='white',
                  font=("Arial", 10, "bold"), command=self.cancel_queue_item, padx=15, pady=8).pack(side='left', padx=5)
        
        # Notebook with tabs for different service categories
        notebook = ttk.Notebook(self.content_frame)
        notebook.pack(fill='both', expand=True, pady=(10, 0))
        
        all_frame = tk.Frame(notebook, bg='#f8f9fa')
        notebook.add(all_frame, text="👥 All Queue")
        
        categories = ["💇 Hair", "💅 Nails", "🧖 Facial", "💆 Massage", "🧖‍♀️ Waxing", "📦 Package"]
        self.category_frames = {}
        self.category_trees = {}
        
        for category in categories:
            frame = tk.Frame(notebook, bg='#f8f9fa')
            notebook.add(frame, text=category)
            self.category_frames[category] = frame
        
        columns = ("Customer", "Services", "Category", "Total Duration", "Status", "Assigned Employee", "Time Added")
        self.queue_tree = ttk.Treeview(all_frame, columns=columns, show='headings', height=15)
        
        column_widths = {
            "Customer": 150, "Services": 180, "Category": 100,
            "Total Duration": 120, "Status": 120, "Assigned Employee": 150, "Time Added": 150
        }
        
        for col in columns:
            self.queue_tree.heading(col, text=col)
            self.queue_tree.column(col, width=column_widths[col], anchor='center')
        
        scrollbar = ttk.Scrollbar(all_frame, orient='vertical', command=self.queue_tree.yview)
        self.queue_tree.configure(yscrollcommand=scrollbar.set)
        
        self.queue_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        for category in categories:
            frame = self.category_frames[category]
            
            cat_columns = ("Customer", "Services", "Total Duration", "Status", "Assigned Employee", "Time Added")
            cat_tree = ttk.Treeview(frame, columns=cat_columns, show='headings', height=15)
            
            cat_column_widths = {
                "Customer": 150, "Services": 180,
                "Total Duration": 120, "Status": 120, "Assigned Employee": 150, "Time Added": 150
            }
            
            for col in cat_columns:
                cat_tree.heading(col, text=col)
                cat_tree.column(col, width=cat_column_widths[col], anchor='center')
            
            cat_scrollbar = ttk.Scrollbar(frame, orient='vertical', command=cat_tree.yview)
            cat_tree.configure(yscrollcommand=cat_scrollbar.set)
            
            cat_tree.pack(side='left', fill='both', expand=True)
            cat_scrollbar.pack(side='right', fill='y')
            
            self.category_trees[category] = cat_tree
        
        self.load_queue()
    
    def load_queue(self):
        """Loads queue data from the database and displays it in the treeview widgets"""
        for item in self.queue_tree.get_children():
            self.queue_tree.delete(item)
        
        for category in self.category_trees:
            for item in self.category_trees[category].get_children():
                self.category_trees[category].delete(item)
        
        rows = get_queue_items()
        
        category_queue_items = {}
        
        for category in self.category_trees:
            category_queue_items[category] = []
        
        # Group customers by employee for better organization
        employee_customers = {}
        
        for row in rows:
            queue_id, name, services, categories_str, duration, status, employee_id, employee_name, added = row
            
            emp_key = employee_id if employee_id else "Not Assigned"
            
            if emp_key not in employee_customers:
                employee_customers[emp_key] = []
            
            employee_customers[emp_key].append({
                'queue_id': queue_id,
                'name': name,
                'services': services,
                'categories_str': categories_str,
                'duration': duration,
                'employee_name': employee_name if employee_name else "Not Assigned",
                'added': added
            })
        
        # Insert grouped customers into the treeview
        for emp_key, customers in employee_customers.items():
            customers.sort(key=lambda x: x['added'])
            
            for i, customer in enumerate(customers):
                name = customer['name']
                services = customer['services']
                categories_str = customer['categories_str']
                duration = customer['duration']
                employee_name = customer['employee_name']
                added = customer['added'] 
                
                # Split categories and clean them up
                categories = [cat.strip() for cat in categories_str.split(',')] if categories_str else []
                
                duration_str = format_duration(duration)
                categories_str_display = ', '.join(categories) if categories else "Mixed"
                
                # Determine position in queue for display
                if i == 0:
                    wait_status = "Next in Line"
                else:
                    wait_status = f"Position {i+1}"
                
                try:
                    dt_obj = datetime.strptime(added, "%Y-%m-%d %H:%M:%S")
                    time_str = dt_obj.strftime("%I:%M %p")
                except:
                    time_str = added
                
                self.queue_tree.insert('', 'end', values=(
                    name, services, categories_str_display, duration_str, 
                    wait_status, employee_name, time_str
                ))
                
                # Add to category-specific queues
                # Map database categories to GUI category tabs
                category_map = {
                    "💇 Hair": ["Hair", "💇 Hair"],
                    "💅 Nails": ["Nails", "💅 Nails"],
                    "🧖 Facial": ["Facial", "🧖 Facial"],
                    "💆 Massage": ["Massage", "💆 Massage"],
                    "🧖‍♀️ Waxing": ["Waxing", "🧖‍♀️ Waxing"],
                    "📦 Package": ["Package", "📦 Package"]
                }
                
                for db_category in categories:
                    # Find which GUI category this belongs to
                    for gui_category, possible_names in category_map.items():
                        if any(db_category in name or name in db_category for name in possible_names):
                            category_queue_items[gui_category].append({
                                'name': name,
                                'services': services,
                                'duration': duration,
                                'employee_name': employee_name,
                                'added': added,
                                'position': i
                            })
                            break
        
        # Load category-specific queues into their respective treeviews
        for gui_category in self.category_trees:
            items = category_queue_items[gui_category]
            
            # Group items by employee within the category
            cat_employee_items = {}
            for item in items:
                emp_name = item['employee_name']
                if emp_name not in cat_employee_items:
                    cat_employee_items[emp_name] = []
                cat_employee_items[emp_name].append(item)
            
            # Sort each employee's customers by position
            for emp_name, emp_items in cat_employee_items.items():
                emp_items.sort(key=lambda x: x['position'])
                
                for i, item in enumerate(emp_items):
                    duration_str = format_duration(item['duration'])
                    
                    if i == 0:
                        wait_status = "Next in Category"
                    else:
                        wait_status = f"Position {i+1}"
                    
                    try:
                        dt_obj = datetime.strptime(item['added'], "%Y-%m-%d %H:%M:%S")
                        time_str = dt_obj.strftime("%I:%M %p")
                    except:
                        time_str = item['added']
                    
                    self.category_trees[gui_category].insert('', 'end', 
                        values=(item['name'], item['services'], duration_str, 
                               wait_status, item['employee_name'], time_str))
            
            # If no customers in this category, show placeholder message
            if len(items) == 0:
                self.category_trees[gui_category].insert('', 'end', 
                    values=("No customers in queue", "", "", "", "", ""))
        
        # If no customers at all, show placeholder in main queue
        if len(rows) == 0:
            self.queue_tree.insert('', 'end', 
                values=("No customers in queue", "", "", "", "", "", ""))

    def process_queue_item(self):
        """Starts service for a selected queue item, creating appointment and payment records"""
        notebook = self.content_frame.winfo_children()[1]
        current_tab = notebook.select()
        tab_text = notebook.tab(current_tab, "text")
        
        if tab_text == "👥 All Queue":
            selected_item = self.queue_tree.selection()
            tree = self.queue_tree
        else:
            selected_item = self.category_trees[tab_text].selection()
            tree = self.category_trees[tab_text]
        
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a customer from the queue to start service.")
            return
        
        customer_name = tree.item(selected_item[0])['values'][0]
        
        queue_data = get_queue_item_by_customer(customer_name)
        
        if not queue_data:
            return

        queue_id, cust_name, cust_phone, s_ids, s_names, s_categories, duration, amount, status, assigned_to, employee_id, employee_name, date_added = queue_data
        
        # Check if employee is already assigned to the queue item
        if employee_id and employee_name:
            emp_id = employee_id
            emp_name = employee_name
            
            update_queue_status(queue_id, 'In Service')
            
            c_id = get_customer_by_name(cust_name)
            
            now = datetime.now()
            curr_date = now.strftime("%Y-%m-%d")
            curr_time = now.strftime("%H:%M")
            
            appointment_id = create_appointment(
                c_id, cust_name, cust_phone, s_ids, s_names, amount, 
                curr_date, curr_time, 'Walk-in', 'In Progress', emp_id, emp_name
            )
            
            create_payment(appointment_id, cust_name, amount)
            
            messagebox.showinfo("Success", f"Service started!\nAssigned to: {emp_name}\nAppointment and Payment records created.")
            self.load_queue()
        else:
            # No employee assigned - show dialog to assign an employee
            dialog = tk.Toplevel(self.root)
            dialog.title("▶️ Start Service - Assign Employee")
            dialog.geometry("500x350")
            self.center_dialog(dialog, 500, 350)
            
            tk.Label(dialog, text=f"Starting Service for: {cust_name}", 
                    font=("Arial", 12, "bold")).pack(pady=10)
            
            tk.Label(dialog, text=f"Services: {s_names}", 
                    font=("Arial", 10), wraplength=450).pack(pady=5)
            
            tk.Label(dialog, text=f"Categories: {s_categories}", 
                    font=("Arial", 10), wraplength=450).pack(pady=5)
            
            tk.Label(dialog, text="Assign Employee:", 
                    font=("Arial", 11)).pack(pady=(15, 5))
            
            employees = get_active_employees()
            
            emp_display = []
            emp_map = {}
            for eid, name, spec in employees:
                d_name = f"{name} - {spec}"
                emp_display.append(d_name)
                emp_map[d_name] = (eid, name)
                
            emp_combo = ttk.Combobox(dialog, values=emp_display, state='readonly', width=40)
            emp_combo.pack(pady=5)
            
            def confirm_start():
                if not emp_combo.get():
                    messagebox.showerror("Error", "Please assign an employee.")
                    return
                
                emp_id, emp_name = emp_map[emp_combo.get()]
                
                update_queue_status(queue_id, 'In Service')
                
                c_id = get_customer_by_name(cust_name)
                
                now = datetime.now()
                curr_date = now.strftime("%Y-%m-%d")
                curr_time = now.strftime("%H:%M")
                
                appointment_id = create_appointment(
                    c_id, cust_name, cust_phone, s_ids, s_names, amount, 
                    curr_date, curr_time, 'Walk-in', 'In Progress', emp_id, emp_name
                )
                
                create_payment(appointment_id, cust_name, amount)
                
                messagebox.showinfo("Success", f"Service started!\nAssigned to: {emp_name}\nAppointment and Payment records created.")
                dialog.destroy()
                self.load_queue()
                
            tk.Button(dialog, text="✅ Confirm Start", bg='#4CAF50', fg='white', font=("Arial", 11, "bold"),
                     command=confirm_start).pack(pady=20)

    def cancel_queue_item(self):
        """Cancels a selected queue item by updating its status to 'Cancelled'"""
        notebook = self.content_frame.winfo_children()[1]
        current_tab = notebook.select()
        tab_text = notebook.tab(current_tab, "text")
        
        if tab_text == "👥 All Queue":
            selected_item = self.queue_tree.selection()
        else:
            selected_item = self.category_trees[tab_text].selection()
        
        if not selected_item:
            messagebox.showwarning("Warning", "Select a customer to cancel.")
            return
        
        if tab_text == "👥 All Queue":
            customer_name = self.queue_tree.item(selected_item[0])['values'][0]
        else:
            customer_name = self.category_trees[tab_text].item(selected_item[0])['values'][0]
        
        if messagebox.askyesno("Confirm", f"Remove {customer_name} from queue?"):
            cancel_queue_item(customer_name)
            self.load_queue()

    # =================== SERVICES MANAGEMENT ===================
    def show_services(self):
        """Displays the services management screen for viewing, adding, and editing services"""
        self.clear_window()
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        header = tk.Frame(self.root, bg='#8B4513', height=80)
        header.grid(row=0, column=0, sticky='ew', padx=10, pady=10)
        header.grid_propagate(False)
        header.grid_columnconfigure(1, weight=1)
        
        tk.Label(header, text="💇 Salon & Spa Management System", font=("Arial", 20, "bold"), 
                 bg='#8B4513', fg='white').grid(row=0, column=0, padx=20, pady=20, sticky='w')
        
        nav_frame = tk.Frame(header, bg='#8B4513')
        nav_frame.grid(row=0, column=1, padx=20, sticky='e')
        
        self.create_navigation_buttons(nav_frame)
        
        self.content_frame = tk.Frame(self.root, bg='#f8f9fa')
        self.content_frame.grid(row=1, column=0, sticky='nsew', padx=10, pady=10)
        
        # Service filter frame for category and status filtering
        self.top_label = tk.Label(self.content_frame, text="", 
                                 font=("Arial", 16, "bold"), bg='#f8f9fa', fg='#2196F3')
        self.top_label.pack(anchor='w', pady=(0, 10))
        
        filter_frame = tk.Frame(self.content_frame, bg='#f8f9fa')
        filter_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(filter_frame, text="🔍 Filter by Category:", font=("Arial", 12, "bold"),
                bg='#f8f9fa').pack(side='left', padx=(0, 10))
        
        categories = ["All"] + get_service_categories()
        
        self.category_combo = ttk.Combobox(filter_frame, font=("Arial", 10), 
                                          values=categories, state="readonly", width=20)
        self.category_combo.set("All")
        self.category_combo.pack(side='left', padx=(0, 10))
        
        tk.Label(filter_frame, text="🔍 Filter by Status:", font=("Arial", 12, "bold"),
                bg='#f8f9fa').pack(side='left', padx=(20, 10))
        
        self.status_combo = ttk.Combobox(filter_frame, font=("Arial", 10),
                                        values=["All", "Active", "Inactive"], 
                                        state="readonly", width=15)
        self.status_combo.set("Active")
        self.status_combo.pack(side='left', padx=(0, 10))
        
        self.category_combo.bind("<<ComboboxSelected>>", lambda e: self.filter_services())
        self.status_combo.bind("<<ComboboxSelected>>", lambda e: self.filter_services())
        
        header_frame = tk.Frame(self.content_frame, bg='#f8f9fa')
        header_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(header_frame, text="✂️ Services Management", font=("Arial", 18, "bold"),
                bg='#f8f9fa').pack(side='left')
        
        button_frame = tk.Frame(header_frame, bg='#f8f9fa')
        button_frame.pack(side='right')
        
        tk.Button(button_frame, text="➕ Add Service", font=("Arial", 10, "bold"),
                 bg='#8B4513', fg='white', relief='raised',
                 command=self.add_service, padx=15, pady=8).pack(side='left', padx=5)
        
        tk.Button(button_frame, text="✏️ Edit Service", font=("Arial", 10, "bold"),
                 bg='#4CAF50', fg='white', relief='raised',
                 command=self.edit_service, padx=15, pady=8).pack(side='left', padx=5)
        
        list_frame = tk.Frame(self.content_frame, bg='#f8f9fa')
        list_frame.pack(fill='both', expand=True)
        
        columns = ("Name", "Description", "Price", "Duration", "Category", "Status")
        self.services_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        column_widths = {
            "Name": 150, "Description": 200, "Price": 100,
            "Duration": 80, "Category": 100, "Status": 100
        }
        
        for col in columns:
            self.services_tree.heading(col, text=col)
            self.services_tree.column(col, width=column_widths[col], anchor='center')
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.services_tree.yview)
        self.services_tree.configure(yscrollcommand=scrollbar.set)
        
        self.services_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.services_tree.bind('<Double-1>', lambda e: self.edit_service())
        
        self.filter_services()
    
    def filter_services(self):
        """Filters services based on selected category and status filters"""
        category = self.category_combo.get()
        status = self.status_combo.get()
        
        if not category:
            category = "All"
        if not status:
            status = "Active"
        
        self.load_services(category, status)
    
    def load_services(self, category_filter=None, status_filter=None):
        """Loads services from the database and displays them based on filters"""
        for item in self.services_tree.get_children():
            self.services_tree.delete(item)
        
        rows = get_all_services(category_filter, status_filter)
        
        for row in rows:
            formatted_row = list(row[:-1])
            formatted_row[2] = f"₱{formatted_row[2]:.2f}"
            formatted_row[3] = format_duration(formatted_row[3])
            
            self.services_tree.insert('', 'end', values=formatted_row, tags=(row[5],))
        
        self.services_tree.tag_configure('Active', foreground='black')
        self.services_tree.tag_configure('Inactive', foreground='red')
        
        count = len(rows)
        
        count_text = f"Total Services: {count}"
        if category_filter != "All":
            count_text = f"Total {category_filter} Services: {count}"
        
        if status_filter != "All":
            count_text += f" ({status_filter})"
        
        self.top_label.config(text=count_text)
    
    def add_service(self):
        """Opens a dialog to add a new service to the system"""
        dialog = tk.Toplevel(self.root)
        dialog.title("➕ Add New Service")
        dialog.geometry("400x550")
        self.center_dialog(dialog, 400, 550)
        
        tk.Label(dialog, text="Service Name:", font=("Arial", 12)).pack(pady=(15, 5), anchor='w', padx=20)
        name_entry = tk.Entry(dialog, font=("Arial", 12))
        name_entry.pack(fill='x', padx=20)
        
        tk.Label(dialog, text="Description:", font=("Arial", 12)).pack(pady=(15, 5), anchor='w', padx=20)
        desc_text = tk.Text(dialog, height=4, font=("Arial", 12))
        desc_text.pack(fill='both', padx=20)
        
        tk.Label(dialog, text="Price (PHP):", font=("Arial", 12)).pack(pady=(15, 5), anchor='w', padx=20)
        price_entry = tk.Entry(dialog, font=("Arial", 12))
        price_entry.pack(fill='x', padx=20)
        
        tk.Label(dialog, text="Duration (minutes):", font=("Arial", 12)).pack(pady=(15, 5), anchor='w', padx=20)
        duration_entry = tk.Entry(dialog, font=("Arial", 12))
        duration_entry.pack(fill='x', padx=20)
        
        tk.Label(dialog, text="Category:", font=("Arial", 12)).pack(pady=(15, 5), anchor='w', padx=20)
        
        categories = get_service_categories()
        
        common_categories = ["💇 Hair", "💅 Nails", "🧖 Facial", "💆 Massage", "🧖‍♀️ Waxing", "📦 Package"]
        for cat in common_categories:
            if cat not in categories:
                categories.append(cat)
        
        category_frame = tk.Frame(dialog)
        category_frame.pack(fill='x', padx=20)
        
        category_combo = ttk.Combobox(category_frame, font=("Arial", 12), values=categories)
        category_combo.pack(side='left', fill='x', expand=True)
        
        # Service status radio buttons for active/inactive
        tk.Label(dialog, text="Status:", font=("Arial", 12)).pack(pady=(15, 5), anchor='w', padx=20)
        status_frame = tk.Frame(dialog)
        status_frame.pack(fill='x', padx=20)
        
        status_var = tk.StringVar(value="Active")
        tk.Radiobutton(status_frame, text="✅ Active", variable=status_var, 
                      value="Active", font=("Arial", 10)).pack(side='left', padx=10)
        tk.Radiobutton(status_frame, text="❌ Inactive", variable=status_var, 
                      value="Inactive", font=("Arial", 10)).pack(side='left', padx=10)
        
        def save_service():
            name = name_entry.get().strip()
            description = desc_text.get("1.0", tk.END).strip()
            price = price_entry.get().strip()
            duration = duration_entry.get().strip()
            category = category_combo.get().strip()
            status = status_var.get()
            
            if not name or not price or not category:
                messagebox.showerror("Error", "Service name, price and category are required.")
                return
            
            try:
                price_val = float(price)
                duration_val = int(duration) if duration else 0
            except ValueError:
                messagebox.showerror("Error", "Price must be a number and duration an integer.")
                return
            
            is_active = 1 if status == "Active" else 0
            
            add_service(name, description, price_val, duration_val, category, is_active)
            messagebox.showinfo("Success", "Service added successfully.")
            dialog.destroy()
            self.filter_services()
        
        save_btn = tk.Button(dialog, text="💾 Save Service", bg='#8B4513', fg='white',
                             font=("Arial", 12, "bold"), command=save_service)
        save_btn.pack(pady=20)
    
    def edit_service(self):
        """Opens a dialog to edit an existing service's details"""
        selected_item = self.services_tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a service to edit.")
            return
        
        service_name = self.services_tree.item(selected_item[0])['values'][0]
        
        service = get_service_by_name(service_name)
        
        if not service:
            messagebox.showerror("Error", "Service not found.")
            return
        
        service_id, name, description, price, duration, category, is_active = service
        
        dialog = tk.Toplevel(self.root)
        dialog.title("✏️ Edit Service")
        dialog.geometry("500x550")
        self.center_dialog(dialog, 500, 550)
        
        tk.Label(dialog, text="Service Name:", font=("Arial", 12)).pack(pady=(15, 5), anchor='w', padx=20)
        name_entry = tk.Entry(dialog, font=("Arial", 12))
        name_entry.insert(0, name)
        name_entry.pack(fill='x', padx=20)
        
        tk.Label(dialog, text="Description:", font=("Arial", 12)).pack(pady=(15, 5), anchor='w', padx=20)
        desc_text = tk.Text(dialog, height=4, font=("Arial", 12))
        desc_text.insert("1.0", description)
        desc_text.pack(fill='both', padx=20)
        
        tk.Label(dialog, text="Price (PHP):", font=("Arial", 12)).pack(pady=(15, 5), anchor='w', padx=20)
        price_entry = tk.Entry(dialog, font=("Arial", 12))
        price_entry.insert(0, str(price))
        price_entry.pack(fill='x', padx=20)
        
        tk.Label(dialog, text="Duration (minutes):", font=("Arial", 12)).pack(pady=(15, 5), anchor='w', padx=20)
        duration_entry = tk.Entry(dialog, font=("Arial", 12))
        duration_entry.insert(0, str(duration))
        duration_entry.pack(fill='x', padx=20)
        
        tk.Label(dialog, text="Category:", font=("Arial", 12)).pack(pady=(15, 5), anchor='w', padx=20)
        
        categories = get_service_categories()
        
        common_categories = ["💇 Hair", "💅 Nails", "🧖 Facial", "💆 Massage", "🧖‍♀️ Waxing", "📦 Package"]
        for cat in common_categories:
            if cat not in categories:
                categories.append(cat)
        
        category_frame = tk.Frame(dialog)
        category_frame.pack(fill='x', padx=20)
        
        category_combo = ttk.Combobox(category_frame, font=("Arial", 12), values=categories)
        category_combo.set(category)
        category_combo.pack(side='left', fill='x', expand=True)
        
        # Service status radio buttons for active/inactive
        tk.Label(dialog, text="Status:", font=("Arial", 12)).pack(pady=(15, 5), anchor='w', padx=20)
        status_frame = tk.Frame(dialog)
        status_frame.pack(fill='x', padx=20)
        
        status_var = tk.StringVar(value="Active" if is_active == 1 else "Inactive")
        tk.Radiobutton(status_frame, text="✅ Active", variable=status_var, 
                      value="Active", font=("Arial", 10)).pack(side='left', padx=10)
        tk.Radiobutton(status_frame, text="❌ Inactive", variable=status_var, 
                      value="Inactive", font=("Arial", 10)).pack(side='left', padx=10)
        
        def update_service_func():
            new_name = name_entry.get().strip()
            new_description = desc_text.get("1.0", tk.END).strip()
            new_price = price_entry.get().strip()
            new_duration = duration_entry.get().strip()
            new_category = category_combo.get().strip()
            new_status = status_var.get()
            
            if not new_name or not new_price or not new_category:
                messagebox.showerror("Error", "Service name, price and category are required.")
                return
            
            try:
                price_val = float(new_price)
                duration_val = int(new_duration) if new_duration else 0
            except ValueError:
                messagebox.showerror("Error", "Price must be a number and duration an integer.")
                return
            
            new_is_active = 1 if new_status == "Active" else 0
            
            update_service(service_id, new_name, new_description, price_val, duration_val, new_category, new_is_active)
            messagebox.showinfo("Success", "Service updated successfully.")
            dialog.destroy()
            self.filter_services()
        
        # Delete service option
        def delete_service_func():
            if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this service?"):
                delete_service(service_id)
                messagebox.showinfo("Success", "Service deleted successfully.")
                dialog.destroy()
                self.filter_services()
        
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="💾 Update Service", bg='#4CAF50', fg='white',
                 font=("Arial", 12, "bold"), command=update_service_func, padx=10).pack(side='left', padx=5)
        
        tk.Button(button_frame, text="🗑️ Delete Service", bg='#f44336', fg='white',
                 font=("Arial", 12, "bold"), command=delete_service_func, padx=10).pack(side='left', padx=5)
        
        tk.Button(button_frame, text="❌ Cancel", bg='#6c757d', fg='white',
                 font=("Arial", 12, "bold"), command=dialog.destroy, padx=10).pack(side='left', padx=5)

    # =================== EMPLOYEES MANAGEMENT ===================
    def show_employees(self):
        """Displays the employees management screen for viewing, adding, and editing employees"""
        self.clear_window()
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        header = tk.Frame(self.root, bg='#8B4513', height=80)
        header.grid(row=0, column=0, sticky='ew', padx=10, pady=10)
        header.grid_propagate(False)
        header.grid_columnconfigure(1, weight=1)
        
        tk.Label(header, text="💇 Salon & Spa Management System", font=("Arial", 20, "bold"), 
                 bg='#8B4513', fg='white').grid(row=0, column=0, padx=20, pady=20, sticky='w')
        
        nav_frame = tk.Frame(header, bg='#8B4513')
        nav_frame.grid(row=0, column=1, padx=20, sticky='e')
        
        self.create_navigation_buttons(nav_frame)
        
        self.content_frame = tk.Frame(self.root, bg='#f8f9fa')
        self.content_frame.grid(row=1, column=0, sticky='nsew', padx=10, pady=10)
        
        rows = get_all_employees()
        total_employees = len([r for r in rows if 'Active' in r])
        
        top_label = tk.Label(self.content_frame, text=f"👨‍💼 Total Employees: {total_employees}", 
                             font=("Arial", 16, "bold"), bg='#f8f9fa', fg='#FF9800')
        top_label.pack(anchor='w', pady=(0, 10))
        
        header_frame = tk.Frame(self.content_frame, bg='#f8f9fa')
        header_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(header_frame, text="👨‍💼 Employees Management", font=("Arial", 18, "bold"),
                bg='#f8f9fa').pack(side='left')
        
        button_frame = tk.Frame(header_frame, bg='#f8f9fa')
        button_frame.pack(side='right')
        
        tk.Button(button_frame, text="➕ Add Employee", font=("Arial", 10, "bold"),
                 bg='#8B4513', fg='white', relief='raised',
                 command=self.add_employee, padx=15, pady=8).pack(side='left', padx=5)
        
        tk.Button(button_frame, text="✏️ Edit Employee", font=("Arial", 10, "bold"),
                 bg='#4CAF50', fg='white', relief='raised',
                 command=self.edit_employee, padx=15, pady=8).pack(side='left', padx=5)
        
        list_frame = tk.Frame(self.content_frame, bg='#f8f9fa')
        list_frame.pack(fill='both', expand=True)
        
        columns = ("Name", "Email", "Phone", "Specialization", "Status")
        self.employees_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        column_widths = {
            "Name": 150, "Email": 150, "Phone": 100,
            "Specialization": 150, "Status": 100
        }
        
        for col in columns:
            self.employees_tree.heading(col, text=col)
            self.employees_tree.column(col, width=column_widths[col], anchor='center')
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.employees_tree.yview)
        self.employees_tree.configure(yscrollcommand=scrollbar.set)
        
        self.employees_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.employees_tree.bind('<Double-1>', lambda e: self.edit_employee())
        
        self.load_employees()
    
    def load_employees(self):
        """Loads employee data from the database and displays it in the treeview"""
        for item in self.employees_tree.get_children():
            self.employees_tree.delete(item)
        
        rows = get_all_employees()
        
        for row in rows:
            self.employees_tree.insert('', 'end', values=row)
    
    def add_employee(self):
        """Opens a dialog to add a new employee to the system"""
        dialog = tk.Toplevel(self.root)
        dialog.title("➕ Add New Employee")
        dialog.geometry("400x450")
        self.center_dialog(dialog, 400, 450)
        
        tk.Label(dialog, text="Name:", font=("Arial", 12)).pack(pady=(15, 5), anchor='w', padx=20)
        name_entry = tk.Entry(dialog, font=("Arial", 12))
        name_entry.pack(fill='x', padx=20)
        
        tk.Label(dialog, text="Email:", font=("Arial", 12)).pack(pady=(15, 5), anchor='w', padx=20)
        email_entry = tk.Entry(dialog, font=("Arial", 12))
        email_entry.pack(fill='x', padx=20)
        
        tk.Label(dialog, text="Phone:", font=("Arial", 12)).pack(pady=(15, 5), anchor='w', padx=20)
        phone_entry = tk.Entry(dialog, font=("Arial", 12))
        phone_entry.pack(fill='x', padx=20)
        
        tk.Label(dialog, text="Specialization:", font=("Arial", 12)).pack(pady=(15, 5), anchor='w', padx=20)
        specialization_entry = tk.Entry(dialog, font=("Arial", 12))
        specialization_entry.pack(fill='x', padx=20)
        
        # Employee status radio buttons for active/inactive
        tk.Label(dialog, text="Status:", font=("Arial", 12)).pack(pady=(15, 5), anchor='w', padx=20)
        status_frame = tk.Frame(dialog)
        status_frame.pack(fill='x', padx=20)
        
        status_var = tk.StringVar(value="Active")
        tk.Radiobutton(status_frame, text="✅ Active", variable=status_var, 
                      value="Active", font=("Arial", 10)).pack(side='left', padx=10)
        tk.Radiobutton(status_frame, text="❌ Inactive", variable=status_var, 
                      value="Inactive", font=("Arial", 10)).pack(side='left', padx=10)
        
        def save_employee():
            name = name_entry.get().strip()
            email = email_entry.get().strip()
            phone = phone_entry.get().strip()
            specialization = specialization_entry.get().strip()
            status = status_var.get()
            
            if not name:
                messagebox.showerror("Error", "Employee name is required.")
                return
            
            is_active = 1 if status == "Active" else 0
            
            add_employee(name, email, phone, specialization, is_active)
            messagebox.showinfo("Success", "Employee added successfully.")
            dialog.destroy()
            self.load_employees()
        
        save_btn = tk.Button(dialog, text="💾 Save Employee", bg='#8B4513', fg='white',
                             font=("Arial", 12, "bold"), command=save_employee)
        save_btn.pack(pady=20)
    
    def edit_employee(self):
        """Opens a dialog to edit an existing employee's details"""
        selected_item = self.employees_tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select an employee to edit.")
            return
        
        employee_name = self.employees_tree.item(selected_item[0])['values'][0]
        
        employee = get_employee_by_name(employee_name)
        
        if not employee:
            messagebox.showerror("Error", "Employee not found.")
            return
        
        employee_id, name, email, phone, specialization, is_active = employee
        
        dialog = tk.Toplevel(self.root)
        dialog.title("✏️ Edit Employee")
        dialog.geometry("550x500")
        self.center_dialog(dialog, 550, 500)
        
        main_frame = tk.Frame(dialog, bg='#f8f9fa')
        main_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        tk.Label(main_frame, text="Name:", font=("Arial", 12), bg='#f8f9fa').pack(pady=(5, 5), anchor='w')
        name_entry = tk.Entry(main_frame, font=("Arial", 12))
        name_entry.insert(0, name)
        name_entry.pack(fill='x', pady=(0, 10))
        
        tk.Label(main_frame, text="Email:", font=("Arial", 12), bg='#f8f9fa').pack(pady=(5, 5), anchor='w')
        email_entry = tk.Entry(main_frame, font=("Arial", 12))
        email_entry.insert(0, email)
        email_entry.pack(fill='x', pady=(0, 10))
        
        tk.Label(main_frame, text="Phone:", font=("Arial", 12), bg='#f8f9fa').pack(pady=(5, 5), anchor='w')
        phone_entry = tk.Entry(main_frame, font=("Arial", 12))
        phone_entry.insert(0, phone)
        phone_entry.pack(fill='x', pady=(0, 10))
        
        tk.Label(main_frame, text="Specialization:", font=("Arial", 12), bg='#f8f9fa').pack(pady=(5, 5), anchor='w')
        specialization_entry = tk.Entry(main_frame, font=("Arial", 12))
        specialization_entry.insert(0, specialization)
        specialization_entry.pack(fill='x', pady=(0, 15))
        
        # Employee status radio buttons for active/inactive
        tk.Label(main_frame, text="Status:", font=("Arial", 12), bg='#f8f9fa').pack(pady=(5, 5), anchor='w')
        status_frame = tk.Frame(main_frame, bg='#f8f9fa')
        status_frame.pack(fill='x', pady=(0, 20))
        
        status_var = tk.StringVar(value="Active" if is_active == 1 else "Inactive")
        tk.Radiobutton(status_frame, text="✅ Active", variable=status_var, 
                      value="Active", font=("Arial", 10), bg='#f8f9fa').pack(side='left', padx=10)
        tk.Radiobutton(status_frame, text="❌ Inactive", variable=status_var, 
                      value="Inactive", font=("Arial", 10), bg='#f8f9fa').pack(side='left', padx=10)
        
        def update_employee_func():
            new_name = name_entry.get().strip()
            new_email = email_entry.get().strip()
            new_phone = phone_entry.get().strip()
            new_specialization = specialization_entry.get().strip()
            new_status = status_var.get()
            
            if not new_name:
                messagebox.showerror("Error", "Employee name is required.")
                return
            
            new_is_active = 1 if new_status == "Active" else 0
            
            update_employee(employee_id, new_name, new_email, new_phone, new_specialization, new_is_active)
            messagebox.showinfo("Success", "Employee updated successfully.")
            dialog.destroy()
            self.load_employees()
        
        # Delete employee option
        def delete_employee_func():
            if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this employee?"):
                delete_employee(employee_id)
                messagebox.showinfo("Success", "Employee deleted successfully.")
                dialog.destroy()
                self.load_employees()
        
        button_frame = tk.Frame(main_frame, bg='#f8f9fa')
        button_frame.pack(fill='x', pady=20)
        
        tk.Button(button_frame, text="💾 Update Employee", bg='#4CAF50', fg='white',
                 font=("Arial", 11, "bold"), command=update_employee_func, padx=15, pady=8).grid(row=0, column=0, padx=5)
        
        tk.Button(button_frame, text="🗑️ Delete Employee", bg='#f44336', fg='white',
                 font=("Arial", 11, "bold"), command=delete_employee_func, padx=15, pady=8).grid(row=0, column=1, padx=5)
        
        tk.Button(button_frame, text="❌ Cancel", bg='#6c757d', fg='white',
                 font=("Arial", 11, "bold"), command=dialog.destroy, padx=15, pady=8).grid(row=0, column=2, padx=5)
        
        button_frame.grid_columnconfigure(0, weight=1)
        button_frame.grid_columnconfigure(1, weight=1)
        button_frame.grid_columnconfigure(2, weight=1)

    # =================== APPOINTMENTS ===================
    def show_appointments(self):
        """Displays the appointments management screen for viewing and creating appointments"""
        self.clear_window()
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        header = tk.Frame(self.root, bg='#8B4513', height=80)
        header.grid(row=0, column=0, sticky='ew', padx=10, pady=10)
        header.grid_propagate(False)
        header.grid_columnconfigure(1, weight=1)
        
        tk.Label(header, text="💇 Salon & Spa Management System", font=("Arial", 20, "bold"), 
                 bg='#8B4513', fg='white').grid(row=0, column=0, padx=20, pady=20, sticky='w')
        
        nav_frame = tk.Frame(header, bg='#8B4513')
        nav_frame.grid(row=0, column=1, padx=20, sticky='e')
        
        self.create_navigation_buttons(nav_frame)
        
        self.content_frame = tk.Frame(self.root, bg='#f8f9fa')
        self.content_frame.grid(row=1, column=0, sticky='nsew', padx=10, pady=10)
        
        header_frame = tk.Frame(self.content_frame, bg='#f8f9fa')
        header_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(header_frame, text="📅 Appointments", font=("Arial", 18, "bold"), bg='#f8f9fa').pack(side='left')
        
        button_frame = tk.Frame(header_frame, bg='#f8f9fa')
        button_frame.pack(side='right')
        
        tk.Button(button_frame, text="➕ Create Appointment", bg='#8B4513', fg='white',
                  font=("Arial", 10, "bold"), command=self.create_appointment, padx=15, pady=8).pack(side='left', padx=5)
        tk.Button(button_frame, text="🚶 Walk-in Customer", bg='#8B4513', fg='white',
                  font=("Arial", 10, "bold"), command=self.create_walkin, padx=15, pady=8).pack(side='left', padx=5)
        
        list_frame = tk.Frame(self.content_frame, bg='#f8f9fa')
        list_frame.pack(fill='both', expand=True)
        
        columns = ("Customer", "Phone", "Services", "Date", "Time", "Type", "Status", "Employee")
        self.appointments_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        column_widths = {
            "Customer": 150, "Phone": 120, "Services": 200, "Date": 100,
            "Time": 80, "Type": 100, "Status": 100, "Employee": 120
        }
        
        for col in columns:
            self.appointments_tree.heading(col, text=col)
            self.appointments_tree.column(col, width=column_widths[col], anchor='center')
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.appointments_tree.yview)
        self.appointments_tree.configure(yscrollcommand=scrollbar.set)
        
        self.appointments_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.load_appointments()
    
    def load_appointments(self):
        """Loads appointment data from the database and displays it in the treeview"""
        for item in self.appointments_tree.get_children():
            self.appointments_tree.delete(item)
        
        rows = get_all_appointments()
        
        for row in rows:
            self.appointments_tree.insert('', 'end', values=row)
    
    def create_appointment(self):
        """Opens a dialog to create a new appointment"""
        self.show_appointment_dialog(is_walkin=False)
    
    def create_walkin(self):
        """Opens a dialog to create a walk-in appointment"""
        self.show_appointment_dialog(is_walkin=True)
    
    def show_appointment_dialog(self, is_walkin=False):
        """Displays the appointment creation dialog with appropriate options for walk-ins or regular appointments"""
        dialog = tk.Toplevel(self.root)
        dialog.title("🚶 Create Walk-in Appointment" if is_walkin else "➕ Create Appointment")
        dialog.geometry("500x650")
        dialog.resizable(False, False)
        self.center_dialog(dialog, 500, 650)
        
        self.selected_services_indices = []
        self.service_map = {}
        
        main_frame = tk.Frame(dialog, bg='#f8f9fa')
        main_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        customer_frame = tk.LabelFrame(main_frame, text="👤 Customer Information", font=("Arial", 12, "bold"), bg='#f8f9fa')
        customer_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(customer_frame, text="Customer Name:", font=("Arial", 10), bg='#f8f9fa').grid(row=0, column=0, sticky='w', padx=10, pady=5)
        customer_entry = tk.Entry(customer_frame, font=("Arial", 10))
        customer_entry.grid(row=0, column=1, sticky='ew', padx=10, pady=5, columnspan=2)
        
        tk.Label(customer_frame, text="Phone Number:", font=("Arial", 10), bg='#f8f9fa').grid(row=1, column=0, sticky='w', padx=10, pady=5)
        phone_entry = tk.Entry(customer_frame, font=("Arial", 10))
        phone_entry.grid(row=1, column=1, sticky='ew', padx=10, pady=5, columnspan=2)
        
        customer_frame.columnconfigure(1, weight=1)
        
        # Existing customer selection for appointments (not walk-ins)
        if not is_walkin:
            tk.Label(customer_frame, text="Existing Customer:", font=("Arial", 10), bg='#f8f9fa').grid(row=2, column=0, sticky='w', padx=10, pady=5)
            customers_combo = ttk.Combobox(customer_frame, font=("Arial", 10), state='readonly')
            customers_combo.grid(row=2, column=1, sticky='ew', padx=10, pady=5, columnspan=2)
            
            customers_data = get_customers()
            
            customer_map = {}
            customer_display = []
            for cust_id, name, phone in customers_data:
                display_text = f"{name} ({phone})" if phone else name
                customer_display.append(display_text)
                customer_map[display_text] = (cust_id, name, phone)
            
            customers_combo['values'] = customer_display
            
            def on_customer_select(event):
                selected_display = customers_combo.get()
                if selected_display in customer_map:
                    cust_id, name, phone = customer_map[selected_display]
                    customer_entry.delete(0, tk.END)
                    customer_entry.insert(0, name)
                    phone_entry.delete(0, tk.END)
                    if phone:
                        phone_entry.insert(0, phone)
            
            customers_combo.bind("<<ComboboxSelected>>", on_customer_select)
        
        services_frame = tk.LabelFrame(main_frame, text="✂️ Services Selection (Active Only)", font=("Arial", 12, "bold"), bg='#f8f9fa')
        services_frame.pack(fill='both', expand=True, pady=(0, 10))
        
        listbox_frame = tk.Frame(services_frame, bg='#f8f9fa')
        listbox_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        services_listbox = tk.Listbox(listbox_frame, selectmode='multiple', height=6, font=("Arial", 10))
        services_listbox.pack(side='left', fill='both', expand=True)
        
        listbox_scrollbar = tk.Scrollbar(listbox_frame, orient='vertical', command=services_listbox.yview)
        services_listbox.configure(yscrollcommand=listbox_scrollbar.set)
        listbox_scrollbar.pack(side='right', fill='y')
        
        rows = get_all_services(None, "Active")
        
        for idx, (name, description, price, duration, category, status, sid) in enumerate(rows):
            duration_display = format_duration(duration)
            services_listbox.insert(tk.END, f"{category}: {name} (₱{price:.2f}) [{duration_display}]")
            self.service_map[idx] = (sid, name, price, duration, category)
        
        if not rows:
            services_listbox.insert(tk.END, "No active services available")
            services_listbox.config(state='disabled')
        
        details_frame = tk.LabelFrame(main_frame, text="📋 Appointment Details", font=("Arial", 12, "bold"), bg='#f8f9fa')
        details_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(details_frame, text="Date (YYYY-MM-DD):", font=("Arial", 10), bg='#f8f9fa').grid(row=0, column=0, sticky='w', padx=10, pady=5)
        
        date_frame = tk.Frame(details_frame, bg='#f8f9fa')
        date_frame.grid(row=0, column=1, sticky='ew', padx=10, pady=5, columnspan=2)
        
        date_entry = tk.Entry(date_frame, font=("Arial", 10))
        date_entry.pack(side='left', fill='x', expand=True)
        date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        def show_calendar_popup():
            def set_date(date_str):
                date_entry.delete(0, tk.END)
                date_entry.insert(0, date_str)
            
            CalendarPopup(dialog, set_date)
        
        calendar_btn = tk.Button(date_frame, text="📅", font=("Arial", 12),
                                bg='#8B4513', fg='white', relief='raised',
                                command=show_calendar_popup, width=3)
        calendar_btn.pack(side='right', padx=(5, 0))
        
        tk.Label(details_frame, text="Time (HH:MM):", font=("Arial", 10), bg='#f8f9fa').grid(row=1, column=0, sticky='w', padx=10, pady=5)
        
        time_entry = tk.Entry(details_frame, font=("Arial", 10))
        time_entry.grid(row=1, column=1, sticky='ew', padx=10, pady=5, columnspan=2)
        time_entry.insert(0, datetime.now().strftime("%H:%M"))
        
        tk.Label(details_frame, text="Employee:", font=("Arial", 10), bg='#f8f9fa').grid(row=2, column=0, sticky='w', padx=10, pady=5)
        
        employees = get_active_employees()
        
        employee_display_names = []
        employee_map = {}
        for eid, name, specialization in employees:
            display_name = f"{name} - {specialization}"
            employee_display_names.append(display_name)
            employee_map[display_name] = (eid, name, specialization)
        
        emp_combo = ttk.Combobox(details_frame, font=("Arial", 10), state='readonly', values=employee_display_names)
        emp_combo.grid(row=2, column=1, sticky='ew', padx=10, pady=5, columnspan=2)
        
        details_frame.columnconfigure(1, weight=1)
        
        selected_frame = tk.LabelFrame(main_frame, text="✅ Selected Services", font=("Arial", 12, "bold"), bg='#f8f9fa')
        selected_frame.pack(fill='x', pady=(0, 10))
        
        selected_services_label = tk.Label(selected_frame, text="No services selected", font=("Arial", 10), 
                                         bg='#f8f9fa', fg='#666', wraplength=400, justify='left')
        selected_services_label.pack(fill='x', padx=10, pady=5)
        
        total_label = tk.Label(selected_frame, text="Total: ₱0.00 | Duration: 0 mins", font=("Arial", 10, "bold"), 
                              bg='#f8f9fa', fg='#8B4513')
        total_label.pack(fill='x', padx=10, pady=(0, 5))
        
        def update_selected_services_display():
            selected_indices = services_listbox.curselection()
            
            if not selected_indices:
                selected_services_label.config(text="No services selected", fg='#666')
                total_label.config(text="Total: ₱0.00 | Duration: 0 mins")
                return
            
            service_names = []
            total_amount = 0.0
            total_duration = 0
            for idx in selected_indices:
                if idx in self.service_map:
                    sid, sname, sprice, sduration, scategory = self.service_map[idx]
                    service_names.append(sname)
                    total_amount += sprice
                    total_duration += sduration
            
            selected_services_label.config(text=", ".join(service_names), fg='black')
            total_label.config(text=f"Total: ₱{total_amount:.2f} | Duration: {format_duration(total_duration)}")
        
        def on_service_select(event):
            self.selected_services_indices = list(services_listbox.curselection())
            update_selected_services_display()
        
        def on_employee_select(event):
            update_selected_services_display()
        
        services_listbox.bind('<<ListboxSelect>>', on_service_select)
        emp_combo.bind('<<ComboboxSelected>>', on_employee_select)
        
        def configure_listbox():
            services_listbox.configure(exportselection=False)
        
        dialog.after(100, configure_listbox)
        
        def add_to_queue_func():  # CHANGED NAME: from add_to_queue to add_to_queue_func
            customer_name = customer_entry.get().strip()
            customer_phone = phone_entry.get().strip()
            
            if not customer_name:
                messagebox.showerror("Error", "Customer name is required.")
                return
                
            selected_indices = self.selected_services_indices
            if not selected_indices:
                messagebox.showerror("Error", "Select at least one service.")
                return
            
            selected_employee = None
            employee_id = None
            employee_name = None
            if emp_combo.get():
                eid, ename, specialization = employee_map[emp_combo.get()]
                employee_id = eid
                employee_name = ename
            
            service_ids = []
            service_names = []
            service_categories = []
            total_amount = 0.0
            total_duration = 0
            
            for idx in selected_indices:
                if idx in self.service_map:
                    sid, sname, sprice, sduration, scategory = self.service_map[idx]
                    service_ids.append(str(sid))
                    service_names.append(sname)
                    service_categories.append(scategory)
                    total_amount += sprice
                    total_duration += sduration
            
            # Check if customer already in queue
            # (This check would need a new database function)
            
            # Use the renamed database function
            db_add_to_queue(customer_name, customer_phone, ",".join(service_ids), ",".join(service_names), 
                           ",".join(service_categories), total_duration, total_amount, employee_id, employee_name)
            
            success_message = f"Customer added to queue!\n\nName: {customer_name}\nServices: {', '.join(service_names)}\nCategories: {', '.join(service_categories)}\nTotal: ₱{total_amount:.2f}\nDuration: {format_duration(total_duration)}"
            if employee_name:
                success_message += f"\nAssigned to: {employee_name}"
            else:
                success_message += "\nAssigned to: Not Assigned (will be assigned when starting service)"
            
            messagebox.showinfo("Success", success_message)
            dialog.destroy()
            self.show_queue()

        def save_appointment():
            customer_name = customer_entry.get().strip()
            customer_phone = phone_entry.get().strip()
            
            if not customer_name:
                messagebox.showerror("Error", "Customer name is required.")
                return
            
            # ADDED: Phone number validation
            if not customer_phone:
                messagebox.showerror("Error", "Phone number is required.")
                return
            
            selected_indices = self.selected_services_indices
            if not selected_indices:
                messagebox.showerror("Error", "Select at least one service.")
                return
            
            service_ids = []
            service_names = []
            total_amount = 0.0
            total_duration = 0
            for idx in selected_indices:
                if idx in self.service_map:
                    sid, sname, sprice, sduration, scategory = self.service_map[idx]
                    service_ids.append(str(sid))
                    service_names.append(sname)
                    total_amount += sprice
                    total_duration += sduration
            
            appointment_date = date_entry.get().strip()
            appointment_time = time_entry.get().strip()
            
            try:
                datetime.strptime(appointment_date, "%Y-%m-%d")
                datetime.strptime(appointment_time, "%H:%M")
            except ValueError:
                messagebox.showerror("Error", "Invalid date or time format.")
                return
            
            # Check if date is not in the past
            try:
                appointment_date_obj = datetime.strptime(appointment_date, "%Y-%m-%d").date()
                today = date.today()
                
                if appointment_date_obj < today:
                    messagebox.showerror("Invalid Date", "Cannot select past date.")
                    return
            except ValueError:
                messagebox.showerror("Invalid Date", "Invalid date format.")
                return
            
            employee_id = None
            employee_name = None
            if emp_combo.get():
                eid, ename, specialization = employee_map[emp_combo.get()]
                employee_id = eid
                employee_name = ename
            else:
                messagebox.showerror("Error", "Please select an employee.")
                return
            
            # Check for time conflicts with existing appointments
            has_conflict, conflict_message = check_time_conflict(appointment_date, appointment_time, employee_id)
            if has_conflict:
                messagebox.showerror("Time Conflict", conflict_message)
                return
            
            # Check for duplicate appointments
            # (This check would need a new database function)
            
            customer_id = get_customer_by_name(customer_name)
            
            appointment_id = create_appointment(
                customer_id,
                customer_name,
                customer_phone,
                ",".join(service_ids),
                ",".join(service_names),
                total_amount,
                appointment_date,
                appointment_time,
                'Walk-in' if is_walkin else 'Appointment',
                'Scheduled',
                employee_id,
                employee_name
            )
            
            create_payment(appointment_id, customer_name, total_amount)
            
            success_message = f"Appointment created successfully.\nDate: {appointment_date}\nTime: {appointment_time}"
            if employee_name:
                success_message += f"\nAssigned to: {employee_name}"
            success_message += "\nPayment record created with Pending status."
            
            messagebox.showinfo("Success", success_message)
            dialog.destroy()
            self.show_appointments()
        
        button_frame = tk.Frame(main_frame, bg='#f8f9fa')
        button_frame.pack(fill='x', pady=10)
        
        if is_walkin:
            tk.Button(button_frame, text="👥 Add to Queue", bg='#FF9800', fg='white',
                     font=("Arial", 12, "bold"), command=add_to_queue_func, padx=20, pady=8).pack(side='right', padx=5)
        else:
            tk.Button(button_frame, text="💾 Save Appointment", bg='#8B4513', fg='white',
                     font=("Arial", 12, "bold"), command=save_appointment, padx=20, pady=8).pack(side='right', padx=5)

        tk.Button(button_frame, text="❌ Cancel", bg='#6c757d', fg='white',
                 font=("Arial", 12, "bold"), command=dialog.destroy, padx=20, pady=8).pack(side='right', padx=5)

    # =================== PAYMENTS ===================
    def show_payments(self):
        """Displays the payments management screen for viewing and processing payments"""
        self.clear_window()
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        header = tk.Frame(self.root, bg='#8B4513', height=80)
        header.grid(row=0, column=0, sticky='ew', padx=10, pady=10)
        header.grid_propagate(False)
        header.grid_columnconfigure(1, weight=1)
        
        tk.Label(header, text="💇 Salon & Spa Management System", font=("Arial", 20, "bold"), 
                 bg='#8B4513', fg='white').grid(row=0, column=0, padx=20, pady=20, sticky='w')
        
        nav_frame = tk.Frame(header, bg='#8B4513')
        nav_frame.grid(row=0, column=1, padx=20, sticky='e')
        
        self.create_navigation_buttons(nav_frame)
        
        self.content_frame = tk.Frame(self.root, bg='#f8f9fa')
        self.content_frame.grid(row=1, column=0, sticky='nsew', padx=10, pady=10)
        
        header_frame = tk.Frame(self.content_frame, bg='#f8f9fa')
        header_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(header_frame, text="💰 Payments", font=("Arial", 18, "bold"), bg='#f8f9fa').pack(side='left')
        
        button_frame = tk.Frame(header_frame, bg='#f8f9fa')
        button_frame.pack(side='right')
        
        tk.Button(button_frame, text="✅ Mark as Completed", bg='#8B4513', fg='white',
                  font=("Arial", 10, "bold"), command=self.mark_payment_completed, padx=15, pady=8).pack(side='left', padx=5)
        
        list_frame = tk.Frame(self.content_frame, bg='#f8f9fa')
        list_frame.pack(fill='both', expand=True)
        
        columns = ("Customer", "Amount", "Payment Date", "Method", "Status")
        self.payments_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        column_widths = {
            "Customer": 150, "Amount": 100,
            "Payment Date": 150, "Method": 100, "Status": 100
        }
        
        for col in columns:
            self.payments_tree.heading(col, text=col)
            self.payments_tree.column(col, width=column_widths[col], anchor='center')
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.payments_tree.yview)
        self.payments_tree.configure(yscrollcommand=scrollbar.set)
        
        self.payments_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.load_payments()
    
    def mark_payment_completed(self):
        """Marks a selected payment as completed and updates the associated appointment status to 'Done'"""
        selected_item = self.payments_tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a payment to mark as completed.")
            return
        
        customer_name = self.payments_tree.item(selected_item[0])['values'][0]
        
        result = get_pending_payment(customer_name)
        
        if not result:
            messagebox.showerror("Error", "Payment not found or already completed.")
            return
        
        payment_id = result[0]
        
        update_payment_status(payment_id)
        
        appointment_id = get_appointment_by_payment(payment_id)
        if appointment_id:
            update_appointment_status(appointment_id)
        
        messagebox.showinfo("Success", "Payment marked as completed and appointment status updated to 'Done'.")
        self.show_payments()
    
    def load_payments(self):
        """Loads payment data from the database and displays it in the treeview"""
        for item in self.payments_tree.get_children():
            self.payments_tree.delete(item)
        
        rows = get_all_payments()
        
        for row in rows:
            formatted_row = list(row)
            formatted_row[1] = f"₱{formatted_row[1]:.2f}"
            self.payments_tree.insert('', 'end', values=formatted_row)

    # =================== HISTORY ===================
    def show_history(self):
        """Displays the history screen showing all appointments and total sales information"""
        self.clear_window()
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        header = tk.Frame(self.root, bg='#8B4513', height=80)
        header.grid(row=0, column=0, sticky='ew', padx=10, pady=10)
        header.grid_propagate(False)
        header.grid_columnconfigure(1, weight=1)
        
        tk.Label(header, text="💇 Salon & Spa Management System", font=("Arial", 20, "bold"), 
                 bg='#8B4513', fg='white').grid(row=0, column=0, padx=20, pady=20, sticky='w')
        
        nav_frame = tk.Frame(header, bg='#8B4513')
        nav_frame.grid(row=0, column=1, padx=20, sticky='e')
        
        self.create_navigation_buttons(nav_frame)
        
        self.content_frame = tk.Frame(self.root, bg='#f8f9fa')
        self.content_frame.grid(row=1, column=0, sticky='nsew', padx=10, pady=10)
        
        total_sales = get_total_sales()
        
        sales_label = tk.Label(self.content_frame, text=f"💰 Total Sales ₱{total_sales:,.2f}",
                               font=("Arial", 16, "bold"), bg='#f8f9fa', fg='#4CAF50')
        sales_label.pack(anchor='w', pady=(0, 10))
        
        columns = ("Customer", "Phone", "Services", "Employee", "Date", "Time", "Type", "Status")
        self.history_tree = ttk.Treeview(self.content_frame, columns=columns, show='headings', height=20)
        
        column_widths = {
            "Customer": 120, "Phone": 100, "Services": 180, "Employee": 120,
            "Date": 90, "Time": 70, "Type": 80, "Status": 80
        }
        
        for col in columns:
            self.history_tree.heading(col, text=col)
            self.history_tree.column(col, width=column_widths[col], anchor='center')
        
        scrollbar = ttk.Scrollbar(self.content_frame, orient='vertical', command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=scrollbar.set)
        
        self.history_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        
        rows = get_all_appointments_history()
        
        for row in rows:
            self.history_tree.insert('', 'end', values=row)
    
    def center_dialog(self, dialog, width, height):
        """Centers a dialog window on the screen"""
        screen_width = dialog.winfo_screenwidth()
        screen_height = dialog.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        dialog.geometry(f'{width}x{height}+{x}+{y}')