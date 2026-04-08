import csv
import json
import os

data = []
counter = 1

with open('parsed_listado.csv', encoding='utf-16le', errors='replace') as f:
    r = csv.reader(f)
    for i, row in enumerate(r):
        if i < 5: # Skip headers and title
            continue
        if len(row) > 1 and row[1].strip():
            # Get values safely
            codigo = row[1].strip()
            descripcion = row[2].strip() if len(row) > 2 else ""
            clasificacion = row[3].strip() if len(row) > 3 else ""
            ubicacion = row[7].strip() if len(row) > 7 else ""
            vencimiento = row[9].strip() if len(row) > 9 else "-"
            # Some rows might not have 13 columns if they are empty
            estado = row[13].strip() if len(row) > 13 and row[13].strip() else "Sin Estado"
            
            # Format fix for vencimiento if it's "31/07/2027" we want "2027-07-31" or we can just leave it as is if the JS code parses it, or just keep string format. 
            # The JS code does: new Date(item.vencimiento). In JS, new Date("31/07/2027") is invalid (MM/DD/YYYY expected). So let's convert DD/MM/YYYY to YYYY-MM-DD.
            if vencimiento and '/' in vencimiento:
                parts = vencimiento.split('/')
                if len(parts) == 3:
                    vencimiento = f"{parts[2][:4]}-{parts[1]}-{parts[0]}"
            elif not vencimiento:
                vencimiento = "-"

            data.append({
                "id": counter,
                "codigo": codigo,
                "descripcion": descripcion,
                "clasificacion": clasificacion,
                "estado": estado,
                "vencimiento": vencimiento,
                "ubicacion": ubicacion
            })
            counter += 1

output_path = os.path.join('dashboard-web', 'src', 'app', 'data.json')
with open(output_path, 'w', encoding='utf-8') as out:
    json.dump(data, out, ensure_ascii=False, indent=2)

print(f"Extracted {len(data)} items.")
