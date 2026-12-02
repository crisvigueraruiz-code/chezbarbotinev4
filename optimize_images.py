import os
import pathlib

# Directorio del proyecto
project_dir = r"C:\Users\User\AppData\Local\Claude-3p\local-agent-mode-sessions\117f42d7\00000000\a08ad278\outputs\chezbarbotine"

# Extensiones de imagen a procesar
image_extensions = [".jpg", ".jpeg", ".png", ".webp", ".gif"]

print(f"Directorio del proyecto: {project_dir}")
print("Extensiones a procesar:", image_extensions)

optimized_count = 0
total_before = 0
total_after = 0

# Buscar en carpetas comunes
search_dirs = [
    os.path.join(project_dir, "public"),
    os.path.join(project_dir, "src"),
]

for search_dir in search_dirs:
    if not os.path.exists(search_dir):
        print(f"Directorio {search_dir} no existe, saltando...")
        continue

    print(f"\nProcesando directorio: {search_dir}")

    for root, dirs, files in os.walk(search_dir):
        for filename in files:
            # Verificar extensión
            ext = pathlib.Path(filename).suffix.lower()
            if ext not in image_extensions:
                continue

            filepath = os.path.join(root, filename)
            relative_path = os.path.relpath(filepath, project_dir)

            try:
                # Obtener tamaño original
                original_size = os.path.getsize(filepath)
                total_before += original_size

                # Optimizar con sharp (procesar inline y reemplazar)
                with open(filepath, "rb") as f:
                    data = f.read()

                # Determinar formato y optimizar
                if ext in [".jpg", ".jpeg"]:
                    # Optimizar JPEG al 80% calidad
                    optimized_data = sharp(data).jpeg({quality: 80, progressive: true}).toBuffer()
                elif ext == ".png":
                    # Optimizar PNG
                    optimized_data = sharp(data).png({compressionLevel: 9}).toBuffer()
                elif ext == ".webp":
                    # Optimizar WebP
                    optimized_data = sharp(data).webp({quality: 80}).toBuffer()
                else:
                    continue

                # Escribir archivo optimizado
                with open(filepath, "wb") as f:
                    f.write(optimized_data)

                # Obtener tamaño nuevo
                new_size = os.path.getsize(filepath)
                total_after += new_size

                reduction = ((original_size - new_size) / original_size) * 100
                print(f"  ✅ {relative_path}: {original_size/1024:.1f}KB → {new_size/1024:.1f}KB ({reduction:.1f}% reducido)")

                optimized_count += 1

            except Exception as e:
                print(f"  ❌ Error procesando {filename}: {e}")

print(f"\n{'='*60}")
print(f"Resumen de optimización:")
print(f"  Imágenes optimizadas: {optimized_count}")
print(f"  Peso total antes: {total_before/1024/1024:.2f} MB")
print(f"  Peso total después: {total_after/1024/1024:.2f} MB")
print(f"Ahorro total: {(total_before - total_after)/1024/1024:.2f} MB")
print(f"  Porcentaje de ahorro: {(100 * (total_before - total_after) / total_before):.1f}%")
print(f"\n¡Objetivo! Peso total < 2MB: {'SÍ' if total_after/1024/1024 < 2 else 'Revisar imágenes'}")