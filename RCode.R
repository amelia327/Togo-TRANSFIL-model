library(geodata)
library(dplyr)
library(tidyr)
library(sp)
library(ggplot2)
library(raster)
library(rasterVis)  # Visualization library for raster
library(sf)
library(tidyverse)
library(stringr)
library(plotrix)


### Get Country and regional borders ###

# Get Togo border
BF <- geodata::gadm(
  country= 'Togo',
  level = 0,
  path = tempdir()
) |>
  sf::st_as_sf()


# Get Burkina Faso border
BF <- geodata::gadm(
  country= 'Burkina Faso',
  level = 0,
  path = tempdir()
) |>
  sf::st_as_sf()

# Get the Benin border
Benin <- geodata::gadm(
  country= 'Benin',
  level = 0,
  path = tempdir()
) |>
  sf::st_as_sf()

# Get the Ghana border
Ghana <- geodata::gadm(
  country= 'Ghana',
  level = 0,
  path = tempdir()
) |>
  sf::st_as_sf()


communes_sf <- geodata::gadm(
  country= 'Togo',
  level = 3,
  path = tempdir()
) |>
sf::st_as_sf()

# Group the top four communes together
Savannahs <- subset(
  communes_sf,
  subset = NAME_2 == 'Kpendjal' | NAME_2 == 'Cinkassé' | NAME_2 == 'Tône' | NAME_2 == 'Naki-Ouest'
) |>
  sf::st_as_sf()


#### Get commune areas ####
### Cinkasse ###
C1 <- subset(
  communes_sf,
  subset = NAME_3 == 'Cinkasse'| NAME_3 == 'Gouloungoussi'| NAME_3 == 'Boade'| NAME_3 == 'Gnoaga' 
)

C2 <- subset(
  communes_sf,
  subset = NAME_3 == 'Biankouri' | NAME_3 == 'Timbou' | NAME_3 == 'Sam-Naba' | NAME_3 == 'Nadjoundi'
)

## Tone ##
T1 <- subset(
  communes_sf,
  subset=NAME_3 == 'Poissongui' | NAME_3 == 'Bidjenga' | NAME_3 == 'Kourientre'
  | NAME_3 == 'Pana' | NAME_3 == 'Dapaong' | NAME_3 == 'Natigou' | NAME_3 == 'Toaga'
)

T2 <- subset(
  communes_sf,
  subset=NAME_3 == 'Naki-Ouest'| NAME_3 == "Namare" | NAME_3 == "Nanergou"
)


T3 <- subset(
  communes_sf,
  subset=NAME_3 == 'Tami'| NAME_3 == "Lotogou/Warkambou" | NAME_3 == "Nioukpourma"
)


T4 <- subset(
  communes_sf,
  subset=NAME_3 == 'Sanfatoute'| NAME_3 == "Louanga" | NAME_3 == "Korbongou" | NAME_3 == 'Kantindi'
)

### Kpendjal Ouest ###
KO2 <- subset(
  communes_sf,
  subset=NAME_3 == 'Kpendjaga / Papri'| NAME_3 == "Tambonga" | NAME_3 == "Pogno" | NAME_3 == 'Namoundjoga'
)


KO1 <- subset(
  communes_sf,
  subset=NAME_3 == 'Naki-Est'| NAME_3 == "Ogaro" | NAME_3 == "Nayega"
)

### Kpendjal ###
K1 <- subset(
  communes_sf,
  subset=NAME_3 == 'Koundjoare'| NAME_3 == "Mandouri" | NAME_3 == "Tambigou"
)

K2 <- subset(
  communes_sf,
  subset=NAME_3 == 'Borgou'
)

### Find centers of communes without clear population centers ###
center_K2 <- st_coordinates(st_centroid(st_union(K2)))
center_KO1 <- st_coordinates(st_centroid(st_union(KO1)))
center_KO2 <- st_coordinates(st_centroid(st_union(KO2)))
center_C1 <- st_coordinates(st_centroid(st_union(C1)))
center_T3 <- st_coordinates(st_centroid(st_union(T3)))

# Create list of model locations and the lat/longs
Testing_sites <- data.frame(
  Location = c("k1 - Bagre","k2"         ,"KO1"         , "KO2"       ,"T4 - Korbongou","T1 - Dapaong","T2 - Kongo Mobo","C2 - Biankouri","C1"         , "T3"),
  Latitude = c(10.879      , center_K2[2], center_KO1[2], center_KO2[2], 10.91412       ,  10.8595     , 10.98364        , 11.01944      , center_C1[2], center_T3[2] ),
  Longitude = c(0.731      , center_K2[1], center_KO1[1], center_KO2[1], 0.31137        ,  0.2043      , 0.05877         , 0.05472       , center_C1[1], center_T3[1] )
)

# Create bounding box around our area of interest
box <- st_bbox(Savannahs)
# set size of surrounding area to include
a <- 0.1
# set box limits
box_bounds <- c( xmin = box["xmin"] - a, ymin = box["ymin"] - a,
  xmax = box["xmax"] + a, ymax = box["ymax"] + a
)

new_box <- sf::st_as_sfc(structure(box_bounds, class="bbox", crs=st_crs(communes_sf)))

# Set centers to correct format and projection
points_sf <- st_as_sf(Testing_sites, coords = c("Longitude", "Latitude"),
                      crs = st_crs(communes_sf))

# For some reason Benin took more processing to plot correctly
Benin <- st_make_valid(st_transform(Benin, st_crs(communes_sf)))


#### Plotting! ####
plot(st_geometry(new_box), col = NA,)

# plot country borders
plot(sf::st_geometry(st_crop(Benin, new_box)), add = TRUE, col = 'white')
plot(sf::st_geometry(st_crop(Ghana, new_box)), add = TRUE, col = 'white')
plot(sf::st_geometry(st_crop(BF, new_box)), add = TRUE, col = 'white')

# Plot communes!
# Cinkasse
plot(sf::st_geometry(C1), add = TRUE, col = '#E2BD67')
plot(sf::st_geometry(C2), add = TRUE, col = '#FFEDC3')

# Tone
plot(sf::st_geometry(T1), add = TRUE, col = '#CD7F32')
plot(sf::st_geometry(T2), add = TRUE, col = '#E28C67')
plot(sf::st_geometry(T3), add = TRUE, col = '#FFB99B')
plot(sf::st_geometry(T4), add = TRUE, col = '#BE643D')

# Kpendjal Ouest
plot(sf::st_geometry(KO2), add = TRUE, col = '#4682B4')
plot(sf::st_geometry(KO1), add = TRUE, col = '#AAB3D6')

# Kpendjal
plot(sf::st_geometry(K1), add = TRUE, col = '#469A78')
plot(sf::st_geometry(K2), add = TRUE, col = '#A4D7C2')

# Plot assumed Co-ordinates
plot(st_geometry(points_sf), add = TRUE, pch = 21, col = "black",
     bg = "red", cex = 2)

# Add labels
coords <- st_coordinates(points_sf)
text(x = coords[,1], y = coords[,2],
                    labels = points_sf$Location,
                    pos = 3, cex = 2, col = "black", font = 2)

