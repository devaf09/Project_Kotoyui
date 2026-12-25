# 独立した書き手の物語（測り終えた束と、開発用に書いてもらった束）

完成の道（[docs/completion_track.md](../../../docs/completion_track.md)）の T8 で使った物語のうち、もう開いた物。今は、どれも開発用の教材。

| フォルダ | 本数 | 何か | 測った版 |
|---|---|---|---|
| `batch01` | 12 | 封をした束 1。1 回だけ測ってから開いた（道 3） | 7ebe34c |
| `batch02` | 12 | 封をした束 2。1 回だけ測ってから開いた（道 4） | c47645e |
| `batch03` | 12 | 封をした束 3。1 回だけ測ってから開いた（道 6） | 16ce1f9 |
| `batch04` | 12 | 封をした束 4。1 回だけ測ってから開いた（道 7） | 85bca4f（コードは 16ce1f9 と同じ） |
| `dev01`〜`dev04` | 12 ずつ | 開発用として書いてもらった束。封はしていない | – |

- 書いたのは、別の Claude（作りを見ていないスレッド）。見せたのは、[書き手への頼み方](../../../docs/completion_writer_guide.md) と、形を確かめる道具（`tools/kotoyui_story.py`）だけ。ことゆいの出力や外れ方は、伝えていない。
- `名前.txt` が台本、`名前.gold.json` が人の読み（書き手の読み）。`名前.alt.gold.json` は、書き手が「別の読みも成り立つ」と見た物語に足した、もう 1 つの読み（測り方は completion_track の 2.4）。在るのは `batch02/s12` だけ。
- `MANIFEST.txt` は、書き手が書いた時の指紋の一覧（sha256）。`MANIFEST_ALT.txt` は、別の読みを足した時の一覧（空なら、別の読みは無い）。
- 流し方: `python tools/kotoyui_loop2_run.py examples/loop2/t8/batch01 --out 結果.json`、採点: `python tools/kotoyui_loop2_score.py examples/loop2/t8/batch01 --result 結果.json`。
- まだ封をしている束は、ここには置いていない。測り終えたら、ここに足す。
