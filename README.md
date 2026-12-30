# ことゆい（Project_Kotoyui）

**人の隣で会話を重ね、経験から少しずつ変わっていく、小さな日本語の会話AI「言結 となり」を目指しています。**

[研究ガイド](docs/research_guide/README.md) ｜ [手元で試す](docs/quickstart.md) ｜ [実験記録](docs/i49_inner_vessel.md)

> 「さっきまで傘は玄関にあったよ。今は車の中だよ」

「今どこ？」と聞かれたら車の中、「さっきは？」なら玄関。では、別の人が「今も玄関にある」と言ったら、何を確かめればよいでしょうか。いつ見たのかを聞いたり、自分が先ほど出した答えの根拠をたどったりする必要がありそうです。

ことゆいで研究したいのは、その先です。ここで確かめた経験が、翌日、別の人と別の物について話すときにも役立つでしょうか。

## 目指す会話

上の例は研究の目標を説明するために作ったものです。まず、次の小さな循環を一続きにすることを目指しています。

    話を聞き、質問される前に状況を捉える
        ↓
    食い違いや情報の不足に気づき、必要なら聞き返す
        ↓
    返事を受けて考え直し、答えるか判断を保留する
        ↓
    経験を残し、次の会話での読み方に生かす

**開発中です。** 現在は、初期の会話プログラムと、記憶や思考の働きを調べる実験を個別に試せます。自然な会話の中でこの循環を自力で繰り返せるかは、まだ確認できていません。

## なぜ波を使うのか

言葉や出来事を波の形で表し、複数の波を重ねます。そこに手掛かりとなる波を合わせると、関連する情報がどれくらい強く現れるかを調べられます。光の性質に着想を得た計算をソフトウェアで試しています。

- **語板**では、同じ言葉でも、前後の言葉や場面によって何が浮かびやすくなるかを調べます。
- **時間と記憶**では、異なる周期の波を組み合わせ、似た出来事のうち、いつの話を思い出したのかを確かめます。
- **内面の器と思考のループ**では、入力が途切れた後も状態がどう変わり、次の出力に何が残るかを追います。

答えが合っていても、別の出来事を思い出した結果かもしれません。そこで答えと根拠を別々に調べます。経験の効果を見るときは、同じ出発点から経験を与えた場合と与えなかった場合を比べ、関係のない判断まで変わっていないかも確認します。

## 読みたいところから

|知りたいこと|入口|
|---|---|
|研究の全体像と未解決の課題|[ことゆい研究ガイド](docs/research_guide/README.md)|
|どんな条件で試し、どこで失敗したか|[内面と記憶の実験記録（I49）](docs/i49_inner_vessel.md)|
|人工の記号を使った波の記憶の部品試験|[波の記憶の実験一覧](intervention/wave_orders/README.md)|
|実験を動かすには|[介入の研究](intervention/README.md)・[部品の説明と図](intervention/docs/)・[語板の設計](docs/boards/)|
|初期の会話プログラムの仕組み|[概要](docs/overview.md)・[実験の案内](docs/experiments_guide.md)・[実験ノート](NOTES.md)|
|環境とデータの準備|[試し方](docs/quickstart.md)・[データの形式](docs/data_format.md)|

[所在報告を題材にした最小認知循環の到達点と限界](docs/completion_track_summary.md) に、別ブランチでの検証条件と結果をまとめました。

## 手元で試す

リポジトリ直下で、仮想環境を有効にして実行します。最初の例とテストはCPUで動き、会話データの取得は不要です。

~~~bash
python -m pip install -r requirements.txt
python examples/quickstart.py
python -m pytest tests
~~~

### 入力の後に何が残るかを見る

自作の入力を使うデモです。Bashで次を実行すると、一時フォルダにそれぞれの記録が残ります。

~~~bash
out=$(mktemp -d)
echo "$out"
python intervention/i49a_inner_vessel.py --demo "$out/i49a.npz"
python intervention/i49c_think_loop.py --demo "$out/i49c.npz"
python intervention/past/i49d_two_loops.py --demo "$out/i49d.npz"
~~~

上から順に、内面の器、思考のループ、考えと気持ちを分けたループです。小さな世界で違和感と介入を調べる例もあります（手元の CPU で約 7 分かかりました。所要時間は環境で変わります）。

~~~bash
CUDA_VISIBLE_DEVICES= python intervention/past/i01_small_world.py --seed 0
~~~

### 初期の会話プログラムを試す

こちらは会話データから返事を選ぶプログラム（kotoyui.py 0.4.0）です。下のライセンスと利用条件を確認してから実行してください。初回は表と語板を作ります。

~~~bash
bash tools/fetch_dialogue.sh
python kotoyui.py --chat --light
~~~

本を読む実験には、別途用意した本文と語の波が必要です。先生役を使う実験には、ローカルまたは外部サービスのAIも必要です。

## 関連プロジェクトと引用

関係するプロジェクト: [Sin-CNN2](https://github.com/devaf09/Sin-CNN2)（1 次元の光の学習器 SinWave。すべての元）、SN2-Parts-2D（2 次元の光の部品集）、[Sin-CNN3](https://github.com/devaf09/Sin-CNN3)（会話の部品と語板のライブラリの元）。

光の部品の出どころは [vendor/README.md](vendor/README.md) にあります。

研究や制作に使った場合は、任意で[使用報告](https://github.com/devaf09/Project_Kotoyui/issues/new?template=usage_report.md)をお寄せください。引用には[CITATION.cff](CITATION.cff)を利用できます。

## ライセンスとデータの出典

- コード・文書・assets/ の表: MIT ライセンス（[LICENSE](LICENSE)、Copyright (c) 2026 devaf09）。vendor/ のコードも同じ著作権者の MIT です。
- 学習した重み・数えた表は公開しません（会話のデータから作るため）。tools/ の取得ツールで、使う人がデータを取り、手元で作ります。
- データはリポジトリに入れていません。会話のデータ・それから作った表・例は、リポジトリの外の非公開の置き場 `../Project_Kotoyui_private/data/` に置きます（2026-11-03 から。置き場は環境変数 `KOTOYUI_DATA` で変えられます。取得は `bash tools/fetch_dialogue.sh`・`python tools/past/fetch_aozora.py`）。使っているデータ:

| データ | 取得元 | ライセンス・条件 | 使い方 |
|---|---|---|---|
| 青空文庫の小説（分類 913・新字新仮名、作品・作者とも著作権フラグなし。最初の 1,000 作品と、2026-10-24 に足した残りの作品） | [青空文庫](https://www.aozora.gr.jp/)（公式の作品一覧 list_person_all_extended_utf8.zip から。最初の 1,000 作品は SN2-Parts-2D が取得したものを持ち主の許可を得て写した。残りは tools/past/fetch_aozora.py） | 著作権の切れた作品。青空文庫の「収録ファイルの取り扱い規準」により自由に利用できる | 会話文（「」の中）を取り出して、話者の見分けと次の単位の予測に使う |
| RealPersonaChat 1.0.0（名古屋大学・京都大学） | [nu-dialogue/real-persona-chat](https://github.com/nu-dialogue/real-persona-chat)（tools/fetch_dialogue.sh） | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。話者を特定しようとしない・特定の話者へのなりすましに使わない | 現代の 1 対 1 の雑談。話者の番号つき |
| JMultiWOZ 1.0（名古屋大学ほか） | [nu-dialogue/jmultiwoz](https://github.com/nu-dialogue/jmultiwoz)（2026-11-02 取得） | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | 旅行の案内の対話。返事の選び方の数え上げ（共鳴・状態遷移・格の好み）に使う |
| MRMP 1.0.0（Multi-Relational Multi-Party Chat、名古屋大学） | [nu-dialogue/multi-relational-multi-party-chat-corpus](https://github.com/nu-dialogue/multi-relational-multi-party-chat-corpus) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。話者を特定しようとしない・なりすましに使わない | 3 人の雑談。意味の波（I47）で、返事の流れを学ぶ・測る |
| 名大会話コーパス（国立国語研究所） | [mmsrv.ninjal.ac.jp/nucc](https://mmsrv.ninjal.ac.jp/nucc/)（tools/fetch_dialogue.sh） | [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/)。非営利、加工したデータは配らない。文献: 藤村逸子・大曾美恵子・大島ディヴィッド義和（2011）「会話コーパスの構築によるコミュニケーション研究」藤村逸子・滝沢直宏編『言語研究の技法：データの収集と分析』ひつじ書房 | 現代の雑談の書き起こし。話者の番号つき |

どのデータも、取り直したものが同じか確かめられるように、取得元・取得日・ファイルの指紋を 非公開の置き場の MANIFEST.json（python tools/past/make_manifest.py）に記録しています。学習した重みは、当面公開しません（名大会話コーパスの改変禁止の条件のため。公開するときは名大会話コーパスを学習から外した版を作る）。

data_wild/（出どころ・ライセンスがはっきりしないデータの置き場）も非公開の置き場 `../Project_Kotoyui_private/data_wild/` にあり、このリポジトリの結果・例・図には使いません。

介入の研究では、このほかに持ち主が集めた Web 小説の台詞を「ふつうはこう」の期待を作る材料に使っています。この材料と、そこから作った板・記録・数は公開していません（ファイル名に `_wn` が付くもの。リポジトリには入れていません）。
