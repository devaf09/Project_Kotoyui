"""同梱の parts/ から部品を読んで、order の道具を走らせ直す起動用ファイル。

使い方（このフォルダで）:
    python run_from_parts.py order91/req.py
    python run_from_parts.py order91/req.py --out /tmp/order91_rerun

- 道具や保存済みの結果には触りません。出力（result.json など）は、--out のフォルダ（無ければ新しい一時フォルダ）に出ます。--out を省くのがお勧めです。--out の先に既にファイルが在る時と、order のフォルダそのものを指定した時は、走らせる前に止まります。
- 道具の先頭に在る作業の置き場の絶対パスは、書き換えません。先に parts/ の部品を読み込んでおくので、道具の import は parts/ の物を使います。
- 最後に、実際に読み込んだ部品のファイルを表示します。
"""
import argparse, importlib, os, runpy, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.join(HERE, "parts")
# 依存の順（下の部品が上の部品を読む）
ORDER = [("symwave", "kotoyui_symwave"), ("clock", "kotoyui_clock"), ("candidate_wavememory", "kotoyui_wavememory"), ("candidate_relearn", "kotoyui_relearn"),
         ("candidate_evidence", "kotoyui_evidence"), ("candidate_sourced", "kotoyui_sourced"), ("candidate_pending", "kotoyui_pending")]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("tool"); ap.add_argument("--out")
    a = ap.parse_args()
    tool = os.path.abspath(a.tool); out = os.path.abspath(a.out) if a.out else tempfile.mkdtemp(prefix="wave_order_rerun_")
    if os.path.realpath(out) == os.path.realpath(os.path.dirname(tool)): sys.exit("保存済みの結果を上書きしないように、--out には道具のフォルダ以外を指定してください。")
    if os.path.isdir(out) and os.listdir(out): sys.exit("出力先に既にファイルが在ります。上書きしないように、空のフォルダか、まだ無いフォルダを指定してください（--out を省くと、新しい一時フォルダに出ます）。")
    os.makedirs(out, exist_ok=True)
    for d, _ in ORDER: sys.path.insert(0, os.path.join(PARTS, d))
    loaded = {m: importlib.import_module(m) for _, m in ORDER}
    for m, mod in loaded.items():
        if not os.path.realpath(mod.__file__).startswith(os.path.realpath(PARTS)): sys.exit("部品 %s が parts/ の外から読まれました: %s" % (m, mod.__file__))
    os.chdir(out); sys.argv = [tool]
    runpy.run_path(tool, run_name="__main__")
    print("\n出力の場所:", out)
    for m in loaded: print("読み込んだ部品:", m, "=", os.path.relpath(sys.modules[m].__file__, HERE))


if __name__ == "__main__": main()
