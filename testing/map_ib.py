import ee
import matplotlib
matplotlib.use('TkAgg')  # ensures multiple windows open

import matplotlib.pyplot as plt
import numpy as np
import requests
from io import BytesIO
from PIL import Image

# Run only first time, then comment
# ee.Authenticate()

ee.Initialize(project='vivid-nomad-494612-u4')

# Bangalore region
roi = ee.Geometry.Rectangle([77.5, 12.9, 77.7, 13.1])

# Load data
collection = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2') \
    .filterBounds(roi) \
    .filterDate('2021-01-01', '2021-12-31') \
    .median()

# -------- NDVI --------
ndvi = collection.normalizedDifference(['SR_B5', 'SR_B4'])

ndvi_vis = ndvi.visualize(
    min=-0.2,
    max=0.8,
    palette=['brown', 'yellow', 'green']
)

# -------- TEMPERATURE --------
lst = collection.select('ST_B10') \
    .multiply(0.00341802) \
    .add(149.0) \
    .subtract(273.15)

lst_vis = lst.visualize(
    min=20,
    max=40,
    palette=['blue', 'green', 'yellow', 'red']
)

# -------- FUNCTION TO GET IMAGE --------
def get_image(img):
    url = img.getThumbURL({
        'region': roi,
        'dimensions': 512,
        'format': 'png'
    })
    response = requests.get(url)
    return np.array(Image.open(BytesIO(response.content)))

# Fetch images
ndvi_img = get_image(ndvi_vis)
lst_img = get_image(lst_vis)

# -------- SHOW NDVI --------
plt.figure()
plt.imshow(ndvi_img)
plt.title("NDVI (Vegetation)")
plt.axis('off')
plt.show()

# -------- SHOW TEMPERATURE --------
plt.figure()
plt.imshow(lst_img)
plt.title("Temperature (°C)")
plt.axis('off')
plt.show()

# -------- UHI CALCULATION --------
ndvi_gray = np.mean(ndvi_img, axis=2)
lst_gray = np.mean(lst_img, axis=2)

ndvi_norm = ndvi_gray / 255.0
lst_norm = lst_gray / 255.0

uhi = lst_norm - ndvi_norm
uhi = (uhi - np.min(uhi)) / (np.max(uhi) - np.min(uhi))

# -------- SHOW UHI --------
plt.figure()
plt.imshow(uhi, cmap='hot')
plt.title("Urban Heat Island Map")
plt.colorbar()
plt.axis('off')
plt.show()