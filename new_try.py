import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
import pandas as pd
from scipy.interpolate import griddata


class LayoutScaleApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Layout, Scale & Color Map Generator")
        self.root.geometry("1100x750")
        self.root.config(bg="#f0f0f0")

        tk.Label(root, text="Sound Intensity Map Generator",
                 font=("Arial", 18, "bold"), bg="#f0f0f0").pack(pady=10)

        # --- Buttons ---
        btn_frame = tk.Frame(root, bg="#f0f0f0")
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Select Layout", command=self.load_layout,
                  bg="#4CAF50", fg="white", font=("Arial", 12)).grid(row=0, column=0, padx=10)

        tk.Button(btn_frame, text="Enter Scale", command=self.enter_scale,
                  bg="#2196F3", fg="white", font=("Arial", 12)).grid(row=0, column=1, padx=10)

        tk.Button(btn_frame, text="Set Color Scale", command=self.set_color_scale,
                  bg="#FF9800", fg="white", font=("Arial", 12)).grid(row=0, column=2, padx=10)

        tk.Button(btn_frame, text="Load Excel Data", command=self.load_excel_data,
                  bg="#9C27B0", fg="white", font=("Arial", 12)).grid(row=0, column=3, padx=10)

        tk.Button(btn_frame, text="Generate Color Map", command=self.generate_colormap,
                  bg="#E91E63", fg="white", font=("Arial", 12)).grid(row=0, column=4, padx=10)

        # --- Info labels ---
        self.info_label = tk.Label(root, text="No scale entered yet", font=("Arial", 12),
                                   bg="#f0f0f0", fg="black")
        self.info_label.pack(pady=5)

        self.color_label = tk.Label(root, text="No color scale selected", font=("Arial", 12),
                                    bg="#f0f0f0", fg="black")
        self.color_label.pack(pady=5)

        self.data_label = tk.Label(root, text="No Excel data loaded", font=("Arial", 12),
                                   bg="#f0f0f0", fg="black")
        self.data_label.pack(pady=5)

        # --- Matplotlib figure ---
        self.fig, self.ax = plt.subplots(figsize=(8, 6))
        self.canvas = FigureCanvasTkAgg(self.fig, master=root)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # --- Variables ---
        self.layout_img = None
        self.color_map = LinearSegmentedColormap.from_list("default", ["blue", "green", "yellow", "red"], N=256)
        self.intensity_min = 0
        self.intensity_max = 100
        self.data = None
        self.extent = None
#------------------------------------------------------------------------------------------------------------
    # ---------------------------------------------------
    def load_layout(self):
        file_path = filedialog.askopenfilename(
            title="Select Layout Image",
            filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.bmp")]
        )
        if not file_path:
            return

        try:
            self.layout_img = Image.open(file_path)
            width, height = self.layout_img.size

            self.ax.clear()
            self.ax.imshow(self.layout_img, extent=(0, width, 0, height), origin="lower")
            self.ax.set_title("Loaded Layout (Default Scale)", fontsize=14)
            self.ax.set_xlabel("X-axis (pixels)")
            self.ax.set_ylabel("Y-axis (pixels)")
            self.ax.grid(True, linestyle="--", alpha=0.5)
            self.canvas.draw()

            self.extent = (0, width, 0, height)
            messagebox.showinfo("Success", "Layout loaded successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Could not load image: {e}")
#----------------------------------------------------------------------------
    # ---------------------------------------------------
    def enter_scale(self):
        if self.layout_img is None:
            messagebox.showwarning("Warning", "Load a layout image first!")
            return

        scale_win = tk.Toplevel(self.root)
        scale_win.title("Enter Scale")
        scale_win.geometry("400x300")
        scale_win.config(bg="#fafafa")

        tk.Label(scale_win, text="Choose Scale Input Type", font=("Arial", 14, "bold"),
                 bg="#fafafa").pack(pady=10)

        scale_type = tk.StringVar(value="cm")
        tk.Radiobutton(scale_win, text="Enter in cm", variable=scale_type, value="cm",
                       bg="#fafafa", font=("Arial", 12)).pack()
        tk.Radiobutton(scale_win, text="Enter in pixels", variable=scale_type, value="px",
                       bg="#fafafa", font=("Arial", 12)).pack()

        frame = tk.Frame(scale_win, bg="#fafafa")
        frame.pack(pady=15)

        tk.Label(frame, text="X Value:", bg="#fafafa").grid(row=0, column=0, padx=5, pady=5)
        x_entry = tk.Entry(frame, width=10)
        x_entry.grid(row=0, column=1)

        tk.Label(frame, text="Y Value:", bg="#fafafa").grid(row=1, column=0, padx=5, pady=5)
        y_entry = tk.Entry(frame, width=10)
        y_entry.grid(row=1, column=1)

        def submit_scale():
            x_val = x_entry.get()
            y_val = y_entry.get()
            if not x_val or not y_val:
                messagebox.showerror("Error", "Enter both X and Y values.")
                return

            width, height = self.layout_img.size

            if scale_type.get() == "cm":
                x_px_per_cm = width / float(x_val)
                y_px_per_cm = height / float(y_val)
                info = f"X = {x_val} cm = {x_px_per_cm:.2f} px/cm\nY = {y_val} cm = {y_px_per_cm:.2f} px/cm"
                self.extent = (0, float(x_val), 0, float(y_val))
                xlabel, ylabel = "X-axis (cm)", "Y-axis (cm)"
            else:
                info = f"X = {x_val} px\nY = {y_val} px"
                self.extent = (0, float(x_val), 0, float(y_val))
                xlabel, ylabel = "X-axis (px)", "Y-axis (px)"

            self.ax.clear()
            self.ax.imshow(self.layout_img, extent=self.extent, origin="lower")
            self.ax.set_xlabel(xlabel)
            self.ax.set_ylabel(ylabel)
            self.ax.set_title("Layout with X–Y Axis")
            self.ax.grid(True, linestyle="--", alpha=0.5)
            self.canvas.draw()

            self.info_label.config(text=info, fg="black", font=("Arial", 13, "bold"))
            scale_win.destroy()

        tk.Button(scale_win, text="Submit", command=submit_scale,
                  bg="#2196F3", fg="white", font=("Arial", 12)).pack(pady=10)
#---------------------------------------------------------------------------------------
    # ---------------------------------------------------
    def set_color_scale(self):
        color_win = tk.Toplevel(self.root)
        color_win.title("Color Scale Settings")
        color_win.geometry("400x400")
        color_win.config(bg="#fafafa")

        tk.Label(color_win, text="Select Color Theme", font=("Arial", 14, "bold"),
                 bg="#fafafa").pack(pady=10)

        colors = {
            "Red–Yellow–Blue": ["red", "yellow", "skyblue"],
            "Orange–Pink": ["orange", "pink"],
            "Green–Yellow–Red": ["green", "yellow", "red"],
            "Sky Blue–Purple": ["skyblue", "purple"],
            "Rainbow": ["red", "orange", "yellow", "green", "blue", "violet"]
        }

        selected_color = tk.StringVar(value="Green–Yellow–Red")

        for name in colors.keys():
            tk.Radiobutton(color_win, text=name, variable=selected_color, value=name,
                           bg="#fafafa", font=("Arial", 12)).pack(anchor="w", padx=30)

        # Intensity range
        tk.Label(color_win, text="\nEnter Intensity Range", font=("Arial", 13, "bold"),
                 bg="#fafafa").pack()

        range_frame = tk.Frame(color_win, bg="#fafafa")
        range_frame.pack(pady=5)
        tk.Label(range_frame, text="Min:", bg="#fafafa").grid(row=0, column=0, padx=5)
        min_entry = tk.Entry(range_frame, width=6)
        min_entry.insert(0, "30")
        min_entry.grid(row=0, column=1)
        tk.Label(range_frame, text="Max:", bg="#fafafa").grid(row=0, column=2, padx=5)
        max_entry = tk.Entry(range_frame, width=6)
        max_entry.insert(0, "90")
        max_entry.grid(row=0, column=3)

        def apply_color():
            try:
                self.intensity_min = float(min_entry.get())
                self.intensity_max = float(max_entry.get())
            except ValueError:
                messagebox.showerror("Error", "Enter valid numbers for range.")
                return

            self.color_map = LinearSegmentedColormap.from_list(
                "custom_cmap", colors[selected_color.get()], N=256
            )

            self.color_label.config(
                text=f"Color Scale: {selected_color.get()} | Range: {self.intensity_min}–{self.intensity_max} dB",
                fg="black", font=("Arial", 13, "bold")
            )
            messagebox.showinfo("Saved", "Color scale and range applied successfully!")
            color_win.destroy()

        tk.Button(color_win, text="Apply", command=apply_color,
                  bg="#FF5722", fg="white", font=("Arial", 12)).pack(pady=10)
#-----------------------------------------------------------------------------------
    # ---------------------------------------------------
    def load_excel_data(self):
        file_path = filedialog.askopenfilename(
            title="Select Excel File",
            filetypes=[("Excel Files", "*.xlsx;*.xls;*.csv")]
        )
        if not file_path:
            return
        try:
            if file_path.endswith(".csv"):
                self.data = pd.read_csv(file_path)
            else:
                self.data = pd.read_excel(file_path)

            if not {"X", "Y", "Intensity"}.issubset(self.data.columns):
                raise ValueError("File must have 'X', 'Y', and 'Intensity' columns.")

            self.data_label.config(
                text=f"Loaded data: {len(self.data)} points", fg="black", font=("Arial", 13, "bold")
            )
            messagebox.showinfo("Success", "Excel data loaded successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Could not load file: {e}")
            #---------------------------------------------------------------------
#----------------------------------------------------------------------
    def generate_colormap(self):
        if self.layout_img is None or self.data is None:
            messagebox.showwarning("Warning", "Load layout and Excel data first!")
            return

        x = self.data["X"]
        y = self.data["Y"]
        intensity = self.data["Intensity"]

        #  Clear plot 
        self.ax.clear()

        # Get layout image and its bounds 
        width, height = self.layout_img.size

        if self.extent is not None:
            img_extent = self.extent
        else:
            img_extent = (0, width, 0, height)

        #  Draw layout background first 
        self.ax.imshow(self.layout_img, extent=img_extent, origin="lower", alpha=0.9, zorder=1)

        #  Define small colored square size 
        square_size = 17 # adjust as needed
        norm = plt.Normalize(vmin=self.intensity_min, vmax=self.intensity_max)

        # Restrict color patches to layout bounds 
        x_min, x_max, y_min, y_max = img_extent

        for xi, yi, val in zip(x, y, intensity):
            # Only draw if inside layout area
            if x_min <= xi <= x_max and y_min <= yi <= y_max:
                color = self.color_map(norm(val))
                rect = plt.Rectangle(
                    (xi - square_size / 2, yi - square_size / 2),
                    square_size, square_size,
                    facecolor=color, edgecolor='black', linewidth=0.3,
                    alpha=0.7, zorder=2
                )
                self.ax.add_patch(rect)

        #  Coordinate dots (optional) 
        self.ax.scatter(x, y, c=[self.color_map(norm(v)) for v in intensity],
                        edgecolors='black', linewidths=0.4, s=10, zorder=3)

        # Set axis and title 
        self.ax.set_xlim(x_min, x_max)
        self.ax.set_ylim(y_min, y_max)
        self.ax.set_xlabel("X Coordinate")
        self.ax.set_ylabel("Y Coordinate")
        self.ax.set_title("Sound Intensity Map (Colors Restricted to Layout)")

        self.ax.grid(True, linestyle="--", alpha=0.3)

        # Add colorbar 
        sm = plt.cm.ScalarMappable(cmap=self.color_map, norm=norm)
        sm.set_array([])
        cbar = self.fig.colorbar(sm, ax=self.ax)
        cbar.set_label("Sound Intensity (dB)")

        self.canvas.draw()
        messagebox.showinfo("Done", "Color squares plotted only within layout area!")




#  Run App 
root = tk.Tk()
app = LayoutScaleApp(root)
root.mainloop()
