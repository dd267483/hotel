import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from mysql.connector import Error
from datetime import datetime

def connect_db():
    try:
        conn = mysql.connector.connect(
            host='localhost',
            database='hotel',
            user='root',
            password=''
        )
        return conn
    except Error as e:
        messagebox.showerror("Помилка підключення", f"Не вдалося підключитися:\n{e}")
        return None

def fetch_guests():
    conn = connect_db()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT Guest_ID, First_Name, Last_Name, Phone, Email, Document_ID FROM Guests")
        rows = cursor.fetchall()
        for item in tree_guests.get_children():
            tree_guests.delete(item)
        for row in rows:
            tree_guests.insert('', tk.END, values=row)
        cursor.close()
        conn.close()

def add_guest():
    fname = entry_fname.get()
    lname = entry_lname.get()
    phone = entry_phone.get()
    email = entry_email.get()
    doc_id = entry_doc.get()

    if not (fname and lname and doc_id):
        messagebox.showwarning("Помилка", "Ім'я, Прізвище та Документ є обов'язковими!")
        return

    conn = connect_db()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO Guests (First_Name, Last_Name, Phone, Email, Document_ID) VALUES (%s, %s, %s, %s, %s)", (fname, lname, phone, email, doc_id))
            conn.commit()
            messagebox.showinfo("Успіх", "Гостя успішно додано!")
            clear_form()
            fetch_guests()
            update_booking_dropdowns()
        except Error as e:
            messagebox.showerror("Помилка", f"Помилка БД:\n{e}")
        finally:
            cursor.close()
            conn.close()

def clear_form():
    entry_fname.delete(0, tk.END)
    entry_lname.delete(0, tk.END)
    entry_phone.delete(0, tk.END)
    entry_email.delete(0, tk.END)
    entry_doc.delete(0, tk.END)

def update_booking_dropdowns():
    conn = connect_db()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT Type_ID, Name, Base_Price FROM Room_Types")
        types = cursor.fetchall()
        combo_room_type['values'] = [f"{t[0]} - {t[1]} ({t[2]} грн/ніч)" for t in types]

        cursor.execute("SELECT Guest_ID, First_Name, Last_Name FROM Guests")
        guests = cursor.fetchall()
        combo_guest['values'] = [f"{g[0]} - {g[1]} {g[2]}" for g in guests]

        cursor.close()
        conn.close()

def calculate_total(*args):
    try:
        date_in_str = entry_date_in.get()
        date_out_str = entry_date_out.get()
        room_type_sel = combo_room_type.get()

        if not (date_in_str and date_out_str and room_type_sel):
            return

        d_in = datetime.strptime(date_in_str, "%Y-%m-%d")
        d_out = datetime.strptime(date_out_str, "%Y-%m-%d")
        days = (d_out - d_in).days

        entry_pay_amount.config(state='normal')
        entry_pay_amount.delete(0, tk.END)

        if days <= 0:
            entry_pay_amount.insert(0, "Помилка дат")
        else:
            price_part = room_type_sel.split("(")[1]
            price_str = price_part.split(" ")[0]
            base_price = float(price_str)

            total_sum = days * base_price
            entry_pay_amount.insert(0, f"{total_sum:.2f}")

        entry_pay_amount.config(state='readonly')
    except Exception:
        pass

def on_room_type_select(event):
    selected_type = combo_room_type.get()
    if not selected_type:
        return

    type_id = selected_type.split(" - ")[0]
    conn = connect_db()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT Room_ID, Room_Number FROM Rooms WHERE Type_ID = %s AND Status = 'Вільний'", (type_id,))
        rooms = cursor.fetchall()
        cursor.close()
        conn.close()

        room_options = [f"{r[0]} - Кімната {r[1]}" for r in rooms]
        combo_room['values'] = room_options
        if room_options:
            combo_room.current(0)
            combo_room['state'] = 'readonly'
        else:
            combo_room.set("Немає вільних номерів")
            combo_room['state'] = 'disabled'

    calculate_total()

def process_booking():
    guest_sel = combo_guest.get()
    room_sel = combo_room.get()
    date_in = entry_date_in.get()
    date_out = entry_date_out.get()
    pay_method = combo_pay_method.get()
    pay_amount = entry_pay_amount.get()

    if not (guest_sel and room_sel and date_in and date_out and pay_amount) or pay_amount == "Помилка дат":
        messagebox.showwarning("Помилка", "Перевірте правильність заповнення всіх полів!")
        return

    guest_id = guest_sel.split(" - ")[0]
    room_id = room_sel.split(" - ")[0]
    amount = float(pay_amount)

    conn = connect_db()
    if conn:
        try:
            cursor = conn.cursor()
            conn.start_transaction()

            sql_res = "INSERT INTO Reservations (Guest_ID, Room_ID, Check_In_Date, Check_Out_Date, Total_Price, Status) VALUES (%s, %s, %s, %s, %s, 'Активне')"
            cursor.execute(sql_res, (guest_id, room_id, date_in, date_out, amount))
            reservation_id = cursor.lastrowid

            cursor.execute("UPDATE Rooms SET Status = 'Зайнятий' WHERE Room_ID = %s", (room_id,))
            cursor.execute("INSERT INTO Payments (Reservation_ID, Amount, Method) VALUES (%s, %s, %s)",(reservation_id, amount, pay_method))

            conn.commit()
            messagebox.showinfo("Успіх", f"Бронювання №{reservation_id} успішно оформлено!")

            entry_pay_amount.config(state='normal')
            entry_pay_amount.delete(0, tk.END)
            on_room_type_select(None)
            fetch_active_bookings()

        except Error as e:
            conn.rollback()
            messagebox.showerror("Помилка", f"Збій при бронюванні:\n{e}")
        finally:
            cursor.close()
            conn.close()

def fetch_active_bookings():
    conn = connect_db()
    if conn:
        cursor = conn.cursor()
        query = """
            SELECT r.Reservation_ID, CONCAT(g.First_Name, ' ', g.Last_Name), rm.Room_Number, 
                   r.Check_In_Date, r.Check_Out_Date, r.Total_Price
            FROM Reservations r
            JOIN Guests g ON r.Guest_ID = g.Guest_ID
            JOIN Rooms rm ON r.Room_ID = rm.Room_ID
            WHERE r.Status = 'Активне'
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        for item in tree_res.get_children():
            tree_res.delete(item)
        for row in rows:
            tree_res.insert('', tk.END, values=row)
        cursor.close()
        conn.close()


def delete_booking():
    selected = tree_res.selection()
    if not selected:
        messagebox.showwarning("Увага", "Спочатку оберіть бронювання зі списку для видалення!")
        return

    res_id = tree_res.item(selected[0])['values'][0]

    if messagebox.askyesno("Підтвердження",f"Ви впевнені, що хочете видалити бронювання №{res_id}?\nНомер знову стане вільним."):
        conn = connect_db()
        if conn:
            try:
                cursor = conn.cursor()
                conn.start_transaction()

                cursor.execute("SELECT Room_ID FROM Reservations WHERE Reservation_ID = %s", (res_id,))
                result = cursor.fetchone()
                if result:
                    room_id = result[0]
                    cursor.execute("UPDATE Rooms SET Status = 'Вільний' WHERE Room_ID = %s", (room_id,))

                cursor.execute("DELETE FROM Reservations WHERE Reservation_ID = %s", (res_id,))

                conn.commit()
                messagebox.showinfo("Успіх", "Бронь знято. Номер знову вільний.")

                fetch_active_bookings()
                on_room_type_select(None)

            except Error as e:
                conn.rollback()
                messagebox.showerror("Помилка", f"Не вдалося видалити бронювання:\n{e}")
            finally:
                cursor.close()
                conn.close()

root = tk.Tk()
root.title("Система управління готелем")
root.geometry("850x550")

notebook = ttk.Notebook(root)
notebook.pack(fill=tk.BOTH, expand=True)

tab_guests = tk.Frame(notebook)
tab_booking = tk.Frame(notebook)
tab_active = tk.Frame(notebook)

notebook.add(tab_guests, text="Керування Гостями")
notebook.add(tab_booking, text="Нове Бронювання")
notebook.add(tab_active, text="Активні бронювання")

frame_form = tk.LabelFrame(tab_guests, text="Дані гостя", padx=10, pady=10)
frame_form.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

tk.Label(frame_form, text="Ім'я *").grid(row=0, column=0, sticky=tk.W, pady=5)
entry_fname = tk.Entry(frame_form);
entry_fname.grid(row=0, column=1, pady=5)

tk.Label(frame_form, text="Прізвище *").grid(row=1, column=0, sticky=tk.W, pady=5)
entry_lname = tk.Entry(frame_form);
entry_lname.grid(row=1, column=1, pady=5)

tk.Label(frame_form, text="Телефон").grid(row=2, column=0, sticky=tk.W, pady=5)
entry_phone = tk.Entry(frame_form);
entry_phone.grid(row=2, column=1, pady=5)

tk.Label(frame_form, text="Email").grid(row=3, column=0, sticky=tk.W, pady=5)
entry_email = tk.Entry(frame_form);
entry_email.grid(row=3, column=1, pady=5)

tk.Label(frame_form, text="Документ (ID) *").grid(row=4, column=0, sticky=tk.W, pady=5)
entry_doc = tk.Entry(frame_form);
entry_doc.grid(row=4, column=1, pady=5)

tk.Button(frame_form, text="Додати гостя", command=add_guest, bg="#4CAF50", fg="white").grid(row=5, column=0, columnspan=2, pady=15, sticky=tk.EW)
tk.Button(frame_form, text="Очистити форму", command=clear_form).grid(row=6, column=0, columnspan=2, pady=5, sticky=tk.EW)

frame_table = tk.Frame(tab_guests)
frame_table.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

columns = ('id', 'fname', 'lname', 'phone', 'email', 'doc')
tree_guests = ttk.Treeview(frame_table, columns=columns, show='headings')
tree_guests.heading('id', text='ID');
tree_guests.heading('fname', text='Ім\'я');
tree_guests.heading('lname', text='Прізвище')
tree_guests.heading('phone', text='Телефон');
tree_guests.heading('email', text='Email');
tree_guests.heading('doc', text='Документ')
tree_guests.column('id', width=30);
tree_guests.column('fname', width=90);
tree_guests.column('lname', width=90)
tree_guests.pack(fill=tk.BOTH, expand=True)

scroll_frame = tk.Frame(tab_booking, padx=20, pady=20)
scroll_frame.pack(fill=tk.BOTH, expand=True)

frame_step1 = tk.LabelFrame(scroll_frame, text="Крок 1: Вибір номера", padx=10, pady=10)
frame_step1.pack(fill=tk.X, pady=5)

tk.Label(frame_step1, text="Оберіть тип номера:").grid(row=0, column=0, sticky=tk.W, padx=5)
combo_room_type = ttk.Combobox(frame_step1, width=40, state="readonly")
combo_room_type.grid(row=0, column=1, padx=5, pady=5)
combo_room_type.bind("<<ComboboxSelected>>", on_room_type_select)

tk.Label(frame_step1, text="Вільні номери:").grid(row=1, column=0, sticky=tk.W, padx=5)
combo_room = ttk.Combobox(frame_step1, width=40, state="disabled")
combo_room.grid(row=1, column=1, padx=5, pady=5)

frame_step2 = tk.LabelFrame(scroll_frame, text="Крок 2: Інформація про проживання", padx=10, pady=10)
frame_step2.pack(fill=tk.X, pady=5)

tk.Label(frame_step2, text="Оберіть гостя:").grid(row=0, column=0, sticky=tk.W, padx=5)
combo_guest = ttk.Combobox(frame_step2, width=40, state="readonly")
combo_guest.grid(row=0, column=1, padx=5, pady=5)

tk.Label(frame_step2, text="Заїзд (РРРР-ММ-ДД):").grid(row=1, column=0, sticky=tk.W, padx=5)
entry_date_in = tk.Entry(frame_step2, width=20)
entry_date_in.insert(0, "2026-06-11")
entry_date_in.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
entry_date_in.bind("<KeyRelease>", calculate_total)

tk.Label(frame_step2, text="Виїзд (РРРР-ММ-ДД):").grid(row=2, column=0, sticky=tk.W, padx=5)
entry_date_out = tk.Entry(frame_step2, width=20)
entry_date_out.insert(0, "2026-06-15")
entry_date_out.grid(row=2, column=1, sticky=tk.W, padx=5, pady=5)
entry_date_out.bind("<KeyRelease>", calculate_total)

frame_step3 = tk.LabelFrame(scroll_frame, text="Крок 3: Реквізити для оплати", padx=10, pady=10)
frame_step3.pack(fill=tk.X, pady=5)

tk.Label(frame_step3, text="Спосіб оплати:").grid(row=0, column=0, sticky=tk.W, padx=5)
combo_pay_method = ttk.Combobox(frame_step3, values=["Картка", "Готівка", "Переказ"], state="readonly", width=18)
combo_pay_method.current(0)
combo_pay_method.grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)

tk.Label(frame_step3, text="Сума до сплати (грн):").grid(row=1, column=0, sticky=tk.W, padx=5)
entry_pay_amount = tk.Entry(frame_step3, width=20)
entry_pay_amount.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)

tk.Button(scroll_frame, text="Підтвердити бронювання", command=process_booking, bg="#2196F3", fg="white", font=("Arial", 11, "bold")).pack(fill=tk.X, pady=10)

top_frame_active = tk.Frame(tab_active, pady=10, padx=10)
top_frame_active.pack(fill=tk.X)

tk.Button(top_frame_active, text="Видалити бронь (Звільнити номер)", command=delete_booking, bg="#f44336", fg="white", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
tk.Button(top_frame_active, text="Оновити список", command=fetch_active_bookings).pack(side=tk.LEFT, padx=10)

cols_res = ('res_id', 'guest_name', 'room_num', 'check_in', 'check_out', 'total')
tree_res = ttk.Treeview(tab_active, columns=cols_res, show='headings')
tree_res.heading('res_id', text='Бронь №')
tree_res.heading('guest_name', text='Гість')
tree_res.heading('room_num', text='Кімната')
tree_res.heading('check_in', text='Дата заїзду')
tree_res.heading('check_out', text='Дата виїзду')
tree_res.heading('total', text='Сума (грн)')

tree_res.column('res_id', width=60, anchor=tk.CENTER)
tree_res.column('room_num', width=70, anchor=tk.CENTER)

tree_res.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

fetch_guests()
update_booking_dropdowns()
fetch_active_bookings()

root.mainloop()