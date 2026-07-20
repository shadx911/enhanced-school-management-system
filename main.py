import customtkinter
from customtkinter import *
from tkinter import messagebox
from tkinter.ttk import Treeview
import sqlite3

# Database setup
conn = sqlite3.connect("students_enhanced.db")
cursor = conn.cursor()
cursor.execute("""CREATE TABLE IF NOT EXISTS student (
    ID TEXT NOT NULL PRIMARY KEY,
    Name TEXT NOT NULL,
    Class TEXT NOT NULL,
    Gender TEXT NOT NULL,
    Contact TEXT,
    Address TEXT NOT NULL
)""")
conn.commit()

# Insert sample data if table is empty
# cursor.execute("SELECT COUNT(*) FROM student")
# if cursor.fetchone()[0] == 0:
#     sample_data = [
#         ('S001', 'Ahmed Ali', 'Grade 10', 'Male', '0501234567', 'Jeddah'),
#         ('S002', 'Fatima Hassan', 'Grade 9', 'Female', '0509876543', 'Riyadh'),
#         ('S003', 'Mohammed Khalid', 'Grade 10', 'Male', '0507654321', 'Jeddah'),
#         ('S004', 'Sara Abdullah', 'Grade 11', 'Female', '0503456789', 'Dammam'),
#     ]
#     cursor.executemany("INSERT INTO student VALUES (?,?,?,?,?,?)", sample_data)
#     conn.commit()

customtkinter.set_appearance_mode("dark")
customtkinter.set_default_color_theme("blue")

main_window = CTk()
main_window.geometry("1400x750+100+50")
main_window.title("Enhanced School Management System")
main_window.resizable(False, False)
main_window.config(bg="black")

# Variables
std_id = StringVar()
std_name = StringVar()
std_class = StringVar()
std_Gender = StringVar()
std_Contact = StringVar()
std_address = StringVar()
search_by = StringVar(value="Name")
search_term = StringVar()
filter_class = StringVar(value="All Classes")


def auto_generate_id():
    """Auto-generate next student ID"""
    cursor = conn.cursor()
    cursor.execute("SELECT ID FROM student ORDER BY ID DESC LIMIT 1")
    result = cursor.fetchone()

    if result:
        last_id = result[0]
        number = int(last_id[1:]) + 1
        new_id = f"S{number:03d}"
    else:
        new_id = "S001"

    std_id.set(new_id)
    messagebox.showinfo("Auto Generate", f"Generated ID: {new_id}")


def validate_phone(phone):
    """Validate Saudi phone number"""
    if phone.startswith('05') and len(phone) == 10 and phone.isdigit():
        return True
    return False


def add_data():
    cursor = conn.cursor()
    student_id = std_id.get().strip()
    student_name = std_name.get().strip()
    student_class = std_class.get()
    student_Gender = std_Gender.get()
    student_Contact = std_Contact.get().strip()
    student_address = std_address.get().strip()

    if not all([student_id, student_name, student_class, student_Gender, student_Contact, student_address]):
        messagebox.showwarning('Missing Values', 'Please fill all fields')
        return

    if not validate_phone(student_Contact):
        messagebox.showwarning('Invalid Phone', 'Contact must be valid Saudi number (05XXXXXXXX)')
        return

    try:
        cursor.execute("SELECT ID FROM student WHERE ID = ?", (student_id,))
        if cursor.fetchone():
            messagebox.showerror("Duplicate ID", "This ID already exists")
            return

        cursor.execute("""INSERT INTO student (ID, Name, Class, Gender, Contact, Address) 
                         VALUES (?, ?, ?, ?, ?, ?)""",
                       (student_id, student_name, student_class, student_Gender, student_Contact, student_address))
        conn.commit()
        messagebox.showinfo("Success", "Student added successfully!")
        clear_fields()
        get_data()
        update_stats()
    except Exception as e:
        messagebox.showerror("Error", f"Failed to add student: {str(e)}")


def delete_std():
    student_id = std_id.get().strip()

    if not student_id:
        messagebox.showwarning("No ID", "Please enter Student ID to delete")
        return

    cursor = conn.cursor()
    cursor.execute("SELECT ID FROM student WHERE ID = ?", (student_id,))

    if not cursor.fetchone():
        messagebox.showerror("Not Found", "Student ID does not exist")
        return

    confirm = messagebox.askquestion("Delete Student", "Are you sure you want to delete this student?")
    if confirm == "yes":
        try:
            cursor.execute("DELETE FROM student WHERE ID = ?", (student_id,))
            conn.commit()
            messagebox.showinfo("Deleted", "Student deleted successfully")
            clear_fields()
            get_data()
            update_stats()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete: {str(e)}")


def update_student():
    student_id = std_id.get().strip()

    if not student_id:
        messagebox.showwarning("No ID", "Please enter Student ID to update")
        return

    cursor = conn.cursor()
    cursor.execute("SELECT ID FROM student WHERE ID = ?", (student_id,))

    if not cursor.fetchone():
        messagebox.showerror("Not Found", "Student ID does not exist")
        return

    if not validate_phone(std_Contact.get().strip()):
        messagebox.showwarning('Invalid Phone', 'Contact must be valid Saudi number (05XXXXXXXX)')
        return

    try:
        cursor.execute("""UPDATE student SET Name=?, Class=?, Gender=?, Contact=?, Address=? 
                         WHERE ID=?""",
                       (std_name.get(), std_class.get(), std_Gender.get(),
                        std_Contact.get(), std_address.get(), student_id))
        conn.commit()
        messagebox.showinfo("Updated", "Student updated successfully")
        clear_fields()
        get_data()
    except Exception as e:
        messagebox.showerror("Error", f"Failed to update: {str(e)}")


def retrieve_student():
    student_id = std_id.get().strip()

    if not student_id:
        messagebox.showwarning("No ID", "Please enter Student ID")
        return

    cursor = conn.cursor()
    cursor.execute("SELECT Name, Class, Gender, Contact, Address FROM student WHERE ID = ?", (student_id,))
    result = cursor.fetchone()

    if result:
        std_name.set(result[0])
        std_class.set(result[1])
        std_Gender.set(result[2])
        std_Contact.set(result[3])
        std_address.set(result[4])
        messagebox.showinfo("Found", "Student data retrieved successfully")
    else:
        messagebox.showerror("Not Found", "Student ID does not exist")


def clear_fields():
    std_id.set('')
    std_name.set('')
    std_class.set('')
    std_Gender.set('Male')
    std_Contact.set('')
    std_address.set('')


def get_data():
    """Get all students or filtered students"""
    cursor = conn.cursor()

    search_value = search_term.get().strip()
    filter_val = filter_class.get()

    # Build query based on filters
    query = "SELECT ID, Name, Class, Gender, Contact, Address FROM student WHERE 1=1"
    params = []

    if search_value:
        if search_by.get() == "Name":
            query += " AND Name LIKE ?"
            params.append(f"%{search_value}%")
        elif search_by.get() == "ID":
            query += " AND ID LIKE ?"
            params.append(f"%{search_value}%")
        elif search_by.get() == "Contact":
            query += " AND Contact LIKE ?"
            params.append(f"%{search_value}%")

    if filter_val != "All Classes":
        query += " AND Class = ?"
        params.append(filter_val)

    cursor.execute(query, params)
    rows = cursor.fetchall()

    # Update table
    trView.delete(*trView.get_children())
    for item in rows:
        trView.insert('', 'end', values=item)

    update_stats()


def on_row_click(event):
    """Handle row click to populate form"""
    try:
        selected_item = trView.selection()[0]
        values = trView.item(selected_item)['values']

        std_id.set(values[0])
        std_name.set(values[1])
        std_class.set(values[2])
        std_Gender.set(values[3])
        std_Contact.set(values[4])
        std_address.set(values[5])
    except IndexError:
        pass


def update_stats():
    """Update statistics labels"""
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM student")
    total = cursor.fetchone()[0]

    showing = len(trView.get_children())

    total_label.configure(text=f"Total Students: {total}")
    showing_label.configure(text=f"Showing: {showing}")


# def export_to_excel():
#     """Placeholder for Excel export"""
#     messagebox.showinfo("Export", "Export to Excel feature\n(Implementation requires openpyxl library)")


# def import_from_excel():
#     """Placeholder for Excel import"""
#     messagebox.showinfo("Import", "Import from Excel feature\n(Implementation requires openpyxl library)")


# def print_report():
#     """Placeholder for print report"""
#     messagebox.showinfo("Print", "Print report feature\n(Implementation requires reportlab library)")


# ============================================ UI LAYOUT ============================================

# Header
header_frame = CTkFrame(main_window, fg_color="black", width=1400, height=100)
header_frame.place(x=0, y=0)

title_label = CTkLabel(header_frame, text="🎓 Welcome to Be smart School",
                       font=("Segoe UI", 40, "bold"), text_color="#007acc")
title_label.place(x=350, y=15)

subtitle_label = CTkLabel(header_frame, text="Enhanced Student Management System",
                          font=("Segoe UI", 16), text_color="#808080")
subtitle_label.place(x=500, y=65)

# Left Panel - Student Form
form_frame = CTkFrame(main_window, width=420, height=630, fg_color="#1e1e1e")
form_frame.place(x=10, y=110)

form_title = CTkLabel(form_frame, text="📝 Student Information", font=("Segoe UI", 20, "bold"))
form_title.place(x=20, y=10)

# Student ID with Auto-generate button
CTkLabel(form_frame, text="Student ID:", font=("Segoe UI", 16, "bold")).place(x=20, y=50)
id_entry = CTkEntry(form_frame, textvariable=std_id, width=220, height=35, font=("Segoe UI", 14))
id_entry.place(x=170, y=50)
auto_btn = CTkButton(form_frame, text="Auto", width=60, height=35, command=auto_generate_id,
                     fg_color="#28a745", hover_color="#218838")
auto_btn.place(x=340, y=50)

# Student Name
CTkLabel(form_frame, text="Student Name:", font=("Segoe UI", 16, "bold")).place(x=20, y=100)
CTkEntry(form_frame, textvariable=std_name, width=230, height=35, font=("Segoe UI", 14)).place(x=170, y=100)

# Student Class
CTkLabel(form_frame, text="Student Class:", font=("Segoe UI", 16, "bold")).place(x=20, y=150)
CTkComboBox(form_frame, variable=std_class, width=230, height=35,
            values=["Grade 9", "Grade 10", "Grade 11", "Grade 12"]).place(x=170, y=150)

# Gender
CTkLabel(form_frame, text="Gender:", font=("Segoe UI", 16, "bold")).place(x=20, y=200)
CTkComboBox(form_frame, variable=std_Gender, width=230, height=35,
            values=["Male", "Female"]).place(x=170, y=200)

# Contact
CTkLabel(form_frame, text="Contact:", font=("Segoe UI", 16, "bold")).place(x=20, y=250)
CTkEntry(form_frame, textvariable=std_Contact, width=230, height=35,
         font=("Segoe UI", 14), placeholder_text="05XXXXXXXX").place(x=170, y=250)

# Address
CTkLabel(form_frame, text="Address:", font=("Segoe UI", 16, "bold")).place(x=20, y=300)
CTkEntry(form_frame, textvariable=std_address, width=230, height=35, font=("Segoe UI", 14)).place(x=170, y=300)

# Action Buttons
button_frame = CTkFrame(form_frame, width=400, height=250, fg_color="#1e1e1e")
button_frame.place(x=10, y=350)

CTkButton(button_frame, text="➕ ADD", width=180, height=45, font=("Segoe UI", 15, "bold"),
          fg_color="#007acc", hover_color="#005fa3", command=add_data).place(x=10, y=10)

CTkButton(button_frame, text="❌ DELETE", width=180, height=45, font=("Segoe UI", 15, "bold"),
          fg_color="#dc3545", hover_color="#c82333", command=delete_std).place(x=210, y=10)

CTkButton(button_frame, text="🔄 UPDATE", width=180, height=45, font=("Segoe UI", 15, "bold"),
          fg_color="#28a745", hover_color="#218838", command=update_student).place(x=10, y=70)

CTkButton(button_frame, text="📂 RETRIEVE", width=180, height=45, font=("Segoe UI", 15, "bold"),
          fg_color="#6f42c1", hover_color="#5a32a3", command=retrieve_student).place(x=210, y=70)

CTkButton(button_frame, text="🧹 CLEAR", width=180, height=45, font=("Segoe UI", 15, "bold"),
          fg_color="#fd7e14", hover_color="#e8590c", command=clear_fields).place(x=10, y=130)

CTkButton(button_frame, text="👁 SHOW DATA", width=180, height=45, font=("Segoe UI", 15, "bold"),
          fg_color="#17a2b8", hover_color="#138496", command=get_data).place(x=210, y=130)

# Right Panel - Search and Table
right_frame = CTkFrame(main_window, width=950, height=630, fg_color="#1e1e1e")
right_frame.place(x=440, y=110)

# Search Section
search_frame = CTkFrame(right_frame, width=930, height=180, fg_color="#2d2d2d")
search_frame.place(x=10, y=10)

CTkLabel(search_frame, text="🔍 Advanced Search & Filter",
         font=("Segoe UI", 18, "bold")).place(x=10, y=10)

# Search controls
CTkLabel(search_frame, text="Search by:", font=("Segoe UI", 12)).place(x=10, y=50)
CTkComboBox(search_frame, variable=search_by, width=150, height=30,
            values=["Name", "ID", "Contact"]).place(x=10, y=75)

CTkLabel(search_frame, text="Search term:", font=("Segoe UI", 12)).place(x=180, y=50)
search_entry = CTkEntry(search_frame, textvariable=search_term, width=250, height=30)
search_entry.place(x=180, y=75)

CTkLabel(search_frame, text="Filter by class:", font=("Segoe UI", 12)).place(x=450, y=50)
CTkComboBox(search_frame, variable=filter_class, width=150, height=30,
            values=["All Classes", "Grade 9", "Grade 10", "Grade 11", "Grade 12"]).place(x=450, y=75)

CTkButton(search_frame, text="🔍 SEARCH", width=120, height=30, command=get_data,
          fg_color="#007acc").place(x=620, y=75)

# Export buttons
# CTkButton(search_frame, text="📥 Export Excel", width=130, height=30,
#           fg_color="#28a745", command=export_to_excel).place(x=10, y=125)

# CTkButton(search_frame, text="📤 Import Excel", width=130, height=30,
#           fg_color="#007acc", command=import_from_excel).place(x=155, y=125)

# CTkButton(search_frame, text="🖨 Print Report", width=130, height=30,
#           fg_color="#6f42c1", command=print_report).place(x=300, y=125)

# Stats bar
stats_frame = CTkFrame(right_frame, width=930, height=40, fg_color="#2d2d2d")
stats_frame.place(x=10, y=200)

total_label = CTkLabel(stats_frame, text="Total Students: 0", font=("Segoe UI", 13, "bold"))
total_label.place(x=10, y=10)

showing_label = CTkLabel(stats_frame, text="Showing: 0", font=("Segoe UI", 13, "bold"))
showing_label.place(x=200, y=10)

CTkLabel(stats_frame, text="💡 Click any row to edit",
         font=("Segoe UI", 12), text_color="#ffc107").place(x=700, y=10)

# Table
table_frame = CTkFrame(right_frame, width=930, height=370, fg_color="#6A6A6A")
table_frame.place(x=10, y=250)

trView = Treeview(table_frame, columns=(1, 2, 3, 4, 5, 6), show="headings" , height=21)
trView.pack(fill='both', padx=5, pady=5)

# Table headers
trView.heading(1, text="ID")
trView.heading(2, text="NAME")
trView.heading(3, text="CLASS")
trView.heading(4, text="GENDER")
trView.heading(5, text="CONTACT")
trView.heading(6, text="ADDRESS")

# Column widths
trView.column(1, width=80, anchor="center")
trView.column(2, width=180, anchor="w")
trView.column(3, width=120, anchor="center")
trView.column(4, width=100, anchor="center")
trView.column(5, width=130, anchor="center")
trView.column(6, width=200, anchor="w")

# Bind click event to table
trView.bind('<ButtonRelease-1>', on_row_click)

# Load initial data
get_data()

main_window.mainloop()

# Close database connection on exit
conn.close()
