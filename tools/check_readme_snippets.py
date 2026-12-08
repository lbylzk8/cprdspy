"""执行 README 里的 ```python 代码块，保证文档示例永远能跑通。

用法::

    python tools/check_readme_snippets.py                 # 检查仓库里所有 README.md
    python tools/check_readme_snippets.py cprdspy/CPR_matplotlib        # 只检查目录
    python tools/check_readme_snippets.py path/to/README.md             # 只检查文件
    python tools/check_readme_snippets.py --list          # 只列出会执行的代码块
    python tools/check_readme_snippets.py --strict        # 连"已知未修"也算失败

约定：
  * 只执行 ```python 围栏的代码块；```bash / ```text 等一律跳过；
  * 代码块第一行写 `# doc-skip` 表示跳过（需要浏览器交互、外部程序、或会阻塞的示例）；
  * 同一篇 README 里的代码块共享命名空间，模拟"读者从上往下抄"；
    该 README 所在目录会临时加进 `sys.path`，让同目录模块（如 `flower_spec`）能 import；
  * **每篇 README 在独立的子进程里跑**，互不污染（不同目录里常有同名模块 `pages`）；
  * `plt.show()` / `Figure.show()` / `Figure.write_image()` 被打桩成空操作，
    无头环境也能跑；`plt.savefig()` / `fig.write_html()` 正常工作；
  * 每个代码块在仓库内的临时目录 `.readme-run/` 里执行，跑完即清空，不污染仓库；
  * `tools/readme_known_failures.txt` 里列出的老 README，失败记作 `[known]`，不影响退出码。
"""

from __future__ import annotations

import argparse
import contextlib
import io
import os
import pathlib
import re
import subprocess
import sys
import traceback

import matplotlib

matplotlib.use("Agg")  # 无头后端
import matplotlib.pyplot as plt  # noqa: E402

BLOCK_RE = re.compile(r"^```python[ \t]*\n(.*?)^```[ \t]*$", re.MULTILINE | re.DOTALL)
SKIP_MARK = "# doc-skip"
REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOLS = pathlib.Path(__file__).resolve().parent
# 片段在仓库内的临时目录里跑：系统临时目录在受限环境下可能不可写
SCRATCH = REPO_ROOT / ".readme-run"
KNOWN_FILE = TOOLS / "readme_known_failures.txt"

SKIP_DIR_PARTS = {
    ".git", ".venv", ".history", ".docstaging", ".readme-run", ".pytest_cache",
    ".claude", "build", "dist", "node_modules", "__pycache__",
}


def _skip_path(path: pathlib.Path) -> bool:
    return any(part in SKIP_DIR_PARTS for part in path.parts)


def _clean_scratch() -> None:
    if not SCRATCH.exists():
        return
    import shutil

    for item in SCRATCH.iterdir():
        try:
            if item.is_dir():
                shutil.rmtree(item, ignore_errors=True)
            else:
                item.unlink()
        except OSError:
            pass


def _patch_interactive() -> None:
    """把需要交互/外部程序的调用变成空操作。"""
    plt.show = lambda *a, **k: None  # type: ignore[assignment]
    with contextlib.suppress(Exception):
        import plotly.graph_objects as go

        go.Figure.show = lambda *a, **k: None  # type: ignore[assignment]
        go.Figure.write_image = lambda *a, **k: None  # type: ignore[assignment]
    with contextlib.suppress(Exception):
        import plotly.io as pio

        pio.show = lambda *a, **k: None  # type: ignore[assignment]


def iter_blocks(path: pathlib.Path):
    text = path.read_text(encoding="utf-8")
    for match in BLOCK_RE.finditer(text):
        code = match.group(1)
        line_no = text[: match.start()].count("\n") + 2  # 代码起始行
        yield line_no, code


def load_known() -> set[str]:
    """已知未修的 README（每行一个相对路径，# 后面写原因）。"""
    known: set[str] = set()
    if not KNOWN_FILE.exists():
        return known
    for line in KNOWN_FILE.read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            known.add(pathlib.Path(line).as_posix())
    return known


def default_targets() -> list[pathlib.Path]:
    return sorted(p for p in REPO_ROOT.rglob("README.md") if not _skip_path(p))


def collect(targets: list[pathlib.Path]) -> list[pathlib.Path]:
    files: list[pathlib.Path] = []
    for target in targets:
        if target.is_dir():
            files.extend(sorted(p for p in target.rglob("README.md") if not _skip_path(p)))
        elif target.is_file():
            files.append(target)
    return files


def check_file(path: pathlib.Path, verbose: bool, is_known: bool, strict: bool) -> dict[str, int]:
    """在**当前进程**里跑完一篇 README，打印结果，返回计数。"""
    stats = {"total": 0, "passed": 0, "skipped": 0, "failed": 0, "known": 0}
    rel = path
    _patch_interactive()

    namespace: dict[str, object] = {"__name__": "__readme__"}
    readme_dir = path.resolve().parent
    sys.path.insert(0, str(readme_dir))
    try:
        for line_no, code in iter_blocks(path):
            stats["total"] += 1
            if SKIP_MARK in code:
                stats["skipped"] += 1
                continue

            stdout = io.StringIO()
            SCRATCH.mkdir(exist_ok=True)
            cwd = os.getcwd()
            try:
                os.chdir(SCRATCH)
                with contextlib.redirect_stdout(stdout):
                    exec(compile(code, f"{rel}:{line_no}", "exec"), namespace)
                stats["passed"] += 1
                if verbose:
                    print(f"[ ok ] {rel}:{line_no}")
            except BaseException as exc:  # noqa: BLE001 - 文档片段可能抛任何异常
                detail = "".join(traceback.format_exception_only(type(exc), exc)).strip()
                if is_known and not strict:
                    stats["known"] += 1
                    print(f"[known] {rel}:{line_no}: {detail}")
                else:
                    stats["failed"] += 1
                    print(f"[FAIL] {rel}:{line_no}: {detail}")
            finally:
                os.chdir(cwd)
                plt.close("all")
                _clean_scratch()
    finally:
        with contextlib.suppress(ValueError):
            sys.path.remove(str(readme_dir))
    return stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("targets", nargs="*", type=pathlib.Path, help="目录或 README 文件")
    parser.add_argument("--list", action="store_true", help="只列出代码块，不执行")
    parser.add_argument("--verbose", action="store_true", help="打印每个通过的代码块")
    parser.add_argument("--strict", action="store_true", help="已知未修也当失败（默认只提示）")
    parser.add_argument("--_one", type=pathlib.Path, help=argparse.SUPPRESS)  # 子进程内部用
    args = parser.parse_args(argv)

    known_files = load_known()

    # ---- 子进程模式：只跑一篇 README -------------------------------------
    if args._one is not None:
        rel = args._one.resolve().relative_to(REPO_ROOT.resolve()).as_posix()
        stats = check_file(args._one, args.verbose, rel in known_files, args.strict)
        print(
            "STATS "
            f"{stats['total']} {stats['passed']} {stats['skipped']} {stats['failed']} {stats['known']}"
        )
        return 1 if stats["failed"] else 0

    # ---- 主进程模式：逐篇起子进程 ---------------------------------------
    files = collect(args.targets or default_targets())
    if not files:
        print("没有找到 README.md")
        return 1

    if args.list:
        for path in files:
            for line_no, code in iter_blocks(path):
                mark = "skip" if SKIP_MARK in code else "run "
                print(f"[{mark}] {path}:{line_no} ({len(code.splitlines())} 行)")
        return 0

    totals = {"total": 0, "passed": 0, "skipped": 0, "failed": 0, "known": 0}
    failed_files: list[pathlib.Path] = []
    for path in files:
        cmd = [sys.executable, str(pathlib.Path(__file__).resolve()), "--_one", str(path)]
        if args.verbose:
            cmd.append("--verbose")
        if args.strict:
            cmd.append("--strict")
        proc = subprocess.run(cmd, capture_output=True, text=True)
        stats: dict[str, int] | None = None
        for line in proc.stdout.splitlines():
            if line.startswith("STATS "):
                _, total, passed, skipped, failed, known = line.split()
                stats = {
                    "total": int(total), "passed": int(passed), "skipped": int(skipped),
                    "failed": int(failed), "known": int(known),
                }
                continue
            print(line)
        if stats is None:  # 子进程异常退出
            print(f"[FAIL] {path}: 子进程异常（rc={proc.returncode}）")
            print(proc.stderr.strip()[:800])
            totals["failed"] += 1
            failed_files.append(path)
            continue
        for key, value in stats.items():
            totals[key] += value
        if stats["failed"]:
            failed_files.append(path)

    print()
    print(
        f"代码块 {totals['total']} 个：通过 {totals['passed']}，跳过 {totals['skipped']}，"
        f"失败 {totals['failed']}，已知未修 {totals['known']}"
    )
    if totals["known"]:
        print(f"（已知未修的 README 列在 {KNOWN_FILE.relative_to(REPO_ROOT).as_posix()}）")
    if failed_files:
        print("\n失败的文件：")
        for path in failed_files:
            print(f"  {path}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
