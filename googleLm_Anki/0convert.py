#!/usr/bin/env python3
"""
Parser para convertir CSV exportado de GoogleLM a formato compatible con Anki.

Funcionalidades:
1. Reemplazar expresiones matemáticas:
   - $...$ por \(...\)
   - $$...$$ por \[...\]
2. Reemplazar formato Markdown básico por etiquetas HTML compatibles con Anki:
   - `codigo` por <code>codigo</code>
   - ***negrita y cursiva*** por <b><i>negrita y cursiva</i></b>
   - **negrita** por <b>negrita</b>
   - *cursiva* por <i>cursiva</i>
3. Cambiar separadores: reemplazar la primera coma que no sea parte del texto
   (no seguida de espacio) por punto y coma (;)
4. Manejar casos especiales y reportar líneas problemáticas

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
    result = []
    i = 0
    n = len(line)

    while i < n:
        # Verificar si encontramos un delimitador de matemáticas
        if i + 1 < n and line[i:i+2] == '$$':
            # Es un delimitador display ($$)
            close_pos = line.find('$$', i + 2)
            if close_pos != -1:
                result.append('\\[')
                i += 2
                while i < close_pos:
                    result.append(line[i])
                    i += 1
                result.append('\\]')
                i += 2
            else:
                result.append('$$')
                i += 2

        elif line[i] == '$':
            # Es un delimitador inline ($)
            close_pos = line.find('$', i + 1)
            if close_pos != -1:
                result.append('\\(')
                i += 1
                while i < close_pos:
                    result.append(line[i])
                    i += 1
                result.append('\\)')
                i += 1
            else:
                result.append('$')
                i += 1
        else:
            result.append(line[i])
            i += 1

    return ''.join(result)


def replace_markdown_and_math(line):
    """
    Convierte bloques de código inline, expresiones matemáticas LaTeX,
    negritas y cursivas de Markdown a formato HTML/LaTeX compatible con Anki.

    Protege el contenido dentro de `...` y de expresiones matemáticas para
    evitar que asteriscos o signos $ internos sean interpretados erróneamente.

    Args:
        line (str): Línea de texto en formato Markdown/LaTeX

    Returns:
        str: Línea con etiquetas HTML (<code>, <b>, <i>) y delimitadores LaTeX
    """
    placeholders = []

    def store_placeholder(html_value):
        token = f"\x00PH{len(placeholders)}\x00"
        placeholders.append(html_value)
        return token

    # 1. Proteger código inline (`codigo` -> <code>codigo</code>)
    line = re.sub(
        r'`([^`]+)`',
        lambda m: store_placeholder(f"<code>{m.group(1)}</code>"),
        line
    )

    # 2. Convertir expresiones matemáticas ($...$ y $$...$$)
    line = replace_math_expressions(line)

    # 3. Proteger expresiones matemáticas ya convertidas (\[...\] y \(...\))
    line = re.sub(
        r'(\\\[.*?\\\]|\\\(.*?\\\))',
        lambda m: store_placeholder(m.group(1)),
        line
    )

    # 4. Convertir negrita + cursiva (***texto*** -> <b><i>texto</i></b>)
    line = re.sub(
        r'(?<!\*)\*\*\*(?![*\s])(.+?)(?<![*\s])\*\*\*(?!\*)',
        r'<b><i>\1</i></b>',
        line
    )

    # 5. Convertir negrita (**texto** -> <b>texto</b>)
    line = re.sub(
        r'(?<!\*)\*\*(?![*\s])(.+?)(?<!\s)\*\*(?!\*)',
        r'<b>\1</b>',
        line
    )

    # 6. Convertir cursiva (*texto* -> <i>texto</i>)
    line = re.sub(
        r'(?<!\*)\*(?![*\s])(.+?)(?<![*\s])\*(?!\*)',
        r'<i>\1</i>',
        line
    )

    # 7. Restaurar fragmentos protegidos (en orden inverso por si hubiera anidamiento)
    for idx in range(len(placeholders) - 1, -1, -1):
        line = line.replace(f"\x00PH{idx}\x00", placeholders[idx])

    return line


def replace_separator(line, line_num):
    """
    Reemplaza la primera coma que no sea parte del texto por punto y coma.

    Args:
        line (str): Línea de texto
        line_num (int): Número de línea para reporte

    Returns:
        tuple: (línea modificada, advertencia si hay múltiples ocurrencias)
    """
    separator_pattern = r',(?![ \t])'
    matches = list(re.finditer(separator_pattern, line))

    if not matches:
        return line, None

    if len(matches) > 1:
        warning = f"Línea {line_num}: Tiene {len(matches)} ocurrencias de comas que podrían ser separadores. Revisar manualmente."
        first_match = matches[0]
        line = line[:first_match.start()] + ';' + line[first_match.end():]
        return line, warning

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
            line = line.rstrip('\n')

            # 1. Reemplazar código inline, matemáticas y estilos Markdown (negrita/cursiva)
            line = replace_markdown_and_math(line)

            # 2. Reemplazar separador
            line, warning = replace_separator(line, i)
            if warning:
                warnings.append(warning)

            processed_lines.append(line)

        with open(output_file, 'w', encoding='utf-8') as outfile:
            outfile.write('\n'.join(processed_lines))

        print("✓ Archivo procesado exitosamente")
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
    if len(sys.argv) < 2:
        print("Uso: python convert.py <archivo_csv> [archivo_salida]")
        print("   o: python -m convert <archivo_csv> [archivo_salida]")
        print("\nEjemplos:")
        print("   python convert.py flashcards.csv")
        print("   python convert.py flashcards.csv anki_flashcards.csv")
        print("   python -m convert flashcards.csv")
        sys.exit(1)

    input_file = sys.argv[1]

    if len(sys.argv) > 2:
        output_file = sys.argv[2]
    else:
        base_name = os.path.splitext(input_file)[0]
        output_file = f"{base_name}_parsed.csv"

    print("=" * 60)
    print("Parser: GoogleLM CSV → Anki CSV")
    print("=" * 60)
    print(f"Procesando archivo: {input_file}")
    print(f"Archivo de salida: {output_file}")

    if not os.path.exists(input_file):
        print(f"✗ Error: No se encontró el archivo {input_file}")
        sys.exit(1)

    process_csv(input_file, output_file)

    print("\n" + "=" * 60)
    print("Resumen de conversiones:")
    print("  1. Código inline:")
    print("     • `codigo` → <code>codigo</code>")
    print("  2. Expresiones matemáticas:")
    print("     • $...$ → \\(...\\)")
    print("     • $$...$$ → \\[...\\]")
    print("  3. Estilos de texto:")
    print("     • ***negrita y cursiva*** → <b><i>...</i></b>")
    print("     • **negrita** → <b>negrita</b>")
    print("     • *cursiva* → <i>cursiva</i>")
    print("  4. Separadores:")
    print("     • Primera coma no seguida de espacio → ;")
    print("=" * 60)


if __name__ == "__main__":
    main()
