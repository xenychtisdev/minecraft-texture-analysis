# Minecraft Texture Analyzer
---------------------------------------------------------------------------
A Python tool for analyzing Minecraft block textures and generating structured color data.  

This script processes block texture images and outputs CSV datasets containing:
  * Average RGBA values
  * HSV color values
  * Block family classification
  * Variant grouping (top, side, slab, etc.)
  * Separation into greyscale vs colored blocks
---------------------------------------------------------------------------
📦 Features
  * Accurate average color extraction (ignores transparency)
  * HSV conversion for perceptual color analysis
  * Heuristic greyscale detection using:
    - Saturation thresholds
    - Pixel deviation analysis
  * Automatic block family classification
  * Variant merging (e.g., top/side → single block entry)
  * Smart filtering of non-buildable or irrelevant textures
---------------------------------------------------------------------------
📁 Output Files

The script generates three CSV files:
* blocks_full.csv → All processed blocks
* blocks_greyscale.csv → Greyscale-like blocks
* blocks_color.csv → Colored blocks

Each file contains:  
`BaseBlock, Variants, Family, R, G, B, A, H, S, V`
  
---------------------------------------------------------------------------
⚙️ Requirements  

Install dependencies:  

`pip install pillow numpy`
  
---------------------------------------------------------------------------
🚀 Usage
  1. Place your Minecraft block textures in a folder:  
    `block/`
  2. Run the script:  
    `python script.py`
  3. CSV files will be generated in the project directory.
---------------------------------------------------------------------------
📂 Project Structure  
```
project/
├── script.py
├── block/              # input textures
├── blocks_full.csv  
├── blocks_greyscale.csv
├── blocks_color.csv
```
---------------------------------------------------------------------------
⚠️ Notes on Minecraft Assets  

Minecraft textures are not included in this repository.

To use this tool:
  * Provide your own textures from a local Minecraft installation or resource pack.

Minecraft is developed by Mojang Studios. This project is not affiliated with or endorsed by Mojang.

---------------------------------------------------------------------------
🧠 How It Works
  * Ignores transparent pixels when computing averages
  * Filters out non-relevant textures using pattern matching
  * Converts RGB → HSV using Python’s colorsys
  * Detects greyscale blocks based on:
    - Low saturation
    - Low perceptual color deviation
    - Outlier pixel filtering
---------------------------------------------------------------------------
🧮 Color Mathematics  

This project uses several standard color-processing formulas:
  * Average Color
    - Mean RGB values are computed across all visible pixels.
  * HSV Conversion
    - RGB values are converted to HSV using standard color space transformations:
      - Value = max(R, G, B)
      - Saturation = chroma / value
      - Hue determined by dominant channel
  * Luminance Approximation  
`L = 0.299R + 0.587G + 0.114B`
  * Perceptual Deviation  
`D = √((R−L)² + (G−L)² + (B−L)²)`
    * Used to detect whether a texture is effectively greyscale.
  * Outlier Detection
    - A texture is rejected as greyscale if too many pixels exceed a deviation threshold.
---------------------------------------------------------------------------
💡 Potential Uses
  * Palette generation for Minecraft builds
  * Texture pack analysis
  * Data visualization projects
  * Game design / procedural generation
  * Machine learning datasets
---------------------------------------------------------------------------
🔮 Future Improvements  

Planned enhancements and ideas for expanding this project:  

📊 Data & Output
  * Include excluded textures (filtered by ignore rules) in a separate CSV
  * Add a continuous color spectrum index to the colored dataset for easier sorting and visualization
  * Introduce a warm vs cool classification

🎨 Color Analysis
  * Improve handling of semi-transparent pixels (e.g., weighted alpha blending instead of exclusion)
  * Add complementary color detection for each block (useful for palette generation)
  * Explore alternative color spaces:
    * CIELAB (perceptual uniformity)
    * HSL (more intuitive lightness handling)

🧠 Classification Improvements
  * Refactor and modularize:
    * Ignore patterns
    * Whitelists / blacklists
  * Replace rule-based classification with:
    * Config-driven system (JSON/YAML)
    * Or lightweight ML clustering for block grouping

🌐 Visualization & Tools
  * Build a web-based palette explorer
  * Add:
    * Interactive color sorting
    * Search by block name or family
    * Visual texture previews
  * Generate palette recommendations (e.g., complementary or harmonious block sets)

⚡ Performance
  * Optimize pixel processing using vectorized NumPy operations
  * Add batch processing for large texture packs
---------------------------------------------------------------------------
📜 License

MIT License

---------------------------------------------------------------------------
🙌 Contributions

  Feel free to fork, improve classification logic, or expand dataset features.
