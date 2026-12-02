"""Apply two exact mutations from the pinned campaign to separate source copies."""
import argparse
import ast
from pathlib import Path
import shutil


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    manifest = args.candidate / "harness" / "tests_i" / "mutate_i5.py"
    module = ast.parse(manifest.read_text(encoding="utf-8"))
    assignment, = (node for node in module.body if isinstance(node, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == "M" for t in node.targets))
    mutations = {name: (file, before, after) for name, file, before, after in ast.literal_eval(assignment.value)}

    for label, name in (
        ("sizing", "EAR-0024 CX-05 off-grid minimum not sized"),
        ("prior_count", "I8R window filter removed"),
    ):
        source, before, after = mutations[name]
        output = args.output / label
        shutil.copytree(args.candidate, output)
        source_path = output / "harness" / source
        text = source_path.read_text(encoding="utf-8")
        if text.count(before) != 1:
            raise ValueError(f"Expected exactly one mutation target in {source}")
        source_path.write_text(text.replace(before, after, 1), encoding="utf-8", newline="\n")
        print(f"Prepared {label}: {name} in {source}")


if __name__ == "__main__":
    main()
