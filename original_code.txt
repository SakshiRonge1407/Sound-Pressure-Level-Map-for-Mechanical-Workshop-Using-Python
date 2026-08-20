
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import griddata
from PIL import Image

# Step 1: Load layout image
layout = Image.open("layout.png")
width, height = layout.size

# Step 2: Read sound data
data = pd.read_csv("sound_data.csv")
x = data["X"]
y = data["Y"]
intensity = data["Intensity"]

# Step 3: Create a grid for smooth interpolation
grid_x, grid_y = np.mgrid[0:width:500j, 0:height:500j]
grid_intensity = griddata((x, y), intensity, (grid_x, grid_y), method="cubic")

# Step 4: Plot layout and overlay heatmap
plt.figure(figsize=(10, 8))

# Display layout as background
plt.imshow(layout, extent=(0, width, 0, height), origin='lower')

# Overlay heatmap (smooth weather-like)
plt.imshow(grid_intensity.T, extent=(0, width, 0, height),
           origin='lower', cmap='turbo', alpha=0.55)

# Overlay contour lines (optional, for forecast style)
contours = plt.contour(grid_x, grid_y, grid_intensity, 10, colors='black', linewidths=0.5, alpha=0.6)
plt.clabel(contours, inline=True, fontsize=8, fmt="%.0f")

# Plot sensor points
plt.scatter(x, y, c='white', edgecolors='black', s=80, label='Sensor Points')


# Add colorbar, title, and labels
plt.colorbar(label="Sound Intensity (dB)")
plt.title("Weather-style Sound Intensity Forecast Map")
plt.xlabel("X Coordinate (pixels)")
plt.ylabel("Y Coordinate (pixels)")
plt.legend(loc='upper right')

plt.show()
