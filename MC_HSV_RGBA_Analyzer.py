"""
Developer: Xenychtis/XenychtisDev
Date: 2026 Mar 16


Color Processing Notes & Equations

1. Average RGB (ignoring fully transparent pixels):
   R_avg = (1/N) * Σ R_i
   G_avg = (1/N) * Σ G_i
   B_avg = (1/N) * Σ B_i

2. Average Alpha (all pixels):
   A_avg = (1/N) * Σ A_i

3. RGB → HSV conversion (normalized RGB in [0,1]):

   V = max(R, G, B)
   S = 0                    if V = 0
       (V - min(R,G,B)) / V otherwise

   H depends on which channel is max:
     if V = R: H = 60 * ((G - B) / Δ mod 6)
     if V = G: H = 60 * ((B - R) / Δ + 2)
     if V = B: H = 60 * ((R - G) / Δ + 4)

   where Δ = V - min(R,G,B)

4. Luminance (perceptual brightness approximation):
   L = 0.299R + 0.587G + 0.114B

5. Perceptual Color Deviation:
   D = sqrt((R - L)^2 + (G - L)^2 + (B - L)^2)

   Used to detect how far a pixel deviates from grayscale.

6. Outlier Fraction:
   fraction = (# pixels where D > threshold) / total_pixels

   Used to reject textures with strong color outliers.
"""

import os
import csv
from PIL import Image
import colorsys
import numpy as np

# ----------------- Configuration -----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEXTURE_FOLDER = os.path.join(BASE_DIR, "block")  # folder with block textures

OUTPUT_ALL = "blocks_full.csv"
OUTPUT_GREY = "blocks_greyscale.csv"
OUTPUT_COLOR = "blocks_color.csv"

# textures to ignore (non-buildable)
IGNORE_PATTERNS = [
    "destroy_stage","fire","soul_fire","torch","lantern","rail","redstone",
    "repeater","comparator","kelp","seagrass","vine","lily","flower","sapling",
    "wheat","carrots","potatoes","beetroots","nether_wart","cocoa","sweet_berry",
    "stalk","cave_vines","dripleaf","grass","fern","frosted","singleleaf",
    "daisy","rod_on","shulker","ghast","eyeblossom","candle","suspicious",
    "cluster","egg","budding","command_block","bedrock","dandelion","orchid",
    "stem","blossom","tripwire","stage","sculk_","brewing","spawner","vault",
    "test","bell","bud","azure","pink_petals","litter","ladder","poppy",
    "cauldron","hopper","bush","debug","debug2","peony","rod","anvil","pane",
    "jigsaw","structure","detector","small_leaves","large_leaves","carpet",
    "warped_roots","hanging_roots","crimson_roots","dripstone"
]

# Exceptions to the ignore list
IGNORE_EXCEPTIONS = [
    "nether_wart_block","coral_block","jack_o_lantern","sea_lantern","redstone_ore",
    "redstone_block","redstone_lamp","kelp_block","azalea_leaves","dripstone_block",
    "grass_block","crimson_stem","warped_stem","mushroom_stem","sculk_catalyst"
]

# extra blacklist for false-positive blocks in greyscale list
GREYSCALE_BLACKLIST_EXTRA = [
    "muddy_mangrove_roots","cherry_log","stripped_birch_log","mossy_stone_bricks",
    "mycelium","crafter","sculk","sea_lantern","grass_block"
]

# extra whitelist for false-negative blocks in greyscale list
GREYSCALE_WHITELIST_EXTRA = ["black_concrete","birch_log"]

# functional block list
FUNCTIONAL_BLOCK_LIST = [
    "lodestone","furnace","dispenser","dropper","stonecutter","smoker","observer",
    "piston","table","lectern","loom","composter","barrel","frame","jukebox",
    "note_block","loom","respawn","target","beacon","crafter"
]

# semi-transparent alpha filter exceptions
ALPHA_ALLOW = ["glass","ice"]

# saturation threshold to exclude obviously colored blocks
SATURATION_THRESHOLD = 0.2

# outlier pixel detection threshold
OUTLIER_PIXEL_DEV = 50
OUTLIER_FRACTION = 0.05

# ----------------- Helper Functions -----------------
def ignore_texture(name):
    return any(pat in name for pat in IGNORE_PATTERNS) and not any(exc in name for exc in IGNORE_EXCEPTIONS)

def detect_variant(name):
    if name.endswith("_top"): return "top"
    if name.endswith("_bottom"): return "bottom"
    if name.endswith("_side"): return "side"
    if name.endswith("_inner"): return "inner"
    if name.endswith("_outer"): return "outer"
    if name.endswith("_stairs"): return "stairs"
    if name.endswith("_slab"): return "slab"
    if name.endswith("_wall"): return "wall"
    return "base"

def base_block(name):
    suffixes = ["_top","_bottom","_side","_inner","_outer","_stairs","_slab","_wall"]
    base = name
    for s in suffixes:
        if base.endswith(s):
            base = base.replace(s,"")
    return base

def family(name):
    if "ore" in name or "raw" in name: return "ore"
    if "deepslate" in name: return "deepslate"
    if "blackstone" in name: return "blackstone"
    if "quartz" in name: return "quartz"
    if "basalt" in name: return "basalt"
    if "andesite" in name: return "andesite"
    if "tuff" in name: return "tuff"
    if "sandstone" in name: return "sandstone"
    if any(x in name for x in FUNCTIONAL_BLOCK_LIST): return "functional_blocks"
    if "stone" in name or "granite" in name or "diorite" in name or "andesite" in name or "calcite" in name: return "stone"
    if "iron" in name: return "iron"
    if "ice" in name: return "ice"
    if "bamboo" in name: return "bamboo"
    if "bee" in name or "honey" in name: return "bee_blocks"
    if "dirt" in name or "grass" in name or "farm" in name or "path" in name or "podzol" in name or "mycelium" in name: return "dirt"
    if "mud" in name: return "mud"
    if "moss" in name: return "moss"
    if "prismarine" in name: return "prismarine"
    if "nether" in name or "soul_" in name or "crimson" in name or "warped" in name: return "nether"
    if "shroom" in name: return "mushroom_blocks"
    if "sculk" in name: return "sculk"
    if "purpur" in name: return "purpur"
    if "concrete" in name: return "concrete"
    if "resin" in name: return "resin"
    if "glass" in name: return "glass"
    if "terracotta" in name: return "terracotta"
    if "copper" in name: return "copper"
    if "wool" in name: return "wool"
    if "snow" in name: return "snow"
    if "coral" in name: return "coral"
    if "froglight" in name: return "froglight"
    if "planks" in name or "log" in name or "wood" in name: return "wood"
    if "sand" in name or "gravel" in name: return "falling_blocks"
    if "flow" in name or "still" in name: return "liquid"
    if "door" in name or "shelf" in name: return "wooden_items"
    if "plant" in name or "pumpkin" in name or "melon" in name or "hay_block" in name or "azalea" in name or "chorus" in name: return "plants"
    if "gold" in name or "diamond" in name or "iron" in name or "emerald" in name or "lapis" in name or "emerald" in name or "amethyst" in name or "coal" in name: return "precious_blocks"
    return "other"

def perceptual_deviation(pixels):
    rgb = np.array([[p[0],p[1],p[2]] for p in pixels if p[3]>0])
    if len(rgb) == 0:
        return 999
    L = 0.299*rgb[:,0] + 0.587*rgb[:,1] + 0.114*rgb[:,2]
    dev = np.sqrt((rgb[:,0]-L)**2 + (rgb[:,1]-L)**2 + (rgb[:,2]-L)**2)
    return np.mean(dev)

def is_greyscale(name, r, g, b, pixels, variant):
    # Exclude any blocks in the greyscale's blacklist
    if any(x in name for x in GREYSCALE_BLACKLIST_EXTRA):
        return False
        
    # Include any blocks in the greyscale's whitelist
    if any(x in name for x in GREYSCALE_WHITELIST_EXTRA):
        return True
    
    # Only consider log sides for logs, except for pale oak
    if "log" in name and variant != "side" and "pale" not in name:
        return False

    # Average HSV saturation
    h,s,v = colorsys.rgb_to_hsv(r/255,g/255,b/255)
    if s > SATURATION_THRESHOLD:
        return False

    # Outlier pixels check
    rgb_array = np.array([[p[0],p[1],p[2]] for p in pixels if p[3]>0])
    L = 0.299*rgb_array[:,0] + 0.587*rgb_array[:,1] + 0.114*rgb_array[:,2]
    deviation_pixels = np.sqrt((rgb_array[:,0]-L)**2 + (rgb_array[:,1]-L)**2 + (rgb_array[:,2]-L)**2)
    outlier_fraction = np.sum(deviation_pixels > OUTLIER_PIXEL_DEV) / len(deviation_pixels)
    if outlier_fraction > OUTLIER_FRACTION:
        return False

    return True

# ----------------- Main Processing -----------------
rows_all = []
rows_grey = []
rows_color = []

for file in os.listdir(TEXTURE_FOLDER):
    if not file.endswith(".png"):
        continue
    name = file.replace(".png","")
    if ignore_texture(name):
        continue

    path = os.path.join(TEXTURE_FOLDER,file)
    img = Image.open(path).convert("RGBA")
    pixels = list(img.get_flattened_data())
    visible = [p for p in pixels if p[3]>0]
    if not visible:
        continue

    # Semi-transparent filter
    transparent_ratio = sum(p[3]<255 for p in pixels) / len(pixels)
    if transparent_ratio > 0.1 and not any(x in name for x in ALPHA_ALLOW):
        continue

    # Average RGB ignoring alpha
    r = int(sum(p[0] for p in visible)/len(visible))
    g = int(sum(p[1] for p in visible)/len(visible))
    b = int(sum(p[2] for p in visible)/len(visible))
    a = int(sum(p[3] for p in pixels)/len(pixels))

    # HSV
    h,s,v = colorsys.rgb_to_hsv(r/255,g/255,b/255)
    h = round(h*360,2)
    s = round(s,3)
    v = round(v,3)

    var = detect_variant(name)
    base = base_block(name)
    fam = family(name)

    row = [name, base, var, fam, r, g, b, a, h, s, v]
    rows_all.append(row)

    if is_greyscale(name, r, g, b, pixels, var):
        rows_grey.append(row)
    else:
        rows_color.append(row)

# ----------------- Merge Variants -----------------
def merge_variants(rows):
    merged = {}
    for r in rows:
        base = r[1]
        var = r[2]
        fam = r[3]
        rgb_a = r[4:8]
        h_s_v = r[8:11]
        if base not in merged:
            merged[base] = {
                "variants": [var],
                "family": fam,
                "r": rgb_a[0],
                "g": rgb_a[1],
                "b": rgb_a[2],
                "a": rgb_a[3],
                "h": h_s_v[0],
                "s": h_s_v[1],
                "v": h_s_v[2]
            }
        else:
            if var not in merged[base]["variants"]:
                merged[base]["variants"].append(var)
    # convert to list
    out = []
    for base,vals in merged.items():
        out.append([
            base,
            "|".join(vals["variants"]),
            vals["family"],
            vals["r"],vals["g"],vals["b"],vals["a"],
            vals["h"],vals["s"],vals["v"]
        ])
    out.sort(key=lambda x:x[9], reverse=True)
    return out

rows_all_merged = merge_variants(rows_all)
rows_grey_merged = merge_variants(rows_grey)
rows_color_merged = merge_variants(rows_color)

# ----------------- Write CSVs -----------------
header = ["BaseBlock","Variants","Family","R","G","B","A","H","S","V"]

def write_file(path, data):
    with open(path,"w",newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(data)

write_file(OUTPUT_ALL, rows_all_merged)
write_file(OUTPUT_GREY, rows_grey_merged)
write_file(OUTPUT_COLOR, rows_color_merged)

print("Done! Generated:")
print(OUTPUT_ALL)
print(OUTPUT_GREY)
print(OUTPUT_COLOR)