#!/usr/bin/env python3
"""
Parser para convertir CSV exportado de GoogleLM a formato compatible con Anki.

Funcionalidades:
1. Reemplazar expresiones matemáticas:
   - $...$ por \(...\)
   - $$...$$ por \[...\]
2. Cambiar separadores: reemplazar la primera coma que no sea parte del texto
   (no seguida de espacio) por punto y coma (;)
3. Manejar casos especiales y reportar líneas problemáticas

Uso:
    python convert.py <archivo_csv> [archivo_salida]
    python -m convert <archivo_csv> [archivo_salida]

Ejemplos:
    python convert.py flashcards.csv
    python convert.py flashcards.csv anki_flashcards.csv
    python -m convert flashcards.csv
"""

import re
import sys
import os

def replace_math_expressions(line):
    """
    Reemplaza expresiones matemáticas en formato LaTeX inline y display.

    Args:
        line (str): Línea de texto con expresiones matemáticas

    Returns:
        str: Línea con expresiones convertidas
    """
    # Contador para llevar el estado de los delimitadores
    result = []
    i = 0
    n = len(line)

    while i < n:
        # Verificar si encontramos un delimitador de matemáticas
        if i + 1 < n and line[i:i+2] == '$$':
            # Es un delimitador display ($$)
            # Buscar el cierre correspondiente
            close_pos = line.find('$$', i + 2)
            if close_pos != -1:
                # Reemplazar apertura por \[
                result.append('\\[')
                i += 2
                # Copiar contenido hasta el cierre
                while i < close_pos:
                    result.append(line[i])
                    i += 1
                # Reemplazar cierre por \]
                result.append('\\]')
                i += 2  # Saltar los $$
            else:
                # No hay cierre, dejar como está
                result.append('$$')
                i += 2

        elif line[i] == '$':
            # Es un delimitador inline ($)
            # Buscar el cierre correspondiente
            close_pos = line.find('$', i + 1)
            if close_pos != -1:
                # Reemplazar apertura por \(
                result.append('\\(')
                i += 1
                # Copiar contenido hasta el cierre
                while i < close_pos:
                    result.append(line[i])
                    i += 1
                # Reemplazar cierre por \)
                result.append('\\)')
                i += 1  # Saltar el $
            else:
                # No hay cierre, dejar como está
                result.append('$')
                i += 1
        else:
            # Carácter normal, copiar
            result.append(line[i])
            i += 1

    return ''.join(result)

def replace_separator(line, line_num):
    """
    Reemplaza la primera coma que no sea parte del texto por punto y coma.

    Args:
        line (str): Línea de texto
        line_num (int): Número de línea para reporte

    Returns:
        tuple: (línea modificada, advertencia si hay múltiples ocurrencias)
    """
    # Contar comas que no son seguidas de espacio (posibles separadores)
    separator_pattern = r',(?![ \t])'  # Coma no seguida de espacio o tab
    matches = list(re.finditer(separator_pattern, line))

    if not matches:
        return line, None

    if len(matches) > 1:
        # Hay múltiples ocurrencias potenciales
        warning = f"Línea {line_num}: Tiene {len(matches)} ocurrencias de comas que podrían ser separadores. Revisar manualmente."

        # Reemplazar solo la primera ocurrencia
        first_match = matches[0]
        line = line[:first_match.start()] + ';' + line[first_match.end():]
        return line, warning

    # Solo una ocurrencia, reemplazar
    match = matches[0]
    line = line[:match.start()] + ';' + line[match.end():]
    return line, None

def process_csv(input_file, output_file):
    """
    Procesa el archivo CSV completo.

    Args:
        input_file (str): Ruta del archivo de entrada
        output_file (str): Ruta del archivo de salida
    """
    warnings = []

    try:
        with open(input_file, 'r', encoding='utf-8') as infile:
            lines = infile.readlines()

        processed_lines = []

        for i, line in enumerate(lines, 1):
            # Eliminar newline al final para procesar
            line = line.rstrip('\n')

            # 1. Reemplazar expresiones matemáticas
            line = replace_math_expressions(line)

            # 2. Reemplazar separador
            line, warning = replace_separator(line, i)
            if warning:
                warnings.append(warning)

            processed_lines.append(line)

        # Escribir archivo de salida
        with open(output_file, 'w', encoding='utf-8') as outfile:
            outfile.write('\n'.join(processed_lines))

        print(f"✓ Archivo procesado exitosamente")
        print(f"  Entrada: {input_file}")
        print(f"  Salida: {output_file}")
        print(f"  Total de líneas procesadas: {len(processed_lines)}")

        if warnings:
            print(f"\n⚠ Advertencias ({len(warnings)}):")
            for warning in warnings:
                print(f"  {warning}")
            print("\n  Nota: Las líneas con múltiples ocurrencias necesitan revisión manual.")

    except FileNotFoundError:
        print(f"✗ Error: No se encontró el archivo {input_file}")
        sys.exit(1)
    except Exception as e:
        print(f"✗ Error al procesar el archivo: {e}")
        sys.exit(1)

def main():
    """Función principal del script."""
    # Verificar argumentos
    if len(sys.argv) < 2:
        print("Uso: python convert.py <archivo_csv> [archivo_salida]")
        print("   o: python -m convert <archivo_csv> [archivo_salida]")
        print("\nEjemplos:")
        print("   python convert.py flashcards.csv")
        print("   python convert.py flashcards.csv anki_flashcards.csv")
        print("   python -m convert flashcards.csv")
        sys.exit(1)

    # Obtener rutas de archivos
    input_file = sys.argv[1]

    if len(sys.argv) > 2:
        output_file = sys.argv[2]
    else:
        # Generar nombre de archivo de salida automáticamente
        base_name = os.path.splitext(input_file)[0]
        output_file = f"{base_name}_parsed.csv"

    print("=" * 60)
    print("Parser: GoogleLM CSV → Anki CSV")
    print("=" * 60)
    print(f"Procesando archivo: {input_file}")
    print(f"Archivo de salida: {output_file}")

    # Verificar si el archivo de entrada existe
    if not os.path.exists(input_file):
        print(f"✗ Error: No se encontró el archivo {input_file}")
        sys.exit(1)

    # Procesar archivo
    process_csv(input_file, output_file)

    print("\n" + "=" * 60)
    print("Resumen de conversiones:")
    print("  1. Expresiones matemáticas:")
    print("     • $...$ → \\(...\\)")
    print("     • $$...$$ → \\[...\\]")
    print("  2. Separadores:")
    print("     • Primera coma no seguida de espacio → ;")
    print("=" * 60)

if __name__ == "__main__":
    main()
