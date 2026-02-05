import pandas as pd
from fuzzywuzzy import process, fuzz

# ------------------------------------------------------------------
# 1. Load the workbook
# ------------------------------------------------------------------
file_name = "SSRB_fiber_doc 1-28.xlsx"
df = pd.read_excel(file_name, dtype=str)          # keep everything as strings

source_col = "panel/port"
target_col = "remote panel/port"

# ------------------------------------------------------------------
# 2. Build a dictionary of known good mappings (rows where both sides exist)
# ------------------------------------------------------------------
known = df.dropna(subset=[source_col, target_col])
port_map = dict(zip(known[source_col].str.strip(),
                   known[target_col].str.strip()))

print(f"✅ Learned {len(port_map)} exact mappings.")

# ------------------------------------------------------------------
# 3. Prepare a list of *all* source identifiers seen so far (for fuzzy lookup)
# ------------------------------------------------------------------
seen_sources = list(port_map.keys())

# ------------------------------------------------------------------
# 4. Autofill + typo‑check logic
# ------------------------------------------------------------------
THRESHOLD = 85          # fuzzy‑match score above which we treat it as a typo

def autofill(row):
    # keep already‑filled remote ports
    if pd.notna(row[target_col]):
        return row[target_col]

    src = str(row[source_col]).strip()
    if not src:
        return row[target_col]

    # 4a. Exact match
    if src in port_map:
        return port_map[src]

    # 4b. Fuzzy match against previously‑seen sources
    best_match, score = process.extractOne(src, seen_sources, scorer=fuzz.ratio)
    if best_match and score >= THRESHOLD:
        # treat it as a typo and use the mapping of the best match
        corrected = best_match
        print(f"🔎 Possible typo: '{src}' → '{corrected}' (score {score})")
        return port_map.get(corrected, row[target_col])

    # 4c. No match – leave blank
    return row[target_col]

df[target_col] = df.apply(autofill, axis=1)

# ------------------------------------------------------------------
# 5. Save the updated workbook
# ------------------------------------------------------------------
output_name = "Fiber_Doc_Master_Updated.xlsx"
df.to_excel(output_name, index=False)
print(f"🚀 Done. Saved to {output_name}")