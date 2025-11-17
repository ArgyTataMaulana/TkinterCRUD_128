import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

# Buat window utama
window = tk.Tk()
window.title("Prediksi Fakultas")
window.geometry("800x600")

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
    messagebox.showinfo("Berhasil", "Data berhasil disimpan!\nPrediksi Fakultas: " + hasil_prediksi)
    
    # Kosongkan form
    entry_nama.delete(0, tk.END)
    entry_biologi.delete(0, tk.END)
    entry_fisika.delete(0, tk.END)
    entry_inggris.delete(0, tk.END)
    
    # Refresh tabel
    tampilkan_data()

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
label_judul = tk.Label(window, text="Data Tersimpan", font=("Arial", 14, "bold"))
label_judul.pack(pady=10)

# Frame untuk form input
frame_input = tk.Frame(window)
frame_input.pack(pady=10)

# Label dan Entry Nama
label_nama = tk.Label(frame_input, text="Nama Siswa:")
label_nama.grid(row=0, column=0, padx=5, pady=5, sticky="w")
entry_nama = tk.Entry(frame_input, width=30)
entry_nama.grid(row=0, column=1, padx=5, pady=5)

# Label dan Entry Biologi
label_biologi = tk.Label(frame_input, text="Biologi:")
label_biologi.grid(row=1, column=0, padx=5, pady=5, sticky="w")
entry_biologi = tk.Entry(frame_input, width=30)
entry_biologi.grid(row=1, column=1, padx=5, pady=5)

# Label dan Entry Fisika
label_fisika = tk.Label(frame_input, text="Fisika:")
label_fisika.grid(row=2, column=0, padx=5, pady=5, sticky="w")
entry_fisika = tk.Entry(frame_input, width=30)
entry_fisika.grid(row=2, column=1, padx=5, pady=5)

# Label dan Entry Inggris
label_inggris = tk.Label(frame_input, text="Inggris:")
label_inggris.grid(row=3, column=0, padx=5, pady=5, sticky="w")
entry_inggris = tk.Entry(frame_input, width=30)
entry_inggris.grid(row=3, column=1, padx=5, pady=5)

# Button Submit
button_submit = tk.Button(window, text="Submit Nilai", command=submit_nilai)
button_submit.pack(pady=10)

# Frame untuk tabel
frame_tabel = tk.Frame(window)
frame_tabel.pack(pady=10, padx=20, fill="both", expand=True)

# Treeview (Tabel)
columns = ("Nama", "Biologi", "Fisika", "Inggris", "Prediksi Fakultas")
tree = ttk.Treeview(frame_tabel, columns=columns, show="headings")

# Heading kolom
tree.heading("Nama", text="Nama")
tree.heading("Biologi", text="Biologi")
tree.heading("Fisika", text="Fisika")
tree.heading("Inggris", text="Inggris")
tree.heading("Prediksi Fakultas", text="Prediksi Fakultas")

# Lebar kolom
tree.column("Nama", width=150)
tree.column("Biologi", width=100)
tree.column("Fisika", width=100)
tree.column("Inggris", width=100)
tree.column("Prediksi Fakultas", width=150)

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