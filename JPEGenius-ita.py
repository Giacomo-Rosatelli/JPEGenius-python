import os
import tkinter as tk
from tkinter import filedialog, messagebox, Toplevel
from tkinter.ttk import Progressbar
from PIL import Image, ImageTk
import threading
import time
from datetime import datetime


class JPEGCompressorBatchApp:
    def __init__(self, root):
        self.root = root
        self.root.title("JPEGenius")
        self.root.geometry("600x550")
        self.root.resizable(False, False)

        self.image_paths = []
        self.output_folder = ""

        # GUI widgets
        tk.Label(root, text="Seleziona file JPEG da comprimere", font=("Arial", 12)).pack(pady=10)
        tk.Button(root, text="Scegli immagini", command=self.select_images, width=30).pack(pady=5)
        tk.Button(root, text="Crea/Scegli cartella di destinazione", command=self.select_output_folder, width=30).pack(pady=5)

        tk.Label(root, text="Qualità JPEG (bassa = alta compressione)", font=("Arial", 10)).pack()
        self.quality_slider = tk.Scale(root, from_=10, to=95, orient=tk.HORIZONTAL)
        self.quality_slider.set(40)
        self.quality_slider.pack()

        tk.Button(root, text="Mostra Anteprima", command=self.show_preview, width=25, bg="lightgray").pack(pady=5)
        tk.Button(root, text="Comprimi Tutto", command=self.start_batch_compression, bg="lightblue", width=25).pack(pady=5)

        self.progress = Progressbar(root, orient=tk.HORIZONTAL, length=400, mode='determinate')
        self.progress.pack(pady=5)

        self.status_label = tk.Label(root, text="", wraplength=550, fg="green", justify="left")
        self.status_label.pack(pady=5)

    def select_images(self):
        files = filedialog.askopenfilenames(
            title="Seleziona file JPEG",
            filetypes=[("JPEG files", "*.jpg *.jpeg")]
        )
        self.image_paths = [f for f in files if f.lower().endswith(('.jpg', '.jpeg'))]
        self.status_label.config(text=f"{len(self.image_paths)} file JPEG selezionati.", fg="black")
        self.progress['value'] = 0

    def select_output_folder(self):
        folder = filedialog.askdirectory(title="Scegli cartella di destinazione")
        if folder:
            self.output_folder = folder
            self.status_label.config(text=f"Cartella selezionata:\n{folder}", fg="blue")

    def show_preview(self):
        if not self.image_paths:
            messagebox.showwarning("Attenzione", "Seleziona almeno un file JPEG.")
            return

        preview_win = Toplevel(self.root)
        preview_win.title("Anteprima compressione")
        preview_win.geometry("1100x700")

        index = tk.IntVar(value=0)

        main_frame = tk.Frame(preview_win)
        main_frame.pack(fill="both", expand=True)

        list_frame = tk.Frame(main_frame, width=250, bg="#f0f0f0", relief="sunken", bd=1)
        list_frame.pack(side="left", fill="y")

        preview_frame = tk.Frame(main_frame)
        preview_frame.pack(side="right", fill="both", expand=True)

        top_frame = tk.Frame(preview_frame)
        top_frame.pack(pady=10)

        image_frame = tk.Frame(preview_frame)
        image_frame.pack(pady=5)

        button_frame = tk.Frame(preview_frame)
        button_frame.pack(pady=10)

        def update_file_list():
            for widget in list_frame.winfo_children():
                widget.destroy()

            tk.Label(list_frame, text="File selezionati", font=("Arial", 12, "bold"), bg="#f0f0f0").pack(pady=10)

            for i, filepath in enumerate(self.image_paths):
                filename = os.path.basename(filepath)
                font = ("Arial", 10, "bold") if i == index.get() else ("Arial", 10)

                row = tk.Frame(list_frame, bg="#f0f0f0")
                row.pack(fill="x", padx=5, pady=2)

                tk.Label(row, text=f"{i+1}. {filename}", font=font, bg="#f0f0f0", anchor="w").pack(side="left", fill="x", expand=True)
                tk.Button(row, text="❌", command=lambda i=i: remove_file(i), relief="flat", fg="red", bg="#f0f0f0").pack(side="right")

        def update_preview():
            for widget in top_frame.winfo_children():
                widget.destroy()
            for widget in image_frame.winfo_children():
                widget.destroy()

            update_file_list()

            path = self.image_paths[index.get()]
            quality = self.quality_slider.get()
            filename = os.path.basename(path)

            img = Image.open(path).convert("RGB")
            img_resized = img.resize((400, 400))

            original_size = os.path.getsize(path) / 1024
            temp_path = "temp_preview.jpg"
            img.save(temp_path, "JPEG", quality=quality)
            compressed_img = Image.open(temp_path).resize((400, 400))
            compressed_size = os.path.getsize(temp_path) / 1024

            risparmio_kb = original_size - compressed_size
            percentuale = (compressed_size / original_size) * 100 if original_size else 0

            info_text = (
                f"[{index.get() + 1} di {len(self.image_paths)}]  "
                f"{filename}   "
                f"📦 {original_size:.1f} KB → {compressed_size:.1f} KB   "
                f"📊 Compressione: {100 - percentuale:.1f}%   "
                f"💾 Risparmio: {risparmio_kb:.1f} KB"
            )
            tk.Label(top_frame, text=info_text, font=("Arial", 11), fg="darkblue").pack()

            original_tk = ImageTk.PhotoImage(img_resized)
            compressed_tk = ImageTk.PhotoImage(compressed_img)

            tk.Label(image_frame, text="Originale", font=("Arial", 12)).grid(row=0, column=0, padx=40)
            tk.Label(image_frame, text="Compressa", font=("Arial", 12)).grid(row=0, column=1, padx=40)
            tk.Label(image_frame, image=original_tk).grid(row=1, column=0, padx=40)
            tk.Label(image_frame, image=compressed_tk).grid(row=1, column=1, padx=40)

            # Mantieni riferimenti per non far sparire le immagini
            preview_win.original_img = original_tk
            preview_win.compressed_img = compressed_tk

        def remove_file(i):
            del self.image_paths[i]
            if not self.image_paths:
                preview_win.destroy()
                return
            if index.get() >= len(self.image_paths):
                index.set(len(self.image_paths) - 1)
            update_preview()

        def avanti():
            if index.get() < len(self.image_paths) - 1:
                index.set(index.get() + 1)
                update_preview()

        def indietro():
            if index.get() > 0:
                index.set(index.get() - 1)
                update_preview()

        tk.Button(button_frame, text="◀ Precedente", command=indietro).pack(side="left", padx=20)
        tk.Button(button_frame, text="Successivo ▶", command=avanti).pack(side="right", padx=20)

        update_preview()

    def start_batch_compression(self):
        if not self.image_paths:
            messagebox.showwarning("Attenzione", "Seleziona almeno un file JPEG.")
            return
        if not self.output_folder:
            messagebox.showwarning("Attenzione", "Seleziona una cartella di destinazione.")
            return
        thread = threading.Thread(target=self.compress_images_batch)
        thread.start()

    def compress_images_batch(self):
        try:
            total = len(self.image_paths)
            quality = self.quality_slider.get()
            log_path = os.path.join(self.output_folder, "log.txt")

            with open(log_path, "a", encoding="utf-8") as log_file:
                log_file.write(f"\n--- Compressione eseguita il {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ---\n")
                log_file.write(f"Cartella di destinazione: {self.output_folder}\n")
                log_file.write(f"Qualità JPEG impostata: {quality}\n")
                log_file.write(f"Totale immagini selezionate: {total}\n\n")

                for idx, path in enumerate(self.image_paths, start=1):
                    filename = os.path.basename(path)
                    new_path = os.path.join(self.output_folder, filename)

                    img = Image.open(path).convert("RGB")
                    img.save(new_path, "JPEG", quality=quality)

                    original_size = os.path.getsize(path) / 1024
                    compressed_size = os.path.getsize(new_path) / 1024

                    log_file.write(f"{idx}. {filename}: {original_size:.1f} KB → {compressed_size:.1f} KB\n")

                    self.progress['value'] = (idx / total) * 100
                    time.sleep(0.1)

                log_file.write("Compressione completata con successo.\n")
                log_file.write("-" * 50 + "\n")

            self.status_label.config(
                text=f"✅ Completato! File compressi salvati in:\n{self.output_folder}\n\nLog aggiornato: log.txt",
                fg="green"
            )
            self.image_paths = []
            self.progress['value'] = 0

        except Exception as e:
            self.status_label.config(text=f"❌ Errore: {e}", fg="red")
            self.progress['value'] = 0


if __name__ == "__main__":
    root = tk.Tk()
    app = JPEGCompressorBatchApp(root)
    root.mainloop()
