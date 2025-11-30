import mysql.connector 
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox

DB_CONFIG = {
    "host" : "localhost",
    "user" : "root",
    "password" : "Chandru@123",
    "database" : "library_db"
}

#db connect func
def get_connection():
    return mysql.connector.connect(**DB_CONFIG)

#main menu
def main_menu():
    while True:
        print("\n=== library management")
        print("1. Add Book")
        print("2. View Book")
        print("3. Add Member")
        print("4. Issue Book")
        print("5. Return Book")
        print("6. Exit")

        choice=input("enter your choice:")

        if choice=="1":
            add_book()
        elif choice =="2":
            view_books()
        elif choice =="3":
            add_member()
        elif choice =="4":
            issue_book()
        elif choice =="5":
            return_book()
        elif choice =="6":
            print("good bye")
            break
        else:
            print("Invalid choice. Try again.")

#book add pana func
def add_book():
    win = tk.Toplevel(root)
    win.title("Add Book")
    win.resizable(False, False)

    labels = ["Title", "Author", "Publisher", "Year", "ISBN", "Copies"]
    entries={}

    for i, text in enumerate(labels):
        tk.Label(win, text=text).grid(row=i, column=0, padx=8, pady=6, sticky="w")
        e= tk.Entry(win)
        e.grid(row=i, column=1, padx=8, pady=6, sticky="ew")
        entries[text]=e

    def save_book():
        try:
            title =entries["Title"].get().strip()
            author = entries["Author"].get().strip()
            publisher = entries["Publisher"].get().strip()
            year = entries["Year"].get().strip()
            isbn = entries["ISBN"].get().strip()
            copies_txt = entries["Copies"].get().strip()
            if not title or not author or not copies_txt.isdigit():
                messagebox.showwarning("Validation", "Title, Author and numeric Copies are required.")
                return
            copies= int(copies_txt)


            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                        INSERT INTO books (title,author,publisher,year,isbn,total_copies,available_copies)
                VALUES (%s,%s,%s,%s,%s,%s,%s)
            """, (title, author, publisher, year, isbn, copies, copies))
            conn.commit()
            messagebox.showinfo("Success", "Book added successfully!")
            win.destroy()
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
        finally:
            try: conn.close()
            except: pass

    tk.Button(win, text="Save", command=save_book).grid(row=len(labels), column=0, columnspan=2, pady=10)


#book view pana func
def view_books():
    try:
        conn=get_connection()
        cur=conn.cursor()
        cur.execute("select id, title, author, available_copies from books order by id desc")
        rows=cur.fetchall()
    except Exception as e:
        messagebox.showerror("DB error", str(e))
        return
    finally:
        try:conn.close()
        except:pass
    

    win = tk.Toplevel(root)
    win.title("Books List")
    win.geometry("700x400")

    cols=("ID", "Title", "Author", "Available")
    tree = ttk.Treeview(win, columns=cols, show = "headings")
    tree.heading("ID", text="ID"); tree.column("ID", width=50, anchor="center")
    tree.heading("Title", text="Title"); tree.column("Title", width=300, anchor="w")
    tree.heading("Author", text="Author"); tree.column("Author", width=180, anchor="w")
    tree.heading("Available", text="Available"); tree.column("Available", width=90, anchor="center")

    vsb=ttk.Scrollbar(win, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=vsb.set)
    tree.pack(side="left", fill="both", expand=True)
    vsb.pack(side="right", fill="y")


    for r in rows:
        tree.insert("",tk.END, values=r)

#add member pana func
def add_member():
    win=tk.Toplevel(root)
    win.title("Add Member")
    win.resizable(False, False)
    #name
    tk.Label(win, text="Name").grid(row=0, column=0, padx=8, pady=6, sticky="w")
    name_entry = tk.Entry(win)
    name_entry.grid(row=0, column=1, padx=8, pady=6, sticky="ew")
    #Email
    tk.Label(win, text="Email").grid(row=1, column=0, padx=8, pady=6, sticky="w")
    email_entry = tk.Entry(win)
    email_entry.grid(row=1, column=1, padx=8, pady=6, sticky="ew")
    #Phone
    tk.Label(win, text="Phone").grid(row=2, column=0, padx=8, pady=6, sticky="w")
    phone_entry = tk.Entry(win)
    phone_entry.grid(row=2, column=1, padx=8, pady=6, sticky="ew")
    #address
    tk.Label(win, text="Address").grid(row=3, column=0, padx=8, pady=6, sticky="w")
    address_entry = tk.Entry(win)
    address_entry.grid(row=3, column=1, padx=8, pady=6, sticky="ew")

    def save_member():
        name = name_entry.get().strip()
        email= email_entry.get().strip()
        phone = phone_entry.get().strip()
        address = address_entry.get().strip()
        if not name:
            messagebox.showwarning("Validation", "Name is required.")
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("INSERT INTO members (name, email, phone, address) Values(%s, %s, %s, %s)", (name, email, phone, address))
            conn.commit()
            messagebox.showinfo("Success", "Member added successfully!")
            win.destroy()
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
        finally:
            try: conn.close()
            except: pass

    tk.Button(win, text="Save", command=save_member).grid(row=4, column=0, columnspan=2, pady=10)


#issue and return book func
def issue_book():
    win=tk.Toplevel(root)
    win.title("Issue Book")
    win.resizable(False, False)

    tk.Label(win, text="Book ID").grid(row=0, column=0, padx=8, pady=6, sticky="w")
    book_entry = tk.Entry(win)
    book_entry.grid(row=0, column=1, padx=8, pady=6, sticky="ew")

    tk.Label(win, text="Member ID").grid(row=1, column=0, padx=8, pady=6, sticky="w")
    member_entry= tk.Entry(win)
    member_entry.grid(row=1, column=1, padx=8, pady=6, sticky="ew")
    
    def save_issue():
        try:
            book_id = int(book_entry.get().strip())
            member_id= int(member_entry.get().strip())
        except:
            messagebox.showwarning("Validation", "Book ID and Member ID must be numbers.")
            return
        
        try:
            conn=get_connection()
            cur = conn.cursor()
            cur.execute("select available_copies from books where id=%s", (book_id,))
            row= cur.fetchone()
            if not row:
                messagebox.showwarning("Not found", "Book ID not found.")
                return
            if row[0]<=0:
                messagebox.showinfo("Unavailable", "No available copies to issue.")
                return
            
#optional check member exists
            cur.execute("Select id from members where id=%s", (member_id,))
            if not cur.fetchone():
                messagebox.showwarning("Not found", "Member ID not found.")
                return
            
            cur.execute("update books set available_copies = available_copies-1 where id=%s", (book_id,))
            cur.execute("insert into issued_books (book_id,member_id, issue_date)values(%s, %s, %s)",
                        (book_id, member_id, datetime.now().date())) 
            conn.commit()
            messagebox.showinfo("Success", "Book issued successfully!")
            win.destroy()
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
        finally:
            try: conn.close()
            except: pass

    tk.Button(win, text="Issue", command=save_issue).grid(row=2, column=0, columnspan=2, pady=8)


#return book func
def return_book():
    win = tk.Toplevel(root)
    win.title("Return Book")
    win.resizable(False, False)

    tk.Label(win, text="Issue ID").grid(row=0, column=0, padx=8, pady=6, sticky="w")
    issue_entry = tk.Entry(win); issue_entry.grid(row=0, column=1, padx=8, pady=6, sticky="ew")

    def save_return():
        try:
            issue_id = int(issue_entry.get().strip())
        except:
            messagebox.showwarning("Validation", "Issue ID must be a number.")
            return
        
        try:
            conn= get_connection()
            cur= conn.cursor()
            cur.execute("Select book_id, return_date from issued_books where id=%s", (issue_id,))
            row = cur.fetchone()
            if not row:
                messagebox.showwarning("Not found", "Issue ID not found.")
                return
            book_id, already_returned = row[0], row[1]
            if already_returned is not None:
                messagebox.showinfo("INfo", "This issue is alredy returned.")
                return
            
            cur.execute("UPDATE books Set available_copies= available_copies + 1 where id=%s", (book_id,))
            cur.execute("UPDATE issued_books SET return_date=%s where id=%s", (datetime.now().date(), issue_id))
            conn.commit()
            messagebox.showinfo("Success", "Book returned successfully!")
            win.destroy()
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
        finally:
            try: conn.close()
            except: pass
    tk.Button(win, text="return", command=save_return).grid(row =1, column=0, columnspan=2, pady=8)


#books view pan func
def view_issued():
    try:
        conn= get_connection()
        cur= conn.cursor()
        cur.execute("SELECT id, book_id, member_id, issue_date, return_date from issued_books ORDER BY id DESC")
        rows=cur.fetchall()
    except Exception as e:
        messagebox.showwarning("DB Error", str(e))
        return
    finally:
        try: conn.close()
        except: pass
    
    win = tk.Toplevel(root)
    win.title("Issued Books")
    win.geometry("700x350")

    cols= ("ID", "Book ID", "Member ID", "Issue Date", "Return date")
    tree = ttk.Treeview(win, columns=cols, show="headings")
    for c in cols:
        tree.heading(c, text=c); tree.column(c, width=120, anchor="center")
    tree.pack(fill="both", expand=True)

    for r in rows:
        tree.insert("", tk.END, values=r)
    

if __name__=="__main__":
    root = tk.Tk()
    root.title("library management system")
    root.geometry("420x520")

    tk.Button(root, text="Add book", width=25, command=add_book, bg="lightblue", fg="black").pack(pady=6)
    tk.Button(root, text="View books", width=25,command=view_books, bg="lightgreen", fg="black").pack(pady=6)
    tk.Button(root, text="Add member", width=25, command=add_member, bg="orange", fg="white").pack(pady=6)
    tk.Button(root, text="Issue book", width=25, command=issue_book, bg="purple", fg="white").pack(pady=6)
    tk.Button(root, text="Return book", width=25, command=return_book,bg="brown", fg="white").pack(pady=6)
    tk.Button(root, text="View Issued", width=25, command=view_issued, bg="pink", fg="black").pack(pady=6)
    tk.Button(root, text="Exit", width=25, command=root.quit,bg="red", fg="white").pack(pady=8)

    root.mainloop()
