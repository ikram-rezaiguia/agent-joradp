import pdfplumber

with pdfplumber.open('data/raw/fr/F2026050.pdf') as pdf:
    for i in range(min(3, len(pdf.pages))):
        page = pdf.pages[i]
        width = page.width
        height = page.height
        top = height * 0.06
        bottom = height * 0.96

        left = page.within_bbox((0, top, width/2, bottom)).extract_text() or ""
        right = page.within_bbox((width/2, top, width, bottom)).extract_text() or ""

        print(f"########## PAGE INDEX {i} ##########")
        print("=== COLONNE GAUCHE ===")
        print(left[:500])
        print()
        print("=== COLONNE DROITE ===")
        print(right[:500])
        print()