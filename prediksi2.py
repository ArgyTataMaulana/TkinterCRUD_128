import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

# Buat window utama
window = tk.Tk()
window.title("Prediksi Fakultas")
window.geometry("900x700")

# Koneksi database
conn = sqlite3.connect('nilai_siswa.db')
cursor = conn.cursor()

# Buat tabel
cursor.execute('''
    CREATE TABLE IF NOT EXISTS nilai_siswa (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nama_siswa TEXT,
        biologi INTEGER,
        fisika INTEGER,
        inggris INTEGER,
        prediksi_fakultas TEXT
    )
''')
conn.commit()

# Variable untuk menyimpan ID yang dipilih
selected_id = None

# Fungsi prediksi fakultas
def prediksi_fakultas(biologi, fisika, inggris):
    if biologi > fisika and biologi > inggris:
        return "Kedokteran"
    elif fisika > biologi and fisika > inggris:
        return "Teknik"
    elif inggris > biologi and inggris > fisika:
        return "Bahasa"
    else:
        # Jika ada nilai sama, pilih yang pertama lebih tinggi
        if biologi >= fisika and biologi >= inggris:
            return "Kedokteran"
        elif fisika >= inggris:
            return "Teknik"
        else:
            return "Bahasa"

# Fungsi submit
def submit_nilai():
    nama = entry_nama.get()
    biologi = entry_biologi.get()
    fisika = entry_fisika.get()
    inggris = entry_inggris.get()
    
    # Validasi input kosong
    if nama == "" or biologi == "" or fisika == "" or inggris == "":
        messagebox.showwarning("Peringatan", "Semua field harus diisi!")
        return
    
    # Konversi ke integer
    try:
        biologi = int(biologi)
        fisika = int(fisika)
        inggris = int(inggris)
    except:
        messagebox.showerror("Error", "Nilai harus berupa angka!")
        return
    
    # Validasi rentang nilai
    if biologi < 0 or biologi > 100 or fisika < 0 or fisika > 100 or inggris < 0 or inggris > 100:
        messagebox.showwarning("Peringatan", "Nilai harus antara 0-100!")
        return
    
    # Prediksi fakultas
    hasil_prediksi = prediksi_fakultas(biologi, fisika, inggris)
    
    # Simpan ke database
    cursor.execute("INSERT INTO nilai_siswa (nama_siswa, biologi, fisika, inggris, prediksi_fakultas) VALUES (?, ?, ?, ?, ?)",
                   (nama, biologi, fisika, inggris, hasil_prediksi))
    conn.commit()
    
    # Tampilkan pesan
    messagebox.showinfo("Berhasil", f"Data berhasil disimpan!\nPrediksi Fakultas: {hasil_prediksi}")
    
    # Kosongkan form
    clear_form()
    
    # Refresh tabel
    tampilkan_data()

# Fungsi update data
def update_nilai():
    global selected_id
    
    if selected_id is None:
        messagebox.showwarning("Peringatan", "Pilih data yang ingin diupdate terlebih dahulu!")
        return
    
    nama = entry_nama.get()
    biologi = entry_biologi.get()
    fisika = entry_fisika.get()
    inggris = entry_inggris.get()
    
    # Validasi input kosong
    if nama == "" or biologi == "" or fisika == "" or inggris == "":
        messagebox.showwarning("Peringatan", "Semua field harus diisi!")
        return
    
    # Konversi ke integer
    try:
        biologi = int(biologi)
        fisika = int(fisika)
        inggris = int(inggris)
    except:
        messagebox.showerror("Error", "Nilai harus berupa angka!")
        return
    
    # Validasi rentang nilai
    if biologi < 0 or biologi > 100 or fisika < 0 or fisika > 100 or inggris < 0 or inggris > 100:
        messagebox.showwarning("Peringatan", "Nilai harus antara 0-100!")
        return
    
    # Prediksi fakultas
    hasil_prediksi = prediksi_fakultas(biologi, fisika, inggris)
    
    # Update ke database
    cursor.execute("""UPDATE nilai_siswa 
                   SET nama_siswa=?, biologi=?, fisika=?, inggris=?, prediksi_fakultas=? 
                   WHERE id=?""",
                   (nama, biologi, fisika, inggris, hasil_prediksi, selected_id))
    conn.commit()
    
    # Tampilkan pesan
    messagebox.showinfo("Berhasil", f"Data berhasil diupdate!\nPrediksi Fakultas: {hasil_prediksi}")
    
    # Kosongkan form dan reset selected_id
    clear_form()
    selected_id = None
    
    # Refresh tabel
    tampilkan_data()

# Fungsi delete data
def delete_nilai():
    global selected_id
    
    if selected_id is None:
        messagebox.showwarning("Peringatan", "Pilih data yang ingin dihapus terlebih dahulu!")
        return
    
    # Konfirmasi hapus
    confirm = messagebox.askyesno("Konfirmasi", "Apakah Anda yakin ingin menghapus data ini?")
    
    if confirm:
        # Hapus dari database
        cursor.execute("DELETE FROM nilai_siswa WHERE id=?", (selected_id,))
        conn.commit()
        
        # Tampilkan pesan
        messagebox.showinfo("Berhasil", "Data berhasil dihapus!")
        
        # Kosongkan form dan reset selected_id
        clear_form()
        selected_id = None
        
        # Refresh tabel
        tampilkan_data()

# Fungsi untuk clear form
def clear_form():
    entry_nama.delete(0, tk.END)
    entry_biologi.delete(0, tk.END)
    entry_fisika.delete(0, tk.END)
    entry_inggris.delete(0, tk.END)

# Fungsi saat klik pada tabel
def on_tree_select(event):
    global selected_id
    
    # Ambil item yang dipilih
    selection = tree.selection()
    if selection:
        item = tree.item(selection[0])
        values = item['values']
        
        # Ambil ID dari database berdasarkan nama (karena ID tidak ditampilkan di tabel)
        cursor.execute("SELECT id FROM nilai_siswa WHERE nama_siswa=? AND biologi=? AND fisika=? AND inggris=?",
                      (values[0], values[1], values[2], values[3]))
        result = cursor.fetchone()
        
        if result:
            selected_id = result[0]
            
            # Isi form dengan data yang dipilih
            clear_form()
            entry_nama.insert(0, values[0])
            entry_biologi.insert(0, values[1])
            entry_fisika.insert(0, values[2])
            entry_inggris.insert(0, values[3])

# Fungsi tampilkan data
def tampilkan_data():
    # Hapus data lama di tabel
    for item in tree.get_children():
        tree.delete(item)
    
    # Ambil data dari database
    cursor.execute("SELECT nama_siswa, biologi, fisika, inggris, prediksi_fakultas FROM nilai_siswa")
    data = cursor.fetchall()
    
    # Masukkan data ke tabel
    for row in data:
        tree.insert("", "end", values=row)

# Judul
label_judul = tk.Label(window, text="SISTEM PREDIKSI FAKULTAS", font=("Arial", 16, "bold"))
label_judul.pack(pady=15)

# Frame untuk form input
frame_input = tk.Frame(window)
frame_input.pack(pady=10)

# Label dan Entry Nama
label_nama = tk.Label(frame_input, text="Nama Siswa:", font=("Arial", 10))
label_nama.grid(row=0, column=0, padx=5, pady=5, sticky="w")
entry_nama = tk.Entry(frame_input, width=30, font=("Arial", 10))
entry_nama.grid(row=0, column=1, padx=5, pady=5)

# Label dan Entry Biologi
label_biologi = tk.Label(frame_input, text="Nilai Biologi:", font=("Arial", 10))
label_biologi.grid(row=1, column=0, padx=5, pady=5, sticky="w")
entry_biologi = tk.Entry(frame_input, width=30, font=("Arial", 10))
entry_biologi.grid(row=1, column=1, padx=5, pady=5)

# Label dan Entry Fisika
label_fisika = tk.Label(frame_input, text="Nilai Fisika:", font=("Arial", 10))
label_fisika.grid(row=2, column=0, padx=5, pady=5, sticky="w")
entry_fisika = tk.Entry(frame_input, width=30, font=("Arial", 10))
entry_fisika.grid(row=2, column=1, padx=5, pady=5)

# Label dan Entry Inggris
label_inggris = tk.Label(frame_input, text="Nilai Inggris:", font=("Arial", 10))
label_inggris.grid(row=3, column=0, padx=5, pady=5, sticky="w")
entry_inggris = tk.Entry(frame_input, width=30, font=("Arial", 10))
entry_inggris.grid(row=3, column=1, padx=5, pady=5)

# Frame untuk buttons
frame_buttons = tk.Frame(window)
frame_buttons.pack(pady=10)

# Button Submit
button_submit = tk.Button(frame_buttons, text="Submit Nilai", command=submit_nilai, 
                         bg="#4CAF50", fg="white", font=("Arial", 10, "bold"), 
                         width=15, height=2)
button_submit.grid(row=0, column=0, padx=5)

# Button Update
button_update = tk.Button(frame_buttons, text="Update Data", command=update_nilai,
                         bg="#2196F3", fg="white", font=("Arial", 10, "bold"),
                         width=15, height=2)
button_update.grid(row=0, column=1, padx=5)

# Button Delete
button_delete = tk.Button(frame_buttons, text="Delete Data", command=delete_nilai,
                         bg="#f44336", fg="white", font=("Arial", 10, "bold"),
                         width=15, height=2)
button_delete.grid(row=0, column=2, padx=5)

# Button Clear
button_clear = tk.Button(frame_buttons, text="Clear Form", command=lambda: [clear_form(), globals().update({'selected_id': None})],
                        bg="#FF9800", fg="white", font=("Arial", 10, "bold"),
                        width=15, height=2)
button_clear.grid(row=0, column=3, padx=5)

# Label info
label_info = tk.Label(window, text="Klik pada baris tabel untuk memilih data yang akan diupdate/delete", 
                     font=("Arial", 9, "italic"), fg="gray")
label_info.pack(pady=5)

# Label tabel
label_tabel = tk.Label(window, text="Data Tersimpan", font=("Arial", 12, "bold"))
label_tabel.pack(pady=5)

# Frame untuk tabel
frame_tabel = tk.Frame(window)
frame_tabel.pack(pady=10, padx=20, fill="both", expand=True)

# Treeview (Tabel)
columns = ("Nama", "Biologi", "Fisika", "Inggris", "Prediksi Fakultas")
tree = ttk.Treeview(frame_tabel, columns=columns, show="headings", height=10)

# Heading kolom
tree.heading("Nama", text="Nama Siswa")
tree.heading("Biologi", text="Biologi")
tree.heading("Fisika", text="Fisika")
tree.heading("Inggris", text="Inggris")
tree.heading("Prediksi Fakultas", text="Prediksi Fakultas")

# Lebar kolom
tree.column("Nama", width=180)
tree.column("Biologi", width=100)
tree.column("Fisika", width=100)
tree.column("Inggris", width=100)
tree.column("Prediksi Fakultas", width=150)

# Bind event klik pada tabel
tree.bind('<<TreeviewSelect>>', on_tree_select)

# Scrollbar
scrollbar = ttk.Scrollbar(frame_tabel, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=scrollbar.set)

tree.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# Load data awal
tampilkan_data()

# Jalankan aplikasi
window.mainloop()

# Tutup koneksi saat aplikasi ditutup
conn.close()