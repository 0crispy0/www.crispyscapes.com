"""
build-gallery.py -- CrispyScapes gallery manifest generator
------------------------------------------------------------
Scans images/nsw, vic, tas, nz, europe, other subfolders.
Uses images/favourites as a signal (duplicate files = favourite).
Auto-generates titles from filenames.
Writes gallery-manifest.js.
Also stamps index.html and prints.html with ?v=TIMESTAMP on gallery-manifest.js for CDN cache-busting.
Skips byte-identical duplicate photos and applies TITLE_OVERRIDES (see below).

Run manually:  python build-gallery.py
Auto-runs via git pre-commit hook on every commit.
"""

import os, json, re, hashlib
from datetime import datetime

# -- Config -------------------------------------------------------------------
REGIONS     = ['nsw', 'vic', 'tas', 'nz', 'europe', 'other']
IMG_DIR     = 'images'
FAV_DIR     = os.path.join(IMG_DIR, 'favourites')
OUTPUT_FILE = 'gallery-manifest.js'
PAGES_USING_MANIFEST = ['index.html', 'prints.html']
EXTENSIONS  = {'.webp', '.jpg', '.jpeg', '.png'}

# Words to always uppercase in auto-generated titles
ACRONYMS = {'tnt', 'knp', 'nsw', 'nz', 'np', 'ii', 'iii', 'iv', 'vi'}

# Words kept lowercase unless they start the title
SMALL_WORDS = {'of', 'the', 'and', 'at', 'in', 'on'}

# Titles that can't be derived from the filename (spelling, apostrophes, accents).
# Key = filename without extension. Add a line here to rename any photo.
TITLE_OVERRIDES = {
    'lusanna':       'Lausanne',
    'wegen':         'Wengen',
    'quirang':       'Quiraing',
    'old-man-storr': 'Old Man of Storr',
    'jokulsarlon':   'Jökulsárlón',
    'seamans-hut':   "Seaman's Hut",
    'craigs-hut':    "Craig's Hut",
    'lots-wife':     "Lot's Wife",
    'lots-wife-2':   "Lot's Wife 2",
    'roys-peak':     "Roy's Peak",
    'roys-peak-wanaka': "Roy's Peak Wanaka",
    'sefton-biv':    'Sefton Bivouac',
    'sefton-bivvy':  'Sefton Bivouac',
    'sefton-bivvy-2': 'Sefton Bivouac 2',
}

# When two files are byte-for-byte the same photo, only one is shown.
# The favourite wins, then any name listed here, then the first alphabetically.
PREFER_WHEN_DUPLICATE = {'wetterhorn-creek'}

# -- Title generator ----------------------------------------------------------
def title_from_filename(filename):
    stem = os.path.splitext(filename)[0].lower()
    if stem in TITLE_OVERRIDES:
        return TITLE_OVERRIDES[stem]
    words = []
    for i, word in enumerate(stem.replace('-', ' ').split()):
        if word in ACRONYMS:
            words.append(word.upper())
        elif i > 0 and word in SMALL_WORDS:
            words.append(word)
        else:
            words.append(word.capitalize())
    return ' '.join(words)

def file_hash(path):
    with open(path, 'rb') as fh:
        return hashlib.md5(fh.read()).hexdigest()

# Image sizes let the browser reserve space before a photo loads (no page jumping).
# Needs Pillow (pip install pillow). Without it, sizes are reused from the last manifest.
try:
    from PIL import Image
except ImportError:
    Image = None

previous_sizes = {}
if os.path.isfile(OUTPUT_FILE):
    try:
        with open(OUTPUT_FILE, encoding='utf-8') as fh:
            old = fh.read()
        old = old[old.index('['):old.rindex(']') + 1]
        for item in json.loads(old):
            if 'w' in item and 'h' in item:
                previous_sizes[item['src']] = (item['w'], item['h'])
    except (ValueError, KeyError):
        pass

def image_size(path, src):
    if Image is not None:
        try:
            with Image.open(path) as im:
                return im.size
        except Exception:
            pass
    return previous_sizes.get(src)

# -- Scan ---------------------------------------------------------------------
favourites = set()
if os.path.isdir(FAV_DIR):
    for f in os.listdir(FAV_DIR):
        if os.path.splitext(f)[1].lower() in EXTENSIONS:
            favourites.add(f.lower())

gallery = []
seen = {}          # content hash -> index in gallery
duplicates = []    # (skipped file, kept file)
for region in REGIONS:
    folder = os.path.join(IMG_DIR, region)
    if not os.path.isdir(folder):
        continue
    files = sorted(
        f for f in os.listdir(folder)
        if os.path.splitext(f)[1].lower() in EXTENSIONS
    )
    for fname in files:
        categories = [region]
        if fname.lower() in favourites:
            categories.append('favourites')
        src = IMG_DIR + '/' + region + '/' + fname
        entry = {
            'src':        src,
            'categories': categories,
            'title':      title_from_filename(fname),
        }
        size = image_size(os.path.join(folder, fname), src)
        if size:
            entry['w'], entry['h'] = size

        digest = file_hash(os.path.join(folder, fname))
        if digest in seen:
            kept = gallery[seen[digest]]
            stem = os.path.splitext(fname)[0].lower()
            kept_is_fav = 'favourites' in kept['categories']
            new_is_fav  = 'favourites' in categories
            if (new_is_fav and not kept_is_fav) or (stem in PREFER_WHEN_DUPLICATE and not kept_is_fav):
                duplicates.append((kept['src'], src))
                gallery[seen[digest]] = entry
            else:
                duplicates.append((src, kept['src']))
            continue
        seen[digest] = len(gallery)
        gallery.append(entry)

# -- Write manifest -----------------------------------------------------------
with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
    f.write('// Auto-generated by build-gallery.py -- do not edit manually\n')
    f.write('var GALLERY_DATA = ')
    json.dump(gallery, f, indent=2, ensure_ascii=False)
    f.write(';\n')

fav_count = sum(1 for g in gallery if 'favourites' in g['categories'])
print('gallery-manifest.js written -- ' + str(len(gallery)) + ' images across ' + str(len(REGIONS)) + ' regions')
print('  Favourites tagged: ' + str(fav_count))
if duplicates:
    print('  Identical photos skipped (same file under two names):')
    for skipped, kept in duplicates:
        print('    ' + skipped + '  ==  ' + kept)

# -- Cache-bust the pages that load the manifest ------------------------------
stamp = datetime.now().strftime('%Y%m%d%H%M%S')
for page in PAGES_USING_MANIFEST:
    if not os.path.isfile(page):
        continue
    with open(page, 'r', encoding='utf-8', newline='') as f:
        html = f.read()
    updated = re.sub(
        r'gallery-manifest\.js(\?v=[^"\']*)?',
        'gallery-manifest.js?v=' + stamp,
        html
    )
    if updated != html:
        with open(page, 'w', encoding='utf-8', newline='') as f:
            f.write(updated)
        print('  ' + page + ' cache-busted: gallery-manifest.js?v=' + stamp)
    else:
        print('  ' + page + ': no gallery-manifest.js reference found to update')
