import tkinter as tk                   # tkinter GUI create pana
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import mysql.connector
from mysql.connector import Error
import datetime

#----db config ----
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Chandru@123',
    'database': 'employee_db'
}

class EmployeeApp:                #GUI + databse oru class la group irku
    def __init__(self,root):      #consructor
        self.root = root
        self.root.title("employee management system")   #gui main window create pana use panrom
        self.root.geometry("1000x650")
        self.root.resizable(False, False)

        #variables
        self.var_id = tk.StringVar()    # user input save pana variables
        self.var_name = tk.StringVar()  #stringvarchar()-- tkinter la binding pana
        self.var_age = tk.StringVar()
        self.var_email = tk.StringVar()         
        self.var_contact = tk.StringVar()
        self.var_gender = tk.StringVar(value="Male")   

        #form frame
        form_frame = tk.Frame(root, bg="#505960", padx=15, pady=15)  #input  form ku container frame create panrom
        form_frame.place(x=10, y=10, width=980, height=230)            #background color, padding, position set panrom

        title = tk.Label(form_frame, text="employee management system",
                         font=("segoe UI", 16, "bold"),bg="#505960", fg="white")
        title.grid(row=0, column=0, columnspan=4, sticky="w", pady=(0,10))
        
        #name & age
        tk.Label(form_frame, text="name", bg="#505960", fg="white").grid(row=1, column=0, sticky="w")
        tk.Entry(form_frame, textvariable=self.var_name, width=30).grid(row=1, column=1, padx=6)

        tk.Label(form_frame, text="age", bg="#505960", fg="white").grid(row=1, column=2, sticky="w")
        tk.Entry(form_frame, textvariable=self.var_age, width=20).grid(row=1, column=3, padx=6)

        #DOB & email
        tk.Label(form_frame, text="D.O.B", bg="#505960", fg="white").grid(row=2, column=0, sticky="w")
        self.date_dob = DateEntry(form_frame, date_pattern='yyyy-mm-dd', width=27)
        self.date_dob.grid(row=2, column=1, padx=6)

        tk.Label(form_frame, text="Email", bg="#505960", fg="white").grid(row=2, column=2, sticky="w")
        tk.Entry(form_frame, textvariable=self.var_email, width=30).grid(row=2, column=3, padx=6)

        #gender & contact
        tk.Label(form_frame, text="Gender", bg="#505960", fg="white").grid(row=3, column=0, sticky="w")
        gender_combo = ttk.Combobox(form_frame, values=["Male", "Female", "other"],
                                    textvariable=self.var_gender, state="readonly", width=28)
        gender_combo.grid(row=3, column=1, padx=6)

        tk.Label(form_frame, text="Contact No", bg="#505960", fg="white").grid(row=3, column=2, sticky="w")
        tk.Entry(form_frame, textvariable=self.var_contact, width=30).grid(row=3, column=3, padx=6)

        """
        lable -- field name
        entry-- user type pana box
        same pattern for all age, dob, email, gender, contact, address

        dob la -- special vanthu dateentry used
        gender la --  special vanthu ttk.combobox la male female others panrom

        """

        #address
        tk.Label(form_frame, text="address", bg="#505960", fg="white").grid(row=4, column=0, sticky="nw")
        self.text_address = tk.Text(form_frame, width=80, height=4)
        self.text_address.grid(row=5, column=0, columnspan=4, pady=(0,8), padx=(0,6))


        #buttons 
        btn_frame= tk.Frame(root, padx=10, pady=6)
        btn_frame.place(x=10, y=250, width=980, height=50)

        tk.Button(btn_frame, text="Add Details", width=15, command=self.add_employee,
                  bg="#12947a", fg="white").pack(side="left", padx=6)
        tk.Button(btn_frame, text="Update Details", width=15, command=self.update_employee,
                  bg="#2f8ee6", fg="white").pack(side="left", padx=6)
        tk.Button(btn_frame, text="Delete Details", width=15, command=self.delete_employee,
                  bg="#d9534f", fg="white").pack(side="left", padx=6)
        tk.Button(btn_frame, text="Clear Details", width=15, command=self.clear_fields,
                  bg="#f0ad4e", fg="white").pack(side="left", padx=6)
        
        #table(treeview)
        table_frame= tk.Frame(root)
        table_frame.place(x=10, y=310, width=980, height=300)

        columns= ("id", "name", "age", "dob", "email", "gender", "contact", "address")
        self.tree= ttk.Treeview(table_frame, columns=columns, show="headings")

        for col in columns:
            self.tree.heading(col, text=col.title())
        
        self.tree.column("id", width=40, anchor="center")         #employee detail display pana table crate panrom
        self.tree.column("name", width=180)
        self.tree.column("age", width=60, anchor="center")
        self.tree.column("dob", width=100, anchor="center")
        self.tree.column("email", width=180)
        self.tree.column("gender", width=90, anchor="center")
        self.tree.column("contact", width=120)
        self.tree.column("address", width=250)

        vsb= ttk.Scrollbar(table_frame, orient="vertical",command=self.tree.yview)
        hsb= ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)    #scrollbar iruku
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.pack(side="right", fill="y")       
        hsb.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True)

        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)   #row select pana data froam load aagum

        #load data
        self.fetch_data()


    def get_connection(self):          #mysql db connect panitom
        try:
            return mysql.connector.connect(**DB_CONFIG)
        except Error as e:
            messagebox.showerror("database error", str(e))
            return None
        
    def add_employee(self):
        conn= self.get_connection()
        if not conn: return
        cursor=conn.cursor()
        sql = "INSERT INTO employees(name, age, dob, email, gender, contact, address) values(%s,%s,%s,%s,%s,%s,%s)"
        params = (self.var_name.get(), int(self.var_age.get()), self.date_dob.get_date(),
                  self.var_email.get(), self.var_gender.get(),
                  self.var_contact.get(), self.text_address.get("1.0", tk.END).strip())
        cursor.execute(sql, params) 
        conn.commit()
        cursor.close(); conn.close()
        messagebox.showinfo("success", "record added")
        self.clear_fields(); self.fetch_data()

    def fetch_data(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        conn=self.get_connection()
        if not conn: return
        cursor= conn.cursor()
        cursor.execute("select * from employees")
        rows= cursor.fetchall()
        for r in rows:
            dob = r[3].strftime("%d-%m-%y")
            self.tree.insert("", tk.END, values=(r[0], r[1], r[2], dob, r[4], r[5], r[6], r[7]))
        cursor.close()
        conn.close()

    def on_tree_select(self, event):   # table row select pana form fields ku load panuthu
        selected = self.tree.focus()
        if not selected: return
        values = self.tree.item(selected, 'values')
        self.var_id.set(values[0])
        self.var_name.set(values[1])
        self.var_age.set(values[2])
        self.date_dob.set_date(values[3])
        self.var_email.set(values[4])
        self.var_gender.set(values[5])
        self.var_contact.set(values[6])
        self.text_address.delete("1.0", tk.END)
        self.text_address.insert(tk.END, values[7])

    def update_employee(self):
        conn=self.get_connection()
        if not conn: return
        cursor = conn.cursor()
        sql = """UPDATE EMPLOYEES SET name=%s, age=%s, dob=%s, email=%s,
                 gender=%s, contact=%s, address=%s where id=%s"""
        params = (self.var_name.get(), int(self.var_age.get()), self.date_dob.get_date(),
                  self.var_email.get(), self.var_gender.get(), self.var_contact.get(),
                  self.text_address.get("1.0", tk.END).strip(), self.var_id.get())
        cursor.execute(sql, params)
        conn.commit()
        cursor.close(); conn.close()
        messagebox.showinfo("success", "record updated")
        self.clear_fields(); self.fetch_data()

    def delete_employee(self):
        conn = self.get_connection()
        if not conn: return
        cursor = conn.cursor()
        cursor.execute("delete from employees where id=%s", (self.var_id.get(),))
        conn.commit()
        cursor.close(); conn.close()
        messagebox.showinfo("success", "Record deleted")
        self.clear_fields(); self.fetch_data()    # all input field reset panidum

    def clear_fields(self):
        self.var_id.set("")
        self.var_name.set("")
        self.var_age.set("")
        self.var_email.set("")
        self.var_gender.set("Male")
        self.var_contact.set("")
        self.text_address.delete("1.0", tk.END)


def main():
    root= tk.Tk()
    app= EmployeeApp(root)
    root.mainloop()   #GUI continuous ah wait panum 

if __name__=="__main__":
    main()
