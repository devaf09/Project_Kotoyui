# 別の系統の書き手が言い直した束（完成の道 13）

[`../t8/batch06`](../t8/batch06) と [`../t8/batch07`](../t8/batch07) の物語（24 本）を、別の系統の言語モデルに、会話の行と返事の行だけ 1 行ずつ言い直させた物。筋、物と場所の名、問い、話者は元のまま。独立した試験（T8）ではない。何を確かめたかと結果は、[docs/completion_track.md](../../../docs/completion_track.md) の 道 13、道 15、道 16。今は、開発用の教材（どの版の板にも、入れていない。道 16 では、語順の直しの効き目を見るのに使った）。

| フォルダ | 元の束 | 言い直した言語モデル | モデルのライセンス | 測った版 |
|---|---|---|---|---|
| `phi4_batch06` | batch06 | Phi-4（Microsoft。14B、GGUF、Q4_K_M） | MIT | bcac851 |
| `phi4_batch07` | batch07 | 同上 | MIT | bcac851 |
| `qwen3_14b_batch06` | batch06 | Qwen3 14B（Alibaba。GGUF、Q4_K_M。考える欄は止めた） | Apache 2.0 | bcac851 |
| `qwen3_14b_batch07` | batch07 | 同上 | Apache 2.0 | bcac851 |

- 言い直しの道具は `tools/kotoyui_loop2_reword.py`（温度 0。乱数なし）。`reword_log.json` に、行ごとの元の行、言い直した行、確かめに外れた回数が在る。
- 人の読み（`名前.gold.json`）と別の読み（`名前.alt.gold.json`）は、物語の書き手（別の Claude。ことゆいの結果を知らない）が、言い直した台本を読んで確かめた物。`REVIEW.json` が物語ごとの分け（1 そのまま、2 読みが変わる、3 壊れた）、`REVIEW.md` がその訳。`MANIFEST.txt` は、確かめを終えた時の指紋の一覧（sha256）。
- 言語モデルは、ことゆいの中身には使っていない。試験の材料の言い回しを変える為だけに使った。
- 流し方と採点は、`../t8` の束と同じ（`tools/kotoyui_loop2_run.py`、`tools/kotoyui_loop2_score.py`）。
