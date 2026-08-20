import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image

# Step 1: Load layout image
try:
    layout = Image.open("layout.png")
except FileNotFoundError:
    print("WARNING: layout.png not found. Using a dummy white background.")
    layout = Image.new('RGB', (800, 600), color='white')  # Dummy image

width, height = layout.size

# Step 2: Read sound data
try:
    data = pd.read_csv("sound_data.csv")
except FileNotFoundError:
    print("WARNING: sound_data.csv not found. Using dummy data.")
    np.random.seed(42)
    x = np.random.randint(50, width - 50, 20)
    y = np.random.randint(50, height - 50, 20)
    intensity = np.random.uniform(30, 90, 20)
    data = pd.DataFrame({'X': x, 'Y': y, 'Intensity': intensity})

x = data["X"]
y = data["Y"]
intensity = data["Intensity"]

# 🎨 Step 3: Define custom colormap (green → faint yellow → orange → red)
colors = [
    (0.0, "green"),        # lowest intensity
    (0.4, "#f7f58a"),      # faint yellow
    (0.7, "orange"),       # medium-high intensity
    (1.0, "red")           # highest intensity
]
custom_cmap = LinearSegmentedColormap.from_list("intensity_cmap", [c[1] for c in colors], N=256)

# Step 4: Plot layout and overlay localized points
plt.figure(figsize=(10, 8))
plt.imshow(layout, extent=(0, width, 0, height), origin='lower')

scatter = plt.scatter(
    x, y,
    c=intensity,             # Color based on intensity values
    cmap=custom_cmap,        # 🌈 Custom color map
    s=1000,
    marker='o',
    alpha=0.75,
    edgecolors='black',
    linewidths=0.8,
    label='Localized Intensity'
)

# Step 5: Add colorbar and labels
cbar = plt.colorbar(scatter)
cbar.set_label("Sound Intensity (dB)", fontsize=12)
cbar.ax.tick_params(labelsize=10)
cbar.outline.set_edgecolor("black")
cbar.outline.set_linewidth(1.2)

# Optional: Add labels and title
plt.title("Localized Sound Intensity Map (Green → Yellow → Orange → Red)", fontsize=14)
plt.xlabel("X Coordinate (pixels)")
plt.ylabel("Y Coordinate (pixels)")
plt.legend(loc='upper right')
plt.axis('tight')

plt.show()
