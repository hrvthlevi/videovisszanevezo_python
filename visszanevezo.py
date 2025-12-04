import re
from pathlib import Path

LOG_FILE = Path("atnevezes_log.txt")   
TARGET_FOLDER = Path(r".")

EXTENSIONS = {".mov", ".mp4", ".mkv", ".csv", ".arch"}


def parse_log(log_path: Path) -> dict[str, str]:
    """
    Logból összerak egy mappinget:
    új_torzs -> régi_torzs
    pl. '1234567' -> 'nyaralas_2024'
    """
    mapping: dict[str, str] = {}

    if not log_path.exists():
        raise FileNotFoundError(f"Nem találom a log fájlt: {log_path}")


    pattern_arrow = re.compile(r"(?P<old>.+?)\s*->\s*(?P<new>.+)")
    pattern_semicolon = re.compile(r"(?P<old>[^;]+);\s*(?P<new>[^;]+)")

    with log_path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            m = pattern_arrow.search(line) or pattern_semicolon.search(line)
            if not m:
                
                continue

            old_name = m.group("old").strip()
            new_name = m.group("new").strip()

            old_stem = Path(old_name).stem  
            new_stem = Path(new_name).stem 

            mapping[new_stem] = old_stem

    return mapping


def rename_related_files(folder: Path, mapping: dict[str, str]) -> None:

    if not folder.exists():
        raise FileNotFoundError(f"A mappa nem létezik: {folder}")

    print("== PRÓBA FUTÁS, CSAK KIÍR, NEM NEVEZ ÁT ==")
    todo = []

    for file in folder.iterdir():
        if not file.is_file():
            continue

        ext = file.suffix.lower()
        if ext not in EXTENSIONS:
            continue

        stem = file.stem  
        if stem not in mapping:
            continue

        new_stem = mapping[stem]
        new_name = new_stem + ext
        target = file.with_name(new_name)

        todo.append((file, target))
        print(f"{file.name}  ->  {target.name}")

    if not todo:
        print("Nem találtam semmit, amit át kéne nevezni.")
        return

    answer = input("\nBiztosan át akarod nevezni ezeket? (i/n): ").strip().lower()
    if answer != "i":
        print("Semmit nem neveztem át.")
        return

    for src, dst in todo:
        if dst.exists():
            print(f"SKIP: {dst.name} már létezik, nem írom felül.")
            continue

        src.rename(dst)
        print(f"Átnevezve: {src.name} -> {dst.name}")

    print("\nKész.")


def main():
    mapping = parse_log(LOG_FILE)
    if not mapping:
        print("A logból nem sikerült mappinget építeni. Nézd meg a log formátumát.")
        return

    print(f"{len(mapping)} db névpár beolvasva a logból.")
    rename_related_files(TARGET_FOLDER, mapping)


if __name__ == "__main__":
    main()
