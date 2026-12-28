from pathlib import Path

sample_path = Path(__file__).resolve().parents[1] / "checks" / "sample.txt"
sample_path.write_text("Basil\nPea\n", encoding="utf-8")
