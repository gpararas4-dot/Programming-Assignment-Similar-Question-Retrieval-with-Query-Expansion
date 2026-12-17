import subprocess
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = Path(__file__).resolve().parent / "output"
TREC_EVAL = (
    PROJECT_DIR
    / "Εργαλείο αξιολόγησης trec_eval"
    / "extracted"
    / "trec_eval.exe"
)
QRELS = (
    PROJECT_DIR
    / "Συλλογή IR2026"
    / "extracted"
    / "IR2026"
    / "qrels.txt"
)


def evaluate(run_path):
    command = [
        str(TREC_EVAL),
        "-m",
        "map",
        "-m",
        "P.5,10,15,20",
        "-m",
        "num_rel",
        "-m",
        "num_rel_ret",
        str(QRELS),
        str(run_path),
    ]
    return subprocess.run(
        command,
        check=True,
        capture_output=True,
        text=True,
    ).stdout


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for depth in (20, 30, 50):
        run_path = OUTPUT_DIR / f"phase1_top{depth}.txt"
        if not run_path.is_file():
            raise FileNotFoundError(f"Missing ranked run: {run_path}")
        output = evaluate(run_path)
        report_path = run_path.with_suffix(".trec_eval.txt")
        report_path.write_text(output, encoding="utf-8")
        print(f"\n{run_path.name}")
        print(output)


if __name__ == "__main__":
    main()
