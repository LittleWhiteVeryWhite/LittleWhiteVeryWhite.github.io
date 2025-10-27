import os
from datetime import datetime, timedelta
from urllib.parse import quote

# ========= CONFIG: Paths =========
PHOTOS_ROOT = r"C:\Users\mzq\OneDrive\Desktop\Personal_Website\LittleWhiteVeryWhite.github.io\assets\images\photos"

# ========= CONFIG: Behavior =========
START_DATE = "2059-09-12"     # base publish date seed
TZ_SUFFIX = " +0800"
SELECT_FIRST_N = 5            # mark first N images per folder as selected

# Order controls how groups appear on your page that sorts by date|reverse.
# Put your folders here EXACTLY as they are named in PHOTOS_ROOT.
# Any folders not listed will be appended (in alpha order) after these.
FOLDER_ORDER = [
    "Montreal",
    "Gaspe & Perce",
    "Quebec City",
    "Parc Omega",
    "Mont Tremblant",
    "New Brunswick & Nova Scotia",
    "Ontario",
    "Alberta",
    "Yellowknife",
    "Vancouver",
    "Via Rail-the Canadian",
    "Hongkong & Macao",
    "Inner Mongolia (China)",
    "Eastern China",    
    "Southern China",
    "Southwest China",    
    "Northern China",
    "Japan",
    "Firework",
    "Looking from the Plane",
    "Plants",
    "Portraits and etc",
    "Animals",
]

# ========= Helpers =========
def iter_dates(start_date_str: str, n: int, offset_days: int):
    """Generate n dates with a large per-folder offset to enforce folder order."""
    base = datetime.strptime(start_date_str, "%Y-%m-%d") + timedelta(days=offset_days)
    for i in range(n):
        yield (base + timedelta(days=i)).strftime("%Y-%m-%d 00:01:00") + TZ_SUFFIX

def ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)

def list_images(folder_path: str):
    return sorted([f for f in os.listdir(folder_path)
                   if f.lower().endswith((".jpg", ".jpeg", ".png"))])

# ========= Compute effective folder order =========
all_folders = [d for d in os.listdir(PHOTOS_ROOT)
               if os.path.isdir(os.path.join(PHOTOS_ROOT, d))]

# Keep only existing from FOLDER_ORDER (preserve order),
# then append any remaining folders alphabetically.
ordered_existing = [d for d in FOLDER_ORDER if d in all_folders]
remaining = sorted([d for d in all_folders if d not in set(ordered_existing)])
effective_order = ordered_existing + remaining

# We’ll give each folder a big date block so sorting by date|reverse
# shows them in the same order as effective_order.
BLOCK_DAYS = 100000
num_groups = len(effective_order)

# ========= Generate =========
total_written = 0
for group_index, folder_name in enumerate(effective_order):
    photo_folder = os.path.join(PHOTOS_ROOT, folder_name)
    if not os.path.isdir(photo_folder):
        print(f"Skip (not a directory): {photo_folder}")
        continue

    # Output directory: a sibling folder named exactly like the photo folder
    output_dir = folder_name
    ensure_dir(output_dir)

    images = list_images(photo_folder)
    if not images:
        print(f"No images in: {photo_folder}")
        continue

    # Folder order → date offset (earlier in list gets a larger offset so it appears first after reverse sort)
    offset = (num_groups - 1 - group_index) * BLOCK_DAYS

    # URL bits
    base_name = os.path.basename(photo_folder)       # group label
    base_name_enc = quote(base_name, safe="")        # URL-encode folder for href/src
    group_name = base_name.capitalize()

    # Generate per-image
    for idx, (img, date_str) in enumerate(zip(images, iter_dates(START_DATE, len(images), offset)), start=1):
        img_enc = quote(img, safe="")
        rel_path = f"/assets/images/photos/{base_name_enc}/{img_enc}"

        # First N get selected: true
        selected_flag = "true" if idx <= SELECT_FIRST_N else "false"

        # MD filename (don’t overwrite if exists)
        md_filename = os.path.join(output_dir, f"{base_name}{idx}.md")
        if os.path.exists(md_filename):
            print(f"Skip (exists): {md_filename}")
            continue

        md = f"""---
show: true
width: 3
date: {date_str}
group: {group_name}
title: {base_name} {idx}
selected: {selected_flag}
info: "Location | Date | Camera"
---
<div>
  <a href="{{{{ '{rel_path}' | relative_url }}}}" target="_blank">
    <img
      class="lazy w-100"
      loading="lazy"
      decoding="async"
      data-src="{{{{ '{rel_path}' | relative_url }}}}"
      src="{{{{ '/assets/images/empty_300x200.png' | relative_url }}}}">
  </a>
</div>
"""
        with open(md_filename, "w", encoding="utf-8") as f:
            f.write(md)
        total_written += 1
        print(f"Wrote: {md_filename}")

print(f"\nDone. Wrote {total_written} new files across {len(effective_order)} folders.")
