# 記録の全部の節の一覧

`python tools/make_sections_index.py` で作り直す（手で書き換えない）。元は [i49_inner_vessel.md](i49_inner_vessel.md) の見出しで、題はその写し。
読み方の案内と、今の状態（使っている・閉じた・未接続）は [experiments_index.md](experiments_index.md) の 6 節。部品と道具の一覧は [parts_list.md](parts_list.md)。
掲示板の欄は、その節に出てくる投稿の番号（出た順、8 個まで）。ファイルの欄は、その節に出てくる部品と道具（出た順、4 個まで）。
入口か部品・初見か開発 の欄は、見出しに書いてある語を機械で拾った物（通常入口 = 「通常入口」「通常の入口」、部品 = 「試験部品」「参照試験」「診断」など、初見 = 「未見」「初見」、開発 = 「開発」「作り物」「追試」「架空資料」）。見出しに無ければ「—」で、「—」は未分類の意味。
渡した情報 の欄は、本文に出る決まった語（札を渡・作成者の札・試験側が・明示して渡・参照の列・参照（）を拾った物。語が出るだけで、渡した事の判定ではない（「渡さない」と書いた節も拾う）。読む時の手掛かりに使う。
全部で 734 節。


## 1〜10 節: 内面の器と思考のループ（速さの違う波 20 本、時間が進む器）

| 節 | 題（記録の見出しの写し） | 入口か部品 | 初見か開発 | 渡した情報（本文の語） | 掲示板 | 部品・道具 | 行 |
|---|---|---|---|---|---|---|---|
| 1 | 考え方 | — | — | — | — | — | 5 |
| 2 | 最小版（`intervention/i49a_inner_vessel.py`） | — | — | — | — | `intervention/i49a_inner_vessel.py` | 12 |
| 3 | 物差し（案） | — | — | — | — | — | 29 |
| 4 | 関門の結果（`tests/test_i49a_inner_vessel.py`、8 本） | — | — | — | — | — | 40 |
| 5 | 試運転（自作の入力: 話題 A 60 刻み、黙る 60、話題 B 60、黙る 200、また A 30） | — | — | — | — | — | 49 |
| 6 | 物差し 6 の小さな試し（I49b、`tools/i49b_read_long.py`） | — | — | — | — | `tools/i49b_read_long.py`<br>`tools/past/i49b_wave_plot.py` | 56 |
| 7 | 自発的に話す思考ループの最小版（I49c、`intervention/i49c_think_loop.py`、持ち主の案・未確定） | — | — | — | — | `intervention/i49c_think_loop.py`<br>`tools/i49c_read_words.py` | 117 |
| 8 | 思考のループと感情・状態のループを分けた最小版（I49d、`intervention/past/i49d_two_loops.py`、持ち主の案・未確定） | — | — | — | — | `intervention/past/i49d_two_loops.py`<br>`tools/i49d_assoc.py`<br>`tools/past/i49d_odd.py`<br>`tools/past/i49d_trial.py`<br>ほか | 162 |
| 9 | 3 人で読む案の一歩目（I49e、`tools/i49e_read_together.py`、持ち主の案・未確定） | — | — | — | — | `tools/i49e_read_together.py`<br>`intervention/past/i49e_listen.py`<br>`tools/past/i49e_listen_count.py`<br>`intervention/past/i49e_three.py`<br>ほか | 224 |
| 10 | 足りない物の一覧と、矢印つきの思考のループの図（2026-11-23 夜、持ち主の頼み） | — | — | — | — | `tools/past/fig_i49_loop.py` | 838 |

## 11〜48 節: 関係の表・波で解く形・席・束ね方

| 節 | 題（記録の見出しの写し） | 入口か部品 | 初見か開発 | 渡した情報（本文の語） | 掲示板 | 部品・道具 | 行 |
|---|---|---|---|---|---|---|---|
| 11 | 語を鍵にした数の表を持たず、向きのずれだけで答える（I49j、`intervention/i49j_shift_vec.py`、`tools/i49j_shift_vec_run.py`、持ち主の案・未確定） | — | — | — | — | `intervention/i49j_shift_vec.py`<br>`tools/i49j_shift_vec_run.py` | 887 |
| 12 | 語の向きを、座り方から足し算で作り直す（I49k、`intervention/i49k_seat_vec.py`、`tools/i49k_seat_vec_run.py`、持ち主の案「語板を再設計する必要があるかも」から・未確定） | — | — | — | — | `intervention/i49k_seat_vec.py`<br>`tools/i49k_seat_vec_run.py`<br>`tools/past/i49k_amount_run.py` | 918 |
| 13 | 位相で席を回す形、表なしで解く形、行のうねりで作る向き（I49l、`intervention/i49k_seat_vec.py` の bind と Unbind、`intervention/past/i49l_line_vec.py`、`tools/past/i49l_phase_line_run.py`、持ち主の案・未確定） | — | — | — | — | `intervention/i49k_seat_vec.py`<br>`intervention/past/i49l_line_vec.py`<br>`tools/past/i49l_phase_line_run.py` | 958 |
| 14 | 単語ではなく属性でそろえる（I49m、`intervention/i49m_attr_base.py`、`tools/i49m_attr_run.py`、持ち主の案・未確定） | — | — | — | — | `intervention/i49m_attr_base.py`<br>`tools/i49m_attr_run.py`<br>`tools/i49m_why_drop.py` | 1044 |
| 15 | 1 行に出た語だけで波を作る（I49n、`SeatVec(bind="なし").hear_line`、`tools/i49n_line_words_run.py`、持ち主の案・未確定） | — | — | — | — | `tools/i49n_line_words_run.py` | 1155 |
| 16 | 小さい自作の世界での総当たり（I49q、`tools/past/i49q_small_world.py`、`tools/past/i49q_small_world_mix.py`、持ち主の案・未確定） | — | — | — | — | `tools/past/i49q_small_world.py`<br>`tools/past/i49q_small_world_mix.py`<br>`tools/past/i49q_small_world_attr.py`<br>`tools/past/i49q_small_world_gate.py` | 1194 |
| 17 | 乗りすぎの分と、材料の分を分ける（I49o、`tools/past/i49o_line_load_run.py`） | — | — | — | — | `tools/past/i49o_line_load_run.py` | 1261 |
| 18 | 語の波そのものを、聞くたびに動かす形（I49p、`intervention/past/i49p_live_vec.py`、`tools/past/i49p_live_run.py`、持ち主の案・未確定） | — | — | — | — | `intervention/past/i49p_live_vec.py`<br>`tools/past/i49p_live_run.py`<br>`tools/past/fig_i49_real_compare.py` | 1284 |
| 19 | 理由の図と、本物に近づけた小さい世界（I49q の続き） | — | — | — | — | `tools/past/fig_i49q_why_mixing.py`<br>`tools/past/i49q_small_world_stream.py`<br>`tools/past/i49q_small_world_grow.py` | 1315 |
| 20 | 席の印（I49r、`SeatVec(mark=True)`、`tools/past/i49r_seat_mark_run.py`） | — | — | — | — | `tools/past/i49r_seat_mark_run.py` | 1355 |
| 21 | 表との差は、どの問いで出ているか（I49s、`tools/past/i49s_where_gap.py`） | — | — | — | — | `tools/past/i49s_where_gap.py` | 1383 |
| 22 | 共振の揺らぎの余地（I49t、`tools/past/i49t_room_run.py`） | — | — | — | — | `tools/past/i49t_room_run.py` | 1412 |
| 23 | 並んだ上位から、話の流れで選び直す（I49u、`intervention/i49u_flow_pick.py`、`tools/i49u_flow_run.py`） | — | — | — | — | `intervention/i49u_flow_pick.py`<br>`tools/i49u_flow_run.py` | 1433 |
| 24 | 2 つの席を同時に隠す問いと、掛け算で選ぶ形（I49v、`tools/past/i49v_two_hidden_run.py`、持ち主の案・未確定） | — | — | — | — | `tools/past/i49v_two_hidden_run.py` | 1458 |
| 25 | 正しい物と、正しいと言える物を両方数える（I49w、`tools/i49w_also_right_run.py`） | — | — | — | — | `tools/i49w_also_right_run.py` | 1487 |
| 26 | 見せた 2 語の点を、足すか掛けるか（I49x、`tools/past/i49x_and_run.py`） | — | — | — | — | `tools/past/i49x_and_run.py` | 1513 |
| 27 | 正解が上位なのに 1 位になれない問いで、何が 1 位を取っているか（I49y、`tools/past/i49y_who_wins_run.py`） | — | — | — | — | `tools/past/i49y_who_wins_run.py` | 1540 |
| 28 | 仮の板（薄れる板、席ごとの板）で選び直す（I49z、`tools/past/i49z_board_run.py`、持ち主の案・未確定） | — | — | — | — | `tools/past/i49z_board_run.py` | 1563 |
| 29 | 行の折り畳みの決まりを、仮の板に入れる（I49za、`FlowPick(usual=…)`、`tools/i49za_fold_run.py`、持ち主の案・未確定） | — | — | — | — | `tools/i49za_fold_run.py` | 1590 |
| 30 | いいとこ取りの形（I49zb、`intervention/i49zb_mix.py`、`tools/i49zb_mix_run.py`、持ち主の案・未確定） | — | — | — | — | `intervention/i49zb_mix.py`<br>`tools/i49zb_mix_run.py` | 1616 |
| 31 | 仮の板に、語そのものの波を持たせる（I49zd、`tools/past/i49zd_word_board_run.py`） | — | — | — | — | `tools/past/i49zd_word_board_run.py` | 1664 |
| 32 | 仮の板の語を、足さずに並べて一斉に走査する（I49ze、`FlowPick(board="並べる")`、`tools/past/i49ze_row_board_run.py`） | — | — | — | — | `tools/past/i49ze_row_board_run.py` | 1689 |
| 33 | 板が崩れていた理由を分ける（I49zf、`FlowPick(gate=…)`、`tools/past/i49zf_gate_run.py`） | — | — | — | — | `tools/past/i49zf_gate_run.py` | 1715 |
| 34 | 波は固定のまま、読む時の振幅だけを誤差で直す（I49zg、`intervention/i49zg_amp_read.py`、`tools/past/i49zg_amp_run.py`） | — | — | — | — | `intervention/i49zg_amp_read.py`<br>`tools/past/i49zg_amp_run.py` | 1747 |
| 35 | いいとこ取りの形に、振幅を直す形を入れる（I49zh、`tools/past/i49zh_mix_amp_run.py`） | — | — | — | — | `tools/past/i49zh_mix_amp_run.py` | 1777 |
| 36 | 小さい世界で、語の位相を誤差で動かす（I49zi、`tools/past/i49zi_small_grad.py`。持ち主の案の第 2 段、未確定の試し） | — | — | — | — | `tools/past/i49zi_small_grad.py` | 1800 |
| 37 | 本番の材料で、語の位相を誤差で動かす（I49zj、`intervention/i49zj_phase_read.py`、`tools/past/i49zj_phase_run.py`。第 2 段、未確定の試し） | — | — | — | — | `intervention/i49zj_phase_read.py`<br>`tools/past/i49zj_phase_run.py` | 1831 |
| 38 | 位相と振幅を直す解く形を、表と組んだ形と出た語に重ねる（I49zk、`tools/i49zk_mix_phase_run.py`） | — | — | — | — | `tools/i49zk_mix_phase_run.py` | 1862 |
| 39 | 誤差で直した後も、属性が近い語に負ける形は残っているか（I49zl、`tools/past/i49zl_who_wins_after_run.py`） | — | — | — | — | `tools/past/i49zl_who_wins_after_run.py` | 1896 |
| 40 | 属性の波に、語ごとの固有の位相を足す（I49zm、`intervention/i49zm_two_channel.py`、`tools/i49zm_two_channel_run.py`。持ち主の案、未確定の試し） | — | — | — | — | `intervention/i49zm_two_channel.py`<br>`tools/i49zm_two_channel_run.py` | 1914 |
| 41 | 属性＋固有の位相の形で、属性が近い語に負ける問いは減ったか（I49zn、`tools/past/i49zn_who_wins_two_run.py`） | — | — | — | — | `tools/past/i49zn_who_wins_two_run.py` | 1943 |
| 42 | 全部の問いと答えをテキストに出し、ローカル AI に違和感を見てもらう（I49zo、`tools/past/i49zo_dump_answers.py`。持ち主の案、未確定の試し） | — | — | — | — | `tools/past/i49zo_dump_answers.py` | 1960 |
| 43 | 切り出しを通さない材料で数え直す（I49zp、`tools/i49zp_text_talks_run.py`。材料は持ち主のテキスト、リポジトリには入れない） | — | — | — | — | `tools/i49zp_text_talks_run.py` | 1983 |
| 44 | 席を増やす（I49zq・I49zr、`intervention/past/i49zq_frame.py`、`tools/past/i49zr_frame_run.py`。持ち主が選んだ次の段階の 1 つ目） | — | — | — | — | `intervention/past/i49zq_frame.py`<br>`tools/past/i49zr_frame_run.py` | 2051 |
| 45 | 選び直しを、切り出しを通さない材料で数え直す（I49zt、`tools/past/i49zt_repick_clean_run.py`） | — | — | — | — | `tools/past/i49zt_repick_clean_run.py` | 2097 |
| 46 | 「属性が近い語に負ける」を、切り出しを通さない材料で数え直す（I49zu、`tools/past/i49zu_who_wins_clean_run.py`） | — | — | — | — | `tools/past/i49zu_who_wins_clean_run.py` | 2121 |
| 47 | 席を増やすと、「属性の似た語に負ける」問いは減るか（I49zv、`tools/past/i49zv_frame_who_wins_run.py`） | — | — | — | — | `tools/past/i49zv_frame_who_wins_run.py` | 2140 |
| 48 | 2 語の組を、広げてから掛けて束ねる（I49zw、`intervention/i49zw_dense_pair.py`、`tools/i49zw_dense_pair_run.py`。持ち主がもらった助言から、未確定の試し） | — | — | — | — | `intervention/i49zw_dense_pair.py`<br>`tools/i49zw_dense_pair_run.py` | 2158 |

## 49〜57 節: 介入の板・外付けの覚え・足りない物の一覧

| 節 | 題（記録の見出しの写し） | 入口か部品 | 初見か開発 | 渡した情報（本文の語） | 掲示板 | 部品・道具 | 行 |
|---|---|---|---|---|---|---|---|
| 49 | 介入の板（I49zx、`intervention/i49zx_teach_board.py`、`tools/i49zx_teach_board_run.py`。介入の設計案の 1 つ目の段階、未確定の試し） | — | — | — | — | `intervention/i49zx_teach_board.py`<br>`tools/i49zx_teach_board_run.py`<br>`tools/i49zx_teach_try.py`<br>`intervention/i49zw_dense_pair.py` | 2241 |
| 50 | 本体が聞いていない事を教える場面で、介入の板を数える（I49zzb・I49zzc、`tools/i49zx_teach_board_run.py` の `--unheard`・`--ceiling`、2026-11-25） | — | — | — | — | `tools/i49zx_teach_board_run.py` | 2406 |
| 51 | 介入で教わった事を、本体と同じ形の外付けに持つ（I49zzd、`intervention/i49zzd_taught_body.py`、`tools/i49zx_teach_board_run.py` の `--unheard --ext`、2026-11-25。未確定の試し） | — | — | — | — | `intervention/i49zzd_taught_body.py`<br>`tools/i49zx_teach_board_run.py`<br>`intervention/i49_foundation.py` | 2443 |
| 52 | 語板の属性の帯ごとに、語の近さへの効き方を数える（I49zzf、`tools/i49zzf_attr_bands.py`、2026-11-25。未確定の試し） | — | — | — | — | `tools/i49zzf_attr_bands.py`<br>`tools/i49zx_teach_board_run.py` | 2537 |
| 53 | 足りない物の一覧（2026-11-25、持ち主の頼み「例の足りないものとかの一覧をまた作っといて」） | — | — | — | — | — | 2579 |
| 54 | 数えの揺れの元と、揺らぎを器で育てる初めの試し（I49zzg、`tools/i49zzg_margin.py`、2026-11-25。未確定の試し） | — | — | — | — | `tools/i49zzg_margin.py` | 2636 |
| 55 | 外付けを使って外れに変わった問いを、具体的に見る（I49zzh、`tools/i49zzh_harm_examples.py`、2026-11-25。未確定の試し） | — | — | — | — | `tools/i49zzh_harm_examples.py` | 2722 |
| 56 | 外れた時だけ教える場面で、話の終わりの反映は効くか（I49zzd、`tools/i49zx_teach_board_run.py` の `--unheard --ext --direct --reflect --when 外れた時`、2026-11-25。未確定の試し） | — | — | — | — | `tools/i49zx_teach_board_run.py` | 2734 |
| 57 | 器（内面の波）に届かない語を数える（I49zzi、`tools/i49zzi_vessel_reach.py`、2026-11-25。内面波の実験の前の下調べ、見るだけ） | — | — | — | — | `tools/i49zzi_vessel_reach.py` | 2756 |

## 58〜68 節: 状況波（時制・口調・間柄）

| 節 | 題（記録の見出しの写し） | 入口か部品 | 初見か開発 | 渡した情報（本文の語） | 掲示板 | 部品・道具 | 行 |
|---|---|---|---|---|---|---|---|
| 58 | 状況波（時制）の小さな実験（I49zzj、`intervention/i49zzj_tense_wave.py`、`tools/i49zzj_tense_run.py`、2026-11-25。持ち主の案、未確定の試し） | — | — | — | — | `intervention/i49zzj_tense_wave.py`<br>`tools/i49zzj_tense_run.py` | 2773 |
| 59 | 時制の波を、手で置かずに学習から作る（I49zzk、`intervention/i49zzk_tense_learned.py`、`tools/i49zzk_tense_run.py`、2026-11-25。持ち主の案、未確定の試し） | — | — | — | — | `intervention/i49zzk_tense_learned.py`<br>`tools/i49zzk_tense_run.py` | 2790 |
| 60 | 時制（状況）の波を、青空文庫の会話で数える（I49zzl、`tools/i49zzl_tense_text_run.py`、2026-11-25。持ち主の案、未確定の試し） | — | — | — | — | `tools/i49zzl_tense_text_run.py` | 2836 |
| 61 | 前の文の終わりを席にして、続く状況を数える（I49zzm、`tools/i49zzm_prev_tail_run.py`、2026-11-25。未確定の試し） | — | — | — | — | `tools/i49zzm_prev_tail_run.py` | 2854 |
| 62 | 口調から、話し手と、相手との関係を読めるか（I49zzn、`tools/i49zzn_tone_speaker_run.py`、2026-11-25。持ち主の案、未確定の試し） | — | — | — | — | `tools/i49zzn_tone_speaker_run.py` | 2902 |
| 63 | 状況波を入れ替えて、出る文の終わりが変わるかを見る（I49zzo、`tools/i49zzo_steer_run.py`、2026-11-25。持ち主の頼み、未確定の試し） | — | — | — | — | `tools/i49zzo_steer_run.py` | 2931 |
| 64 | 状況波の部品を 1 つにまとめた（`intervention/i49_situation.py`、2026-11-25。整理で、新しい結果は無い） | — | — | — | — | `intervention/i49_situation.py` | 2981 |
| 65 | 算数の文字の並びから、数字の波に位相の関係が出るか（I49zzp、`intervention/i49zzp_arith_wave.py`、`tools/i49zzp_arith_run.py`、2026-11-26。持ち主の案、未確定の試し） | — | — | — | — | `intervention/i49zzp_arith_wave.py`<br>`tools/i49zzp_arith_run.py` | 2993 |
| 66 | 状況波を位相の形に置き換える（I49zzq、`intervention/i49zzq_phase_wave.py`、`tools/i49zzq_phase_run.py`、2026-11-26。持ち主の案、未確定の試し） | — | — | — | — | `intervention/i49zzq_phase_wave.py`<br>`tools/i49zzq_phase_run.py` | 3083 |
| 67 | 状況波を自然に出た向きへずらして書き替え、違和感チェックに通す（I49zzr、`intervention/i49zzr_air.py`、`tools/i49zzr_air_run.py`、2026-11-26。持ち主の案、未確定の試し） | — | — | — | — | `intervention/i49zzr_air.py`<br>`tools/i49zzr_air_run.py` | 3127 |
| 68 | 書き替えで中身を守る（I49zzr の続き、`i49zzr_air.varieties` と `rewrites(variety, least)`、2026-11-26。未確定の試し） | — | — | — | — | — | 3210 |

## 69〜84 節: 3 つ組の波・返事を組む・通しでつなぐ

| 節 | 題（記録の見出しの写し） | 入口か部品 | 初見か開発 | 渡した情報（本文の語） | 掲示板 | 部品・道具 | 行 |
|---|---|---|---|---|---|---|---|
| 69 | 2 つの語を掛け合わせた波で 3 つ組を持つ。外れた時だけ位相を動かす（I49zzs、`intervention/i49zzs_bind.py`、`tools/i49zzs_bind_run.py`、2026-11-26。持ち主の案、未確定の試し） | — | — | — | — | `intervention/i49zzs_bind.py`<br>`tools/i49zzs_bind_run.py` | 3251 |
| 70 | 状況波と I42 をつなぐ前の確かめ（2026-11-26。持ち主の案、ロードマップの追記 15 の案 1） | — | — | — | — | `intervention/past/i42_fused_flow.py` | 3332 |
| 71 | 言葉の 3 つ組で、掛け合わせた波を本体と比べる（I49zzt、`intervention/i49zzt_triple.py`、`tools/i49zzt_triple_run.py`、run62、2026-11-26。未確定の試し） | — | — | — | — | `intervention/i49zzt_triple.py`<br>`tools/i49zzt_triple_run.py` | 3338 |
| 72 | 相手の行の語と、返事の行の語に、数えられるつながりが有るか（I49zzu、`tools/i49zzu_reply_words_run.py`、run65、2026-11-26。持ち主の案 3-1 の前提の確かめ、未確定の試し） | — | — | — | — | `tools/i49zzu_reply_words_run.py` | 3417 |
| 73 | 意味の印で骨組みを決め、状況波には丁寧の有り無しだけを選ばせる（I49zzv、`tools/i49zzv_frame_polite_run.py`、run67・run68、2026-11-26。持ち主の案 1 と 3-3 の小さい試し、未確定） | — | — | — | — | `tools/i49zzv_frame_polite_run.py` | 3443 |
| 74 | 前の 3 つ組から、次の 3 つ組を出せるか（I49zzw、`tools/i49zzw_next_triple_run.py`、run69、2026-11-26。持ち主の案 3-1 を 3 つ組の有る材料で確かめる、未確定の試し） | — | — | — | — | `tools/i49zzw_next_triple_run.py` | 3479 |
| 75 | 3 つの席を合わせて、1 つの返事に組む（I49zzx、`tools/i49zzx_reply_triple_run.py`、run70、2026-11-26。持ち主の輪の ②→③ を小さくつなぐ、未確定の試し） | — | — | — | — | `tools/i49zzx_reply_triple_run.py` | 3506 |
| 76 | 文の形に組む前の確かめと、形を組む所の直し（I49zzy、`intervention/i49zzy_form.py`、`tools/i49zzy_form_run.py`、2026-11-26。未確定の試し） | — | — | — | — | `intervention/i49zzy_form.py`<br>`tools/i49zzy_form_run.py` | 3588 |
| 77 | 次の行の語は、話の中でもう出た語か、初めての語か（I49zzz、`tools/i49zzz_talk_memory_run.py`、2026-11-26。持ち主の案 3-2 の前提の確かめ、数えるだけ） | — | — | — | — | `tools/i49zzz_talk_memory_run.py` | 3624 |
| 78 | 話の中でもう出た語を「持つ／遠ざける」形で、次の語を当てる（I49zzza、`tools/i49zzza_talk_state_run.py`、2026-11-26。77 節の続き、数えだけの形。未確定の試し） | — | — | — | — | `tools/i49zzza_talk_state_run.py` | 3650 |
| 79 | 広い表と細かい表を、数えの多さを重みにして混ぜる（I49zzy の続き、`intervention/i49zzy_form.py` の mix、2026-11-26。持ち主がもらった案、ロードマップの追記 16 の案 2。未確定の試し） | — | — | — | — | `intervention/i49zzy_form.py` | 3697 |
| 80 | 会話（相手の行 → 返事）で、だれが・何を・どうした はどれだけ引き継がれるか（I49zzzb、`tools/i49zzzb_dialogue_slots_run.py`、2026-11-26。持ち主の案、追記 16 の案 3-2。数えるだけ） | — | — | — | — | `tools/i49zzzb_dialogue_slots_run.py` | 3723 |
| 81 | ここまでの部品を通しでつないで、文を出す（I49zzzc、`tools/i49zzzc_loop_run.py`、run74、2026-11-26。持ち主の案、追記 16 の案 3-1。未確定の試し） | — | — | — | — | `tools/i49zzzc_loop_run.py` | 3753 |
| 82 | 「だれが」を、手書きの集まりではなく、持った波で選ぶ。持った波で動きも引く（I49zzzd、`tools/i49zzzd_hold_run.py`、run76、2026-11-26。持ち主の案、追記 16 の案 1-1 と、81 節の「話題をつなぎ止める所」の確かめ。未確定の試し） | — | — | — | — | `tools/i49zzzd_hold_run.py` | 3780 |
| 83 | 追記 17・18・19 の案を確かめる道具（I49zzze〜h、2026-11-28。道具と試験だけ。まだ走らせていない） | — | — | — | — | `tools/i49zzze_boundary_run.py`<br>`tools/i49zzzf_theme_run.py`<br>`tools/i49zzzg_doubt_run.py`<br>`intervention/i49zzzh_shelter.py`<br>ほか | 3824 |
| 84 | 83 節の道具を走らせた（run77〜run81、2026-11-28。持ち主の追記 17・18・19 の確かめ。未確定の試し） | — | — | — | — | — | 3836 |

## 85〜101 節: 先の向きを読む・場面の席・状態の表・問い掛けが指す状態

| 節 | 題（記録の見出しの写し） | 入口か部品 | 初見か開発 | 渡した情報（本文の語） | 掲示板 | 部品・道具 | 行 |
|---|---|---|---|---|---|---|---|
| 85 | 内面の波から、先の文の向きを読めるか（I49zzzi、`intervention/i49zzzi_ahead.py`、`tools/i49zzzi_ahead_run.py`、run83、2026-11-30。持ち主の案、追記 20。未確定の試し） | — | — | — | — | `intervention/i49zzzi_ahead.py`<br>`tools/i49zzzi_ahead_run.py` | 3916 |
| 86 | 外の予想の仕組み（Chronos-2）を、同じ問いに当てる（I49zzzi の続き、`tools/i49zzzi_outside_run.py`、run84、2026-11-30。持ち主の案、追記 20。未確定の試し） | — | — | — | — | `tools/i49zzzi_outside_run.py` | 3954 |
| 87 | 場面を、人物・場所・物・目標の席で持つ比べの道具（I49zzzj、`intervention/i49zzzj_scene.py`、`tools/i49zzzj_scene_run.py`、2026-11-30。道具と試験だけ。本番の表はまだ無い） | — | — | — | — | `intervention/i49zzzj_scene.py`<br>`tools/i49zzzj_scene_run.py` | 3992 |
| 88 | 場面を席で持つ比べを、作ってもらった表で走らせた（I49zzzj、run85・run86、2026-11-30。未確定の試し） | — | — | — | — | — | 4007 |
| 89 | 人が付けた対話の状態で、同じ比べをした（I49zzzj、`tools/i49zzzj_jmwoz_items.py`、run87・run88、2026-11-30。未確定の試し） | — | — | — | — | `tools/i49zzzj_jmwoz_items.py` | 4036 |
| 90 | 寄り道と戻りの有る表（v2）と、席を束で持つ読み方（I49zzzj、run89〜run91、2026-11-30。未確定の試し） | — | — | — | — | — | 4068 |
| 91 | 同じ 2 択を、ラベルを見ずに文だけで選ぶ比べ役（I49zzzk、`intervention/i49zzzk_text_scene.py`、`tools/i49zzzk_text_scene_run.py`、run92、2026-11-30。未確定の試し） | — | — | — | — | `intervention/i49zzzk_text_scene.py`<br>`tools/i49zzzk_text_scene_run.py` | 4102 |
| 92 | 同じ 2 択を、語（見出し語と属性の向き）で選ぶ（I49zzzl、`intervention/i49zzzl_word_scene.py`、`tools/i49zzzl_word_scene_run.py`、run93、2026-11-30。未確定の試し） | — | — | — | — | `intervention/i49zzzl_word_scene.py`<br>`tools/i49zzzl_word_scene_run.py` | 4133 |
| 93 | 名詞の使われ方から「後にも残るか」を数えて学び、鍵の重みにする（I49zzzm、`intervention/i49zzzm_stay.py`、`tools/i49zzzm_stay_run.py`、run94・run95、2026-11-30。未確定の試し。外れ） | — | — | — | — | `intervention/i49zzzm_stay.py`<br>`tools/i49zzzm_stay_run.py` | 4163 |
| 94 | 人が話した話し合いで、話題が戻る所の続きを文だけで選ぶ（I49zzzn、`intervention/i49zzzn_real_detour.py`、`tools/i49zzzn_real_detour_run.py`、run96、2026-11-30。未確定の試し） | — | — | — | — | `intervention/i49zzzn_real_detour.py`<br>`tools/i49zzzn_real_detour_run.py` | 4195 |
| 95 | 履歴だけが違う対で、直近だけの読み方と、状態を持つ読み方を比べる（I49zzzo、`intervention/i49zzzo_pairs.py`、`tools/i49zzzo_pairs_run.py`、run97、2026-11-30。研究担当の案。未確定の試し） | — | — | — | — | `intervention/i49zzzo_pairs.py`<br>`tools/i49zzzo_pairs_run.py` | 4230 |
| 96 | 文から状態を読んで、状態の表に入れる（I49zzzp、`intervention/i49zzzp_state_text.py`、`tools/i49zzzp_state_text_run.py`、run98・99、2026-11-30。未確定の試し） | — | — | — | — | `intervention/i49zzzp_state_text.py`<br>`tools/i49zzzp_state_text_run.py` | 4265 |
| 97 | 合図を替えた対と、別の題材で学んだ状態の言い方（I49zzzo・I49zzzp、run102・103、2026-11-30。研究担当の表。未確定の試し） | — | — | — | #25 | — | 4350 |
| 98 | 問い掛けがどの状態を指すかを、状態の言い方との近さで読む（I49zzzq、`intervention/i49zzzq_cue.py`、`tools/i49zzzq_cue_run.py`、run104、2026-11-30。未確定の試し） | — | — | — | — | `intervention/i49zzzq_cue.py`<br>`tools/i49zzzq_cue_run.py` | 4398 |
| 99 | 人の印を使わずに通す: 文の向きと問い掛けの向きを掛ける（I49zzzq のつないだ形、run105、2026-11-30。未確定の試し） | — | — | — | — | — | 4430 |
| 100 | 問い掛けが指す状態を、学んだ例から読む（I49zzzr、`intervention/i49zzzr_cue_state.py`、`tools/i49zzzr_cue_state_run.py`、run107〜109、2026-11-30。研究担当の案。未確定の試し） | — | — | — | #28 | `intervention/i49zzzr_cue_state.py`<br>`tools/i49zzzr_cue_state_run.py` | 4465 |
| 101 | 言い換えの版で比べる: 学びの例を足す前と後（I49zzzr、run114、版 31e57f3、2026-11-30。研究担当の案。未確定の試し） | — | — | — | #32・#31 | — | 4569 |

## 102〜126 節: 作業と状態を波で持つ・日誌で教える・呼び名と話者

| 節 | 題（記録の見出しの写し） | 入口か部品 | 初見か開発 | 渡した情報（本文の語） | 掲示板 | 部品・道具 | 行 |
|---|---|---|---|---|---|---|---|
| 102 | 作業と状態の組を、波で持てるか（I49zzzs、`intervention/i49zzzs_bind_state.py`、`tools/i49zzzs_bind_state_run.py`、run116、2026-11-30。研究担当の案。未確定の試し） | — | — | — | #35・#36 | `intervention/i49zzzs_bind_state.py`<br>`tools/i49zzzs_bind_state_run.py`<br>`tools/i49zzzs_text_keys_run.py` | 4632 |
| 103 | 取り外せる資料の記録を、波で持つ: 部品の確かめ（I49zzzt、`intervention/i49zzzt_shelf.py`、`tools/i49zzzt_shelf_run.py`、段 1、2026-11-30。持ち主の相談を研究担当がまとめた案。未確定の試し） | — | — | — | #39・#40・#49・#53 | `intervention/i49zzzt_shelf.py`<br>`tools/i49zzzt_shelf_run.py`<br>`intervention/i49zzzt_books.py`<br>`tools/i49zzzt_books_run.py`<br>ほか | 4708 |
| 104 | 状況波（場面の波）を一緒に入れる: 作り物での確かめ（I49zzzu、`intervention/i49zzzu_scene.py`、`tools/i49zzzu_scene_run.py`、2026-12-01。持ち主の案。未確定の試し） | — | 開発 | — | #49・#52・#54・#51 | `intervention/i49zzzu_scene.py`<br>`tools/i49zzzu_scene_run.py`<br>`intervention/i49zzzu_real.py`<br>`tools/i49zzzu_real_run.py` | 5036 |
| 105 | 意味の入口を、語板の属性で確かめる: 語だけ（I49zzzv、run127、`intervention/i49zzzv_word_gate.py`、`tools/i49zzzv_word_gate_run.py`、2026-12-01。研究担当の組み方 = 掲示板 #52。未確定の試し） | — | — | — | #52・#67・#53・#57・#74 | `intervention/i49zzzv_word_gate.py`<br>`tools/i49zzzv_word_gate_run.py` | 5159 |
| 106 | 作業の鍵を、本文から推定する（I49zzzs 段 3、run129、`intervention/i49zzzs_infer_key.py`、`tools/i49zzzs_infer_key_run.py`、2026-12-01。研究担当の返事 Q16 = 掲示板 #52。未確定の試し） | — | — | — | #52・#58・#70 | `intervention/i49zzzs_infer_key.py`<br>`tools/i49zzzs_infer_key_run.py` | 5355 |
| 107 | 状態を変えない文を挟んでも、覚えている状態が残るか（I49zzzr、run131、`neutral_keep`・`neutral_cost`、`tools/i49zzzr_cue_state_run.py --neutral`、2026-12-01。研究担当の Q14 (3) = 掲示板 #58。未確定の試し） | — | — | — | #58・#61・#66・#74 | `tools/i49zzzr_cue_state_run.py` | 5465 |
| 108 | 人が話した話し合いで、戻った話題を、場面の単位で見分ける（I49zzzn 段 2、run132、`intervention/i49zzzn_return.py`、`tools/i49zzzn_return_run.py`、2026-12-01。研究担当の返事 Q10 = 掲示板 #54。未確定の試し） | — | — | — | #54・#70・#76 | `intervention/i49zzzn_return.py`<br>`tools/i49zzzn_return_run.py`<br>`intervention/i49zzzx_attr_cut.py`<br>`tools/i49zzzx_attr_cut_run.py` | 5624 |
| 109 | 人が話した話し合いで、「先を予測する」を、片寄りの無い二択の対で数える（I49zzzw、run139、`intervention/i49zzzw_next.py`、`tools/i49zzzw_next_run.py`、2026-12-01。研究担当の組み方 = 掲示板 #70 の Q24 (2)。未確定の試し） | — | — | — | #70 | `intervention/i49zzzw_next.py`<br>`tools/i49zzzw_next_run.py` | 5807 |
| 110 | 状態の言い換えを、文字ではなく語で読めるか（I49zzzy、run144、`intervention/i49zzzy_state_words.py`、`tools/i49zzzy_state_words_run.py`、2026-12-01。run142 の続き。未確定の試し） | — | — | — | #78・#79 | `intervention/i49zzzy_state_words.py`<br>`tools/i49zzzy_state_words_run.py`<br>`intervention/i49zzzy_state_order.py` | 5859 |
| 111 | 対象に掛かる述語と後ろの言い方から、状態を学ぶ（I49zzzz、run147、`intervention/i49zzzz_target_verb.py`、`tools/i49zzzz_target_verb_run.py`、2026-12-01。研究担当と持ち主の案 (b) = 掲示板 #81。未確定の試し） | — | — | — | #81 | `intervention/i49zzzz_target_verb.py`<br>`tools/i49zzzz_target_verb_run.py` | 5961 |
| 112 | 状態の読み方を固定し、対象の受け渡しだけを変える（I49zzzzz、run148、`intervention/i49zzzzz_task_reference.py`、`tools/i49zzzzz_task_reference_run.py`、2026-12-01。研究担当の案と表 = 掲示板 #83。未確定の試し） | — | — | — | #83 | `intervention/i49zzzzz_task_reference.py`<br>`tools/i49zzzzz_task_reference_run.py` | 6015 |
| 113 | 別の書き手の会話で、相づち・割り込みを挟んでも対象を受け渡せるか（I49zzzzz 段 2、run149、`intervention/i49zzzzz_writer_reference.py`、`tools/i49zzzzz_writer_reference_run.py`、2026-12-01。研究担当の案と場面の指定 = 掲示板 #85。未確定の試し） | — | — | — | #85 | `intervention/i49zzzzz_writer_reference.py`<br>`tools/i49zzzzz_writer_reference_run.py` | 6064 |
| 114 | 開いている問いの板を作り、初めての会話に一度だけ当てる（I49zzzzz 段 3、run150、`intervention/i49zzzzz_writer_reference.py` の `board_run`、2026-12-01 夜。研究担当の案と場面の指定 = 掲示板 #91・#93。未確定の試し） | — | — | — | #91・#93・#96・#99 | `intervention/i49zzzzz_writer_reference.py`<br>`intervention/i49zzzzz_outside_link.py` | 6113 |
| 115 | 同じ履歴で最後の一言だけを替えた対を、一度だけ読む（I49zzzzz 段 4、run151、`intervention/i49zzzzz_outside_link.py` の `pair_score`、`tools/i49zzzzz_writer_reference_run.py --pairs`、2026-12-01 夜。研究担当の案と場面の指定 = 掲示板 #99。未確定の試し） | — | — | — | #99 | `intervention/i49zzzzz_outside_link.py`<br>`tools/i49zzzzz_writer_reference_run.py` | 6202 |
| 116 | 短い実演日誌で教えた「物・動作 → 作業」を、返事から読み出す（I49zzzzz 段 5 の下調べ、run152 の開発、`intervention/i49zzzzz_demo_log.py`、`tools/i49zzzzz_demo_log_run.py`、2026-12-02 未明。研究担当の案 = 掲示板 #102。未確定の試し。評価ではない） | — | 開発 | — | #102 | `intervention/i49zzzzz_demo_log.py`<br>`tools/i49zzzzz_demo_log_run.py` | 6237 |
| 117 | 日誌と会話を別の書き手に分け、新しい 8 対に一度だけ当てる（I49zzzzz 段 5、run153、`intervention/i49zzzzz_demo_log.py`、2026-12-02 未明。研究担当の案と場面の指定 = 掲示板 #106。未確定の試し） | — | — | — | #106 | `intervention/i49zzzzz_demo_log.py` | 6269 |
| 118 | 最後の一言を別の書き手が言い直しても、日誌で教えた関係を使えるか（I49zzzzz 段 5、run154、2026-12-02 未明。研究担当の案 = 掲示板 #109。未確定の試し） | — | — | — | #109 | — | 6302 |
| 119 | 日誌に無い物の語を、語板の属性が近い物で拾い直せるか（I49zzzzz 段 5 の下調べ、run155 の開発、`intervention/i49zzzzz_demo_log.py` の `measure_attr`、2026-12-02 未明。研究担当の案 = 掲示板 #112 の (a)。未確定の試し。評価ではない） | — | 開発 | — | #112 | `intervention/i49zzzzz_demo_log.py` | 6335 |
| 120 | 本人が一度説明した呼び名を、後の返事の読みに使えるか（I49zzzzz 段 6、run156、`intervention/i49zzzzz_demo_log.py` の `measure_alias`、`tools/i49zzzzz_alias_note_run.py`、2026-12-02 未明。研究担当の案 = 掲示板 #114・#116。未確定の試し） | — | — | — | #114・#116・#118 | `intervention/i49zzzzz_demo_log.py`<br>`tools/i49zzzzz_alias_note_run.py` | 6365 |
| 121 | 説明の発言だけから、呼び名の指す物を 1 つに絞る（I49zzzzz 段 6、run158、`intervention/i49zzzzz_demo_log.py` の `narrow`、2026-12-02 未明。研究担当の指定 = 掲示板 #118。未確定の試し） | — | — | — | #118・#121・#124 | `intervention/i49zzzzz_demo_log.py` | 6410 |
| 122 | 説明の発言を会話の中から自分で見付け、単なる言及は覚えない（I49zzzzz 段 6、run161、`intervention/i49zzzzz_demo_log.py` の `find_note`・`dep_path`、2026-12-02 朝。研究担当の指定 = 掲示板 #124。未確定の試し） | — | — | — | #124・#127 | `intervention/i49zzzzz_demo_log.py`<br>`tools/i49zzzzz_alias_note_run.py` | 6479 |
| 123 | 同じ呼び名を 2 人が別々の物の意味で説明した時、話者を区別して使えるか（I49zzzzz 段 6、run162、`intervention/i49zzzzz_demo_log.py` の `measure_speakers`、2026-12-02 朝。研究担当の指定 = 掲示板 #129。未確定の試し） | — | — | 「参照（」 | #129・#132 | `intervention/i49zzzzz_demo_log.py` | 6521 |
| 124 | 正しい経験を渡したまま、話者と呼び名を波で結んで読み出す（I49zzzzz 段 7 の段 0、`intervention/i49zzzzz_demo_log.py` の `measure_wave`・`wave_pick`、2026-12-02 朝。研究担当の指定 = 掲示板 #135・#138。開発。未確定の試し） | — | 開発 | 「参照（」 | #135・#138 | `intervention/i49zzzzz_demo_log.py` | 6571 |
| 125 | 新しい場面で、話者 × 呼び名 の波の読み出しに境目 (a) を足す（I49zzzzz 段 7 の段 1、run164。研究担当の指定 = 掲示板 #142。未確定の試し） | — | — | — | #142・#146 | — | 6620 |
| 126 | 経験に場所の語を掛けて、場面だけを替えた会話を読む（I49zzzzz 段 7 の段 2、run165。研究担当の指定 = 掲示板 #146・#149。未確定の試し） | — | — | — | #146・#149 | — | 6689 |

## 127〜129 節: 読み落としの読み直し・今の問いへの返事の見分け

| 節 | 題（記録の見出しの写し） | 入口か部品 | 初見か開発 | 渡した情報（本文の語） | 掲示板 | 部品・道具 | 行 |
|---|---|---|---|---|---|---|---|
| 127 | 初回に読み落とした一言を一度だけ読み直す（I49zzzzz 段 8 の下調べ、小さい作り物） | — | 開発 | 「参照（」 | #152 | `intervention/i49zzzzz_reread.py` | 6731 |
| 128 | 中身で読み直す所を選ぶ（I49zzzzz 段 8 の開発比べ、小さい作り物） | — | 開発 | 「参照（」 | #154 | `intervention/i49zzzzz_reread.py` | 6764 |
| 129 | 今の問いへの返事を、中身が同じでも見分ける（I49zzzzz 段 8 の続き、run166） | — | — | 「参照（」 | #158・#161 | — | 6802 |

## 130〜144 節: 休止中の振り返り・持ち越す経験・後報・聞き返し・訂正を戻す（P0-A）

| 節 | 題（記録の見出しの写し） | 入口か部品 | 初見か開発 | 渡した情報（本文の語） | 掲示板 | 部品・道具 | 行 |
|---|---|---|---|---|---|---|---|
| 130 | 休止中の振り返り（I49zzzzz 段 9 の下調べ、作り物 2 日分） | — | 開発 | — | #159・#162 | `intervention/i49zzzzz_reflect.py` | 6835 |
| 131 | 解釈の変更と、その変更を成功と数える経験を分ける（I49zzzzz 段 9 の続き、作り物） | — | 開発 | 「参照（」 | #164 | `intervention/i49zzzzz_reflect.py` | 6868 |
| 132 | 持ち越す経験の表し方を替える: 点差の組 / 問いの波 / 文字の二つ組（I49zzzzz 段 9 の続き、作り物） | — | 開発 | — | #166 | `intervention/i49zzzzz_reflect_wave.py` | 6898 |
| 133 | 後報はどの用件を確かめたか（I49zzzzz 段 9 の続き、作り物） | — | 開発 | 「参照（」 | #168・#162 | `intervention/i49zzzzz_attach.py` | 6932 |
| 134 | 用件に固有の手掛かりが照会に出ていたか（I49zzzzz 段 9 の続き、作り物） | — | 開発 | — | #170 | `intervention/i49zzzzz_attach.py` | 6967 |
| 135 | 未確認の時に一度だけ聞き返す（I49zzzzz 段 9 の続き、作り物の参照試験） | 部品 | 開発 | 「参照の列」 | #172 | `intervention/i49zzzzz_askback.py` | 6996 |
| 136 | 各段の実出力をつないだ一本の履歴（I49zzzzz 段 9 の続き、作り物） | — | 開発 | 「札を渡」・「作成者の札」・「参照の列」・「参照（」 | #174 | `intervention/i49zzzzz_pipeline.py` | 7031 |
| 137 | 別の書き手の新しい 2 組の二日分で、一本の履歴を一度だけ数える（I49zzzzz 段 9 の続き、未見の確認） | — | 初見 | — | #176・#177 | `intervention/i49zzzzz_unseen176.py` | 7067 |
| 138 | 反証が付いた初日の誤った訂正を、出典を選んで戻す（I49zzzzz 段 9 の続き、P0-A の 1 段目、作り物） | — | 開発 | 「作成者の札」・「参照（」 | #181・#183 | `intervention/i49zzzzz_rollback.py` | 7096 |
| 139 | 戻した訂正が、次の振り返りでまた入る件を切り分ける（I49zzzzz 段 9 の続き、開発比べ、作り物） | — | 開発 | — | #185・#186 | `intervention/i49zzzzz_rollback.py` | 7128 |
| 140 | 戻した後に届く発話: 言い直しと再観察、再評価と競合、点差の照合（I49zzzzz 段 9 の続き、開発比べ、作り物） | — | 開発 | — | #188・#189 | `intervention/i49zzzzz_rollback2.py` | 7161 |
| 141 | 点差の 2 つの欄と、寄与を 1 / 1/2 / 0 にする感度比べ（I49zzzzz 段 9 の続き、P0-A の 2 段目の入口、作り物） | — | 開発 | — | #191・#192 | `intervention/i49zzzzz_rollback3.py` | 7208 |
| 142 | 開発列 Z（寄与 0・出典を残す・現在の点差）を全部に通す、出典の入れ替え（I49zzzzz 段 9 の続き、作り物） | — | 開発 | — | #194・#195 | `intervention/i49zzzzz_rollback4.py` | 7266 |
| 143 | 波から対象の寄与を引く算術の確認（I49zzzzz 段 9 の続き、作り物。算術だけ） | — | 開発 | — | #194・#196 | `intervention/i49zzzzz_rollback5.py` | 7309 |
| 144 | 記録の鍵だけを替えて、波の読み出しの漏れを項ごとに分ける（I49zzzzz 段 9 の続き、作り物。算術だけ） | — | 開発 | — | #198・#199・#201 | `intervention/i49zzzzz_rollback6.py` | 7341 |

## 145〜192 節: 表し方の比べ・行の検索・離れた根拠・聞き返しの入口（P0-B）

| 節 | 題（記録の見出しの写し） | 入口か部品 | 初見か開発 | 渡した情報（本文の語） | 掲示板 | 部品・道具 | 行 |
|---|---|---|---|---|---|---|---|
| 145 | P0-B: 同じ入力・候補・判定で、表し方だけを替える（I49zzzzz 段 9 の続き、作り物。算術だけ） | — | 開発 | — | #181・#201・#202 | `intervention/i49zzzzz_p0b.py` | 7384 |
| 146 | P0-B の続き: 言い換えた問いから目的の記録を引けるか（I49zzzzz 段 9 の続き、作り物） | — | 開発 | — | #204・#205・#202・#207 | `intervention/i49zzzzz_p0b2.py` | 7450 |
| 147 | P0-B の続き: 問いの直前の発話で、引く記録が入れ替わるか（I49zzzzz 段 9 の続き、作り物） | — | 開発 | — | #207・#210・#211・#214 | `intervention/i49zzzzz_p0b3.py` | 7506 |
| 148 | P0-B の続き: 302 行の合成資料で、根拠の行を探せるか（I49zzzzz 段 9 の続き、作り物） | — | 開発 | — | #210・#214・#215・#213・#217 | `intervention/i49zzzzz_p0b4.py` | 7555 |
| 149 | P0-B の続き: 行の検索が効く範囲の追試 2 つ（I49zzzzz 段 9 の続き、作り物） | — | 開発 | — | #217・#218・#220 | `intervention/i49zzzzz_p0b5.py` | 7598 |
| 150 | P0-B の続き: 役を外から渡した時、貸し手を保存して取り出せるか（I49zzzzz 段 9 の続き、作り物。上限確認） | — | 開発 | — | #220・#221・#223 | `intervention/i49zzzzz_p0b6.py` | 7633 |
| 151 | P0-B の続き: 正解の行が既知の時、人名の位置が変わっても貸し手を同定できるか（I49zzzzz 段 9 の続き、作り物） | — | 開発 | — | #223・#224 | `intervention/i49zzzzz_p0b7.py` | 7664 |
| 152 | P0-B の続き: 検索で選んだ行の参照を、役の読み出しまで保てるか（I49zzzzz 段 9 の続き、作り物。試験用の接続） | — | 開発 | — | #226・#227 | `intervention/i49zzzzz_p0b8.py` | 7702 |
| 153 | P0-B の続き: 既存の木で、親を選んでから子を読み直すと行の検索は変わるか（I49zzzzz 段 9 の続き、作り物） | — | 開発 | — | #229・#230 | `intervention/i49zzzzz_p0b9.py` | 7731 |
| 154 | P0-B の続き: 束の長さをそろえた 16 行・2 束で、周りの行と提示順は親の選択に効くか（I49zzzzz 段 9 の続き、合成診断） | 部品 | — | — | #232・#233・#235 | `intervention/i49zzzzz_p0b10.py` | 7766 |
| 155 | P0-B の続き: 自然な短い場面で、答えに必要な 2 行を両方拾えるか（I49zzzzz 段 9 の続き、1 場面の手順の検算） | — | — | — | #239・#243 | `intervention/i49zzzzz_p0b11.py` | 7798 |
| 156 | P0-B の続き: 最初に見つけた行から、離れた根拠へ戻れるか（I49zzzzz 段 9 の続き、1 場面の開発用診断） | 部品 | 開発 | — | #246・#247 | `intervention/i49zzzzz_p0b12.py` | 7828 |
| 157 | P0-B の続き: 2 行目で同じ物を名詞で呼ぶ版と「それ」で呼ぶ版で、根拠を拾えるか（I49zzzzz 段 9 の続き、1 場面の開発用診断） | 部品 | 開発 | — | #249・#250・#251 | `intervention/i49zzzzz_p0b13.py` | 7858 |
| 158 | P0-B の続き: まだ分からない事を尋ね直すと、離れた根拠に届くか（I49zzzzz 段 9 の続き、人が第二段の問いを組んだ開発診断） | 部品 | 開発 | — | #253・#254 | `intervention/i49zzzzz_p0b14.py` | 7889 |
| 159 | P0-B の続き: 未知の道具の場面で、問いに要る関係が検索で残ったかを盲検で点検する（I49zzzzz 段 9 の続き、1 場面の盲検） | — | — | — | #258・#259・#260・#262・#257 | `intervention/i49zzzzz_p0b15.py` | 7922 |
| 160 | P0-B の続き: 見つけた行の前後を読むだけで、用途の根拠に届くか（I49zzzzz 段 9 の続き、条件を見た後の追試・開発診断） | 部品 | 開発 | — | #262・#263 | `intervention/i49zzzzz_p0b16.py` | 7963 |
| 161 | P0-B の続き: 操作と効果の間に一言を挟むと、前後 1 行は効果に届かなくなるか（I49zzzzz 段 9 の続き、未見の場面の対で位置の効果を検算） | — | 初見 | — | #265・#266・#263・#268・#262 | `intervention/i49zzzzz_p0b17.py` | 7994 |
| 162 | P0-B の続き: 場所を示す修飾を外した問いの言い換えで、効果の行は予算に残るか（I49zzzzz 段 9 の続き、既知資料への事後診断） | 部品 | — | — | #268・#269 | `intervention/i49zzzzz_p0b18.py` | 8030 |
| 163 | P0-B の続き: 似て非なる答えの対で、目的と結果を問う二問に平らな上位 3 行は何を返すか（I49zzzzz 段 9 の続き、札を伏せた 1 対） | — | — | — | #271・#272・#273・#274・#276 | `intervention/i49zzzzz_p0b19.py` | 8059 |
| 164 | P0-B の続き: 未見の出来事を予測するための過去の事例の検索で、関係が同じ事例と語が似るだけの事例のどちらが先に返るか（I49zzzzz 段 9 の続き、札を伏せた 1 対） | — | 初見 | — | #276・#277・#278・#279・#281 | `intervention/i49zzzzz_p0b20.py` | 8096 |
| 165 | P0-B の続き: 過去の例が無ければ分からない合成課題で、事例の選択と、選んだ記録からの結果の受け渡しを分ける（I49zzzzz 段 9 の続き、1 対の合成課題） | — | — | — | #281・#282・#284 | `intervention/i49zzzzz_p0b21.py` | 8134 |
| 166 | P0-B の続き: 出来事の中の照応を外から渡すと、別の物・別の名前の経験を関係で引けるか（I49zzzzz 段 9 の続き、上限診断） | 部品 | — | — | #284・#287 | `intervention/i49zzzzz_p0b22.py` | 8166 |
| 167 | P0-B の続き: 個体 ID の代わりに本文の名詞句をそのまま渡すと、166 節と同じ算式は何を選ぶか（I49zzzzz 段 9 の続き、開発診断。この系列の区切り） | 部品 | 開発 | — | #287・#288 | `intervention/i49zzzzz_p0b23.py` | 8198 |
| 168 | P0-B の続き: 持ち主の行だけを替えた 3 版で、取得行と、取得行から人が答えられる事は分かれるか（I49zzzzz 段 9 の続き、開発用診断） | 部品 | 開発 | — | #303・#306・#307 | `intervention/i49zzzzz_p0b24.py` | 8228 |
| 169 | P0-B の続き: 対象に合う部分を人が渡した時、今の採点器で 3 つの答えの候補を区別できるか（I49zzzzz 段 9 の続き、診断） | 部品 | — | — | #309・#311・#312 | `intervention/i49zzzzz_p0b25.py` | 8260 |
| 170 | P0-B の続き: 111 節の抜き出し器で、2 つの候補それぞれから掛かる先の述語を引くと、問いの述語に届く候補が 1 つに決まるか（I49zzzzz 段 9 の続き、外側の診断） | 部品 | — | — | #314・#316・#317 | `intervention/i49zzzzz_p0b26.py` | 8295 |
| 171 | P0-B の続き: 170 節の 1 つ目の節の接続の言い方だけを替えると、問いの述語は節の頭に残るか（I49zzzzz 段 9 の続き、外側の診断。この題材の語形の追試の区切り） | 部品 | 開発 | — | #319・#320 | `intervention/i49zzzzz_p0b27.py` | 8325 |
| 172 | P0-B の続き: 別の書き手・別の題材の短い会話で、届ける物・相手・予定を問うと、上位 2 行・4 行に何が返るか（I49zzzzz 段 9 の続き、公開の 1 問診断） | 部品 | — | — | #322・#323 | `intervention/i49zzzzz_p0b28.py` | 8354 |
| 173 | P0-B の続き: 近傍取得の 2 条件を固定して、直前の発話が別件に成る別の会話に 1 回だけ当てる（I49zzzzz 段 9 の続き、公開の 1 問診断） | 部品 | — | — | #327・#328 | `intervention/i49zzzzz_p0b29.py` | 8381 |
| 174 | P0-B の続き: 173 節の会話で、156 節の二段のまま予定の行の本文で引き直すと、物の行・宛先の行へ戻れるか（I49zzzzz 段 9 の続き、公開の 1 問診断） | 部品 | — | — | #330・#331 | `intervention/i49zzzzz_p0b30.py` | 8408 |
| 175 | P0-B の続き: 173 節の会話を、114 節の開いている問いの板にそのまま読ませ、答え待ちを引き継げるか（I49zzzzz 段 9 の続き、公開の 1 問診断） | 部品 | — | — | #333・#334 | `intervention/i49zzzzz_p0b31.py` | 8437 |
| 176 | P0-B の続き: run150 の 1 会話で、話し手への呼び掛けの位置だけを替えると、板が選ぶ名前は入れ替わるか（I49zzzzz 段 9 の続き、公開の 1 例の対照） | — | — | — | #346・#345・#347 | `intervention/i49zzzzz_p0b32.py` | 8465 |
| 177 | P0-B の続き: run153・run154 の対の会話で、板の答えと日誌の答えを例ごとに並べる（I49zzzzz 段 9 の続き、既読資料の開発診断） | 部品 | 開発 | — | #351・#352 | `intervention/i49zzzzz_p0b33.py`<br>`tools/i49zzzzz_p0b33_run.py` | 8492 |
| 178 | P0-B の続き: run153・run154 の対の会話で、文の波で日誌と返事を比べた答えと従来の答えを並べる（I49zzzzz 段 9 の続き、既読資料の開発診断） | 部品 | 開発 | — | #358・#359 | `intervention/i49zzzzz_p0b34.py`<br>`tools/i49zzzzz_p0b34_run.py` | 8526 |
| 179 | P0-B の続き: 波が断定した両方に通る版に、既存の聞き返し部品を繋ぐ（I49zzzzz 段 9 の続き、既読資料の会話例） | — | — | — | #361・#362 | `intervention/i49zzzzz_p0b35.py`<br>`tools/i49zzzzz_p0b35_run.py` | 8555 |
| 180 | P0-B の続き: 179 節の聞き返しの入口は、明確な返事にも聞き返すか（I49zzzzz 段 9 の続き、既読資料の開発診断） | 部品 | 開発 | — | #364・#365 | `intervention/i49zzzzz_p0b35.py` | 8580 |
| 181 | P0-B の続き: 二通りの波が一致したら進み、割れたら一度尋ねる案を、保存済み出力で机上に数え直す（I49zzzzz 段 9 の続き、既読資料の開発用の目安） | — | 開発 | — | #367・#368 | `intervention/i49zzzzz_p0b36.py`<br>`tools/i49zzzzz_p0b36_run.py` | 8606 |
| 182 | P0-B の続き: 聞き返しの後、作業名を言わない返事で用件に戻れるか（I49zzzzz 段 9 の続き、既読資料の会話例） | — | — | — | #370・#371・#363 | `intervention/i49zzzzz_p0b35.py`<br>`tools/i49zzzzz_p0b35_run.py` | 8635 |
| 183 | P0-B の続き: 聞き返し直後の三つの返事を、日誌照合と波 2 方式に並べて渡す（I49zzzzz 段 9 の続き、既読資料の会話例） | — | — | — | #373・#374・#370 | `intervention/i49zzzzz_p0b37.py`<br>`tools/i49zzzzz_p0b37_run.py` | 8660 |
| 184 | P0-B の続き: 主語は同じで、尋ねる関係だけを替えた 4 文の対照（I49zzzzz 段 9 の続き、既読資料の会話例） | — | — | — | #380・#381 | — | 8687 |
| 185 | P0-B の続き: 別の書き手（Claude）の 6 文で、聞き返し後の返事を同じ方式で測る（I49zzzzz 段 9 の続き、既読資料の会話例） | — | — | — | #383・#385・#380・#384・#382・#386 | — | 8716 |
| 186 | P0-B の続き: 集団を指す一語だけを置き換えて、作業2 寄りの偏りを分ける（I49zzzzz 段 9 の続き、既読資料の小さな診断） | 部品 | — | — | #388・#389 | — | 8753 |
| 187 | P0-B の続き: 波の初期選択を、休止中の振り返りに後報 3 種で渡す（I49zzzzz 段 9 の続き、既読資料の小さな対照） | — | — | 「試験側が」 | #393・#394 | `intervention/i49zzzzz_p0b40.py`<br>`tools/i49zzzzz_p0b40_run.py` | 8782 |
| 188 | P0-B の続き: 「言い間違いの訂正」と「別件の追加」を、既存の部品がどこまで分けられるか（机上の対応表、測定なし） | — | — | 「試験側が」 | #396 | — | 8818 |
| 189 | P0-B の続き: 既存の「未確認」の記録で、宛先が未確定の発話を残せるか（机上の照合、測定なし） | — | — | 「作成者の札」・「試験側が」 | #398 | `intervention/i49zzzzz_pipeline.py` | 8836 |
| 190 | P0-B の続き: 136 節の作例で、同じ後報を二つの部品に通して並べられるか（入力の確認、測定なし） | — | — | — | #400 | `intervention/i49zzzzz_pipeline.py` | 8859 |
| 191 | P0-B の続き: 同じ後報を、用件の候補と記録の候補へ別々に当てて並べる（架空資料、観測経路の確認） | 部品 | 開発 | — | #402・#403 | `intervention/i49zzzzz_p0b41.py`<br>`tools/i49zzzzz_p0b41_run.py` | 8873 |
| 192 | P0-B の続き: 宛先を保留した後報に、一度だけ聞き返した返答を当てる（架空資料、191 節の追試） | — | 開発 | — | #405・#406 | — | 8901 |

## 193〜219 節: 試験環境の会話段・章読み・窓口・観測器・役割と出来事の照合

| 節 | 題（記録の見出しの写し） | 入口か部品 | 初見か開発 | 渡した情報（本文の語） | 掲示板 | 部品・道具 | 行 |
|---|---|---|---|---|---|---|---|
| 193 | 試験環境「栞」の会話段: 計測器の受け入れと、予備の 8 会話（架空資料、作り手 2 人、性能の推定には使わない） | — | 開発 | — | #413・#417・#419 | `intervention/i49zzzzz_shiori.py`<br>`tools/i49zzzzz_shiori_run.py` | 8929 |
| 194 | 試験環境「栞」の会話段: 予備 60 本の追加 52 本（架空資料、作り手 2 人、性能の推定には使わない） | — | 開発 | — | #424・#425・#426・#427 | — | 8991 |
| 195 | 栞の診断二つ: 宛先の外れの二文字と、聞き返しの診断枠（架空資料、性能の推定には使わない） | 部品 | 開発 | — | #431・#432・#434・#435 | — | 9020 |
| 196 | 栞の章読み段 v0.1: 開発用の短編 S01 で、章の順次入力・指定位置の出力・再開を一巡する（架空資料、長編の性能は推定しない） | — | 開発 | — | #437・#438・#440 | — | 9047 |
| 197 | 栞の窓口 v0.2: 開発用の短編 S02 で、上位 3・順位順の追加・前後からの追加を比べる（架空資料、性能の推定には使わない） | — | 開発 | 「試験側が」 | #446・#448・#449 | `tools/i49zzzzz_shiori_chapter_run.py` | 9077 |
| 198 | 栞の窓口 v0.2: 二文の位置だけを入れ替えた対 S03N/F で、追加の二つのやり方を比べる（架空資料、性能の推定には使わない） | — | 開発 | — | #451・#452・#449 | — | 9104 |
| 199 | 栞の窓口 v0.3: 生の点を残し、明かす文だけを言い換えた S03F2 で B が拾えるかを見る（架空資料、開発後の対照、未知作品の成績に入れない） | — | 開発 | — | #454・#455 | — | 9130 |
| 200 | 栞の選択の段: 入出力の契約 v0.1 と、既存の部品で埋まる欄（架空資料、ことゆいの回答は未接続） | — | 開発 | — | #457・#459 | `intervention/i49zzzzz_shiori_select.py` | 9158 |
| 201 | 栞の観測器 v0.1: 「誰が誰に何をしたか」の 3 例を既存の解析に通し、取り出せる物と未接続の所を分ける（架空の例、観測だけ） | — | — | — | #459 | — | 9200 |
| 202 | 栞の観測器 v0.2: 鍵にするとき落ちる情報を語の表で残し、入れ替え・語順違い・行き先の「に」を並べる（架空の例、観測だけ） | — | — | — | #461 | — | 9242 |
| 203 | 栞の観測器 v0.2: 同じ 5 本文に「渡したのは誰」と「受け取ったのは誰」を当て、既存の欄で表せる差と、学ぶ必要がありそうな対応を分ける（架空の例、観測だけ） | — | — | — | #463 | — | 9302 |
| 204 | 栞: 二つの叙述の間の役割の対応を、経験の対から数えられるか（既存の入口の確認と、参考の共起集計。架空の例） | — | — | 「試験側が」 | #465・#446 | — | 9340 |
| 205 | 栞・役割の数 v0.1: 経験の対の数を保存して未使用の文へ支持数を読み出す、5 条件の参考比較（架空の例、栞の中だけ） | — | — | 「試験側が」・「明示して渡」 | #467・#468 | — | 9397 |
| 206 | 栞の問いからの仮配線 v0.1: 役割を手渡さず、問いの「誰」の係り方から鍵を取って、凍結した表へ読み出す（架空の例、栞の中だけ） | — | — | 「試験側が」 | #470・#471 | — | 9451 |
| 207 | 栞の問いからの仮配線 v0.1 の対照: 渡した物・否定・予定を変えた 4 本文で、支持が出来事の成立を区別するか（架空の例、栞の中だけ） | — | — | — | #473・#476 | — | 9490 |
| 208 | 栞・属性の表 v0.1 の N/T 比較: 架空の 4 場面×3 問で、柄と時点を人物へ結ぶ枠がどこまで届くか（試験側の枠、栞の中だけ） | — | — | 「試験側が」 | #474・#479・#480 | — | 9533 |
| 209 | 栞・属性の表 v0.1 の参考対照 K3b: 昼の文の省略と参照を試験側が解消すると、昼の行は結べるが、回想に昼が混ざる（架空の例、栞の中だけ） | — | — | 「試験側が」 | #482・#483 | — | 9591 |
| 210 | 栞・仮番号の対照 v0.1: 試験側が切り出した二つの出来事に仮番号を付けても、後報の照合は番号なしと同じ（使い捨ての試験状態、架空の例） | — | — | 「試験側が」 | #475・#486・#487 | — | 9637 |
| 211 | 栞・番号の結び v0.1: 状況の鍵に番号の波を結んでも、後報からの読み出しは基準の「出典照合 → 付番表」と同じ向きで、交差の揺れが乗るだけ（使い捨ての試験状態、架空の例） | — | — | 「試験側が」 | #489・#491・#492 | — | 9689 |
| 212 | 栞・番号の結び v0.2 の対称性の点検: 同じ文を二つの出典に置くと、B0 は厳密に同点、W は番号由来の偏りが残る（使い捨ての試験状態、架空の例） | — | — | — | #494・#495 | — | 9746 |
| 213 | 出来事が実際に起きたかの入口: 物・否定・予定は語の表には係り先つきで見えるが、支持にも状況波の印にも届かない（既存の出力を 1 回、架空の例） | — | — | — | #497・#498 | — | 9790 |
| 214 | 栞・述語の読み出し v0.1: 否定がどの出来事に掛かるかは、動詞ごとの行に位置つきで出る。現行の機構は自力では答えない（観察だけ、架空の例） | 部品 | — | — | #500・#501 | — | 9844 |
| 215 | 栞・出来事の照合 v0.1: 役割付きの照合は、語の同じ逆向きの出来事を分けて、根拠の行を単独 1 位にする。該当なしは順位だけでは出ない（試験側の仮の窓口、架空の例） | — | — | — | #503・#504 | — | 9905 |
| 216 | 栞・出来事の照合 v0.1 を受け手から述べた文へ: 意味の通る文は役割付きで取り落とし、逆向きの文が単独 1 位になる（試験側の仮の窓口、架空の例） | — | — | — | #506・#507・#504 | — | 9957 |
| 217 | 栞・向き付き対応の当て v0.1: 凍結した C の表は、受け手から述べた文の n と物にだけ発火し、動詞の違う対照には発火しない（試験側の仮の窓口、架空の例） | — | — | — | #509・#510 | — | 9995 |
| 218 | 栞・向き付き対応の当て v0.1 で送り主の 2×2: 問いの主語が「が」の時だけ、送り主の支持が甲に戻る（試験側の仮の窓口、架空の例） | — | — | — | #512・#513 | — | 10043 |
| 219 | 栞: 既存の開発用 24 文の一例を、述語の読み出しと出来事の照合へ渡す（入口と出口の確かめ、新しいコードなし） | — | 開発 | — | #515・#516・#518 | — | 10080 |

## 220〜228 節: 200 問の状況波あり／なし・返事の対象を選ぶ・属性で選ぶ

| 節 | 題（記録の見出しの写し） | 入口か部品 | 初見か開発 | 渡した情報（本文の語） | 掲示板 | 部品・道具 | 行 |
|---|---|---|---|---|---|---|---|
| 220 | 200 問の状況波あり／なし v0.1: 返答の行の波で宛先を当てると、別の人への返答の誤確定が 50 から 11 に減る（架空資料、試験側の比べ） | — | 開発 | — | #522・#523・#524 | — | 10147 |
| 221 | 前提と仮定の小さな観察: 今ある三つの読み出しでは、返事によって「決まった」だけが選んで変わる出力は得られない（架空の例、観察だけ） | 部品 | — | — | #528・#529・#530 | — | 10200 |
| 222 | 返事の対象を選ぶ: 返事の行の波で二つの提案から選ぶと 20/24。字面が重なる対象は全部当たり、重ならない対象は半分（架空の例、試験側の補助あり） | — | — | — | #532・#533 | — | 10270 |
| 223 | 属性で対象を選ぶ比べ v0.1: 語板の属性をそのまま足すと 16/24。言い換えで指した品は当たるが、人のクラスの数に引かれて別の所が外れる。全語平均を引くと下がる（架空の例、試験側の補助あり） | — | — | — | #535・#537・#539 | — | 10330 |
| 224 | 人物の入れ替え 4 件: 全帯の足し合わせは、品の種類よりも「人として読まれた名」の側を選ぶ。品を入れ替えても選ぶ行は動かない（架空の例、反証の小試験） | — | — | — | #541・#542 | — | 10400 |
| 225 | 行全体と参照語だけの比べ（診断用）: 答えた人の語が人のクラスを持たない材料では、行全体でも品の交差が出た。名の語は語板に項目が無く、名の手掛かりは判定できない（架空の例、試験側の補助あり） | 部品 | — | 「試験側が」 | #544・#545 | — | 10455 |
| 226 | 主語 1 語だけを替える対照: 返事の主語を人のクラスを持たない語に替えると、人の寄与差が消え、選択が品の入れ替えに追随した（架空の例） | — | — | — | #547・#548 | — | 10517 |
| 227 | 提案の選択と否定の読みを同じ件で並べる観察: 二つの信号は別々の部品の中で 4/4 読めるが、合わせる欄が無く、否定の返事も確定として出る（架空の例、試験側の補助あり、観察だけ） | 部品 | — | — | #550・#553・#551・#552 | — | 10567 |
| 228 | 二段の会話と述語二つの返事: 現行版は 0/6・0/4。肯否の照合 v0.2 は、同じ問いが本文の追加で出典付きの肯定に変わる所だけ通り、問いの言い方と主題の解析で残りは入口が閉じた（架空の例） | — | — | — | #559・#561・#565・#563・#564・#566 | — | 10607 |

## 229〜242 節: 問いの入口（肯否・物の場所・担い手）と、読み出しの診断

| 節 | 題（記録の見出しの写し） | 入口か部品 | 初見か開発 | 渡した情報（本文の語） | 掲示板 | 部品・道具 | 行 |
|---|---|---|---|---|---|---|---|
| 229 | 問いの入口 v0.1: 通常の入口の回答の欄で、同じ問いが「保留」から「出典付きの肯定」に変わる 1 対が読めた。別人の行は保留のまま。疑問の語の問いは未接続（架空の例） | 通常入口 | — | — | #569・#572 | — | 10660 |
| 230 | 物の現在地: 通常の入口の回答の欄で、置いた場所 → 運んだ先 の更新が出典付きで読め、人だけが動いた文の地名は採らなかった（架空の例、3 件） | 通常入口 | — | — | #574・#577 | — | 10707 |
| 231 | 物の現在地の反例 4 件: 予測どおり 3 件で外れた。当たった 1 件も、外れた 1 件と出力が全項目で同じだった（架空の例、直していない） | — | — | — | #579・#580 | — | 10751 |
| 232 | 配置した時点の担い手: 規則の行と出来事の行を場所の句で結び、通常の入口の回答の欄で 2/2 読めた。第 2 段の一致は、後の行を見ていないだけの一致（架空の例） | 通常入口 | — | — | #579・#582 | — | 10791 |
| 233 | 元の 6 件の一括と、時点の比較: 同じ版の 1 回で 6 件とも形は出た。「置いた時点」と「いま」の対は 0/1、適用の対象でない物は誤確定した（架空の例、直していない） | — | — | — | #584・#585 | — | 10841 |
| 234 | 別の題材（器の印・中身・担い手の配置の交換）: 凍結した入口は 7 件とも保留。入口の 1 か所で止まり、その先にも未接続が 3 か所並んでいた（架空の例、直していない） | — | — | — | #559・#584・#587 | — | 10888 |
| 235 | 新しい 200 問を凍結した入口で 1 回: 妥当な回答 0、誤確定 34、全件保留の基準（100）に対して保留の正解は 75。届かないだけでなく、問いの型を取り違えて答えた（直していない） | — | — | — | #560・#589・#590・#593 | — | 10922 |
| 236 | 関係を人が与えた時の読み出しの比べ: 付け直す仮付与と状況の板は 10 件で全件一致。差を作ったのは方式の名ではなく、付け直すかどうかと、個体に結ぶか語に結ぶかだった（補助付き診断） | 部品 | — | — | #559・#589・#593・#594 | — | 10976 |
| 237 | 工程の題材（何で作ったか）: 凍結した入口は 3 件とも保留。既存の述語の行からは「出来事と、その手段の名詞」の一辺だけが位置付きで読め、入れ替えにも追随した。対象の品までの辺 3 本は無い（新しい実装なし） | — | — | — | #559・#596・#597 | — | 11018 |
| 238 | 工程の題材で欠けた辺を人が与える: 辺 4 本がそろえば対象から手段までたどれた。修飾の形で 1 本を自動に替えると、反例で過剰に結んだ（補助付き診断） | 部品 | — | — | #598・#599・#600 | — | 11069 |
| 239 | 指示の語の指し先: 候補が 1 つの文だけ決まり、補助は 1 本外せた。指差しで指し先が入れ替わる対は 0/1、1 つの言及が 2 つの個体を指す文は誤確定した（直していない） | — | — | — | #603・#604 | — | 11120 |
| 240 | 指差しで指し先を選ぶ方式: 決まりを先に固定し、未使用の対照 4 件で、入れ替わる対の両方を分け、言及だけ・無関係の指差しでは保留した（試験部品。この枝は一区切り） | 部品 | — | — | #606・#608・#607・#609 | — | 11175 |
| 241 | 独立した書き手の 3 会話を通常の入口で 1 回: 18 回答とも保留。後半を足しても回答は変わらず、入口の最初の部品は発話を 1 つも候補にしなかった（直していない） | 通常入口 | — | 「試験側が」 | #606・#608・#611・#612・#614 | — | 11216 |
| 242 | 発話の書式だけを変えた対: 引用の記号を付けると候補が戻り、4 条件とも確定に回った。確定した答えは返事の中身ではなく、問いの側の発話そのものだった（直していない） | — | — | — | #616・#617・#614・#619 | — | 11292 |

## 243〜734 節: 最小の認知循環の完成試験と、思考の波の経路

| 節 | 題（記録の見出しの写し） | 入口か部品 | 初見か開発 | 渡した情報（本文の語） | 掲示板 | 部品・道具 | 行 |
|---|---|---|---|---|---|---|---|
| 243 | 物の場所の読み出しを「受けた時に保存」と「問いで読む」に分ける（下準備。出力は変えない） | — | — | — | #622・#623 | `intervention/i49zzzzz_shiori_where.py` | 11357 |
| 244 | 最小の認知循環の完成試験 v1 の初回の基準測定: 問いの前の状態は診断の欄で見えたが、保留・選好・引用の読み分け・未見例への利用は出なかった。入口は 29 回中 19 回、前の発話の文字列を回答にした（直していない） | 部品 | 初見 | — | #622・#625・#626・#623 | `tools/i49zzzzz_cycle_run.py` | 11395 |
| 245 | 思考の波の経路 v0.1: 昔の内面の器を「受けた時に保存する」経路に繋ぐと、割れた報告で保留し、別の話者の報告で選好が出て、待つと薄れた。引用は見分けない（試験部品、開発比べ） | 部品 | 開発 | — | #628 | `intervention/i49a_inner_vessel.py`<br>`intervention/i49zzzzz_think_wave.py` | 11468 |
| 246 | 問いの入口 v0.4: 旧欄の結果を「返事の宛先」へ移すと、質問の丸写しと別の品の報告を返す回答は消えた。割れた報告を最後の行で断定する点は入口に出たまま残る（通常入口、開発比べ） | 通常入口 | 開発 | — | #631・#632 | `intervention/i49zzzzz_situation_front.py` | 11526 |
| 247 | 出どころの読み v0.1: 報告のすぐ前の行から「誰が確かめた事か」を読み、出どころごとに 1 回だけ数えると、引用・伝言の 6 件は割れのまま、自分で確かめた 4 件だけ選好が出た。話者の人数で数える対照は 12 件とも選好（試験部品、開発対照） | 部品 | 開発 | 「試験側が」 | #631・#634 | `intervention/i49zzzzz_source_wave.py`<br>`tools/i49zzzzz_source_wave_run.py` | 11576 |
| 248 | 問いの入口 v0.5: 思考の波と出どころの読みを入口に繋ぐと、割れた報告は保留に成り、自分で確かめた報告が加わった時だけ答え、引用・伝言では答えなく成った。従来答えられた場所の問いは壊れなかった（通常入口、開発比べ） | 通常入口 | 開発 | — | #635・#636 | `intervention/i49zzzzz_situation_front.py` | 11639 |
| 249 | 問いの入口 v0.6: 会話の間、状態を持ち越す。待たなければ作り直しと同じ答えで、待つと選好が薄れて保留に戻った（通常入口、開発比べ） | 通常入口 | 開発 | — | #638 | `intervention/i49zzzzz_situation_front.py`<br>`tools/i49zzzzz_front_talk_run.py` | 11695 |
| 250 | 問いの入口 v0.7: 保留したら一度だけ聞き返し、返事から出どころが読めれば答えに進む。本人の否定で票を取り下げ、取り下げ済みの引用と食い違う伝聞は数えない（通常入口、参照試験、開発比べ、作り物の場面） | 通常入口・部品 | 開発 | — | #638・#636 | `intervention/i49zzzzz_source_wave.py`<br>`tools/i49zzzzz_front_ask_run.py` | 11728 |
| 251 | 問いの入口 v0.8（試し）: 聞き返しの返事を「次の 1 行」でなく、返事の宛先で決める（通常入口、参照試験、開発比べ、作り物の場面） | 通常入口・部品 | 開発 | — | #640 | — | 11783 |
| 252 | 文で答える v0.1（試し）: 場所の回答を、昔の形の部品で 1 文に組む（通常入口の後段、開発比べ、作り物の場面） | 通常入口 | 開発 | — | #640 | `intervention/i49zzy_form.py`<br>`intervention/i49zzzzz_say.py`<br>`tools/i49zzzzz_talk_script_run.py` | 11820 |
| 253 | 出どころの経験 v0.1（試し）: 割れた保留が後で決着した時だけ、言った人ごとの支持・反証を残し、次の割れた保留に並べる（通常入口の横の欄、開発比べ、作り物の場面） | 通常入口 | 開発 | — | #640 | `intervention/i49zzzzz_source_exp.py` | 11845 |
| 254 | 問いの入口 v0.9: 過去の診断の部品を入口につなぐ（提案への返事・辿り・指示の語）。文で答える v0.2（通常入口、開発比べ、作り物の場面） | 通常入口・部品 | 開発 | — | #642 | `intervention/i49zzzzz_front_join.py` | 11884 |
| 255 | 小さな認知循環 v0.1: 今ある部品を 1 本につないで、読む・矛盾に気づく・聞き返す・判断する・経験を残す・翌日に使う を通す（通常入口の上、開発用の試験、作り物の場面） | 通常入口 | 開発 | — | #645 | `intervention/i49zzzzz_small_loop.py`<br>`tools/i49zzzzz_small_loop_run.py` | 11944 |
| 256 | 研究担当の既存の材料 5 つを入口 v0.9 で再走: 回答・出所・保留の理由は v0.5 と全問同じ。今日足した 提案への返事・辿り は 1 件も動かなかった（通常入口、既存材料の再走、未見の確認ではない） | 通常入口 | 初見 | — | #647 | — | 11985 |
| 257 | 覗き口 v0.1（デバッグ用の印を 12 点）と、提案への返事が 261 問で動かなかった訳の数え: 193 問は疑問の語の問い、10 問は既に肯否で答えた問い、58 問は「提案の行が無い」（既存の出力の数え直しと部品の足し。新しい測定ではない） | — | — | — | — | `intervention/i49zzzzz_probe.py` | 12020 |
| 258 | 覗き口で数えた、はい・いいえの問い 58 問が止まる所: 56 問は本文に疑問の形の述語が 1 つも無く、提案への返事はそもそも動けない。止まっている訳は、問いと本文で名詞が合わない 33、同じ原形の述語が無い 25（通常入口、既存材料の再走、診断の数え、未見の確認ではない） | 通常入口・部品 | 初見 | — | #650・#649 | — | 12062 |
| 259 | 覗き口で数えた「名詞が合わない」33 問: 全部が名詞 1 つの欠けで、21 問ではその名詞が本文の別の述語に付いている（同じ動詞の行では省かれている形）。12 問は本文のどの述語にも付いていない（通常入口、既存材料の再走、診断の数え、未見の確認ではない） | 通常入口・部品 | 初見 | — | #652 | — | 12118 |
| 260 | 読み聞かせの観測 v0.1: 青空文庫の 3 作品（1464 行）を 1 行ずつ読ませた。行の 21% が場所の報告として波に入ったが、同じ物の 2 度目の報告は 1 割で、当たり 0・外れ 47。経験は「語り手の反証 16」だけが残り、学びに成っていない（未知の文章での最初の観測。採点ではない。独立した試験の代わりにはしない） | — | — | — | #655 | `tools/i49zzzzz_read_aloud_run.py` | 12162 |
| 261 | 研究担当の 7 例（移動・同時点の食い違い・時点不明）を今の版に通した: 出どころと根拠の行は取れるが、時点は取れず、時を表す語が物や場所の名に紛れ込む。移動は読めず、7 例のうち 4 例は割れにも成らず最初の場所をそのまま答えた。支持 0 の訳は「第 3 の場所で決着した」だった（開発用の観測。期待つきの例。採点ではない。未見の確認ではない） | — | 初見・開発 | — | #657・#658 | — | 12215 |
| 262 | 読み聞かせの観測 v0.2（同じ場所の再観測も比べに入れる）: 再観測は 1464 行で 3 件だけ（当たり 2、予想なし 1）。当たりを数えられる様にしても、当たり 2 対 外れ 47 で、様子は変わらない（260 節と同じ材料の再走。数え方だけ別の版。採点ではない） | — | — | — | #657・#660 | — | 12283 |
| 263 | 責任者の問い「学びの中で、正しい・誤り・その間をどう調整しているか（Softmax の √dk に当たる物は在るか）」: コードを読んだ答えと、票の数え。割れの幅は固定の 0.5 票で票の数に合わせる調整は無いが、今までの材料では 1 つの物に集まる票が最大 3 で、その弱さはまだ表に出ていない（既存の材料の再走、診断の数え。採点ではない） | 部品 | — | — | #662・#631 | — | 12313 |
| 264 | 独立した試験 T8 の 1 本目（別の書き手の新作、1 回だけ）: 小さな認知循環は 3 分岐とも一周しなかった。読む・判断するまでは通り、聞き返しの返事・経験を残す・翌日に使う、の 3 段が通らなかった（独立した試験。ただし題材は 1 つで、3 分岐は独立 3 例と数えない。意味の評価は研究担当） | — | — | — | #666・#667・#668 | `tools/i49zzzzz_small_loop_run.py` | 12366 |
| 265 | T8 の 1 本目の意味評価（研究担当）と、2 行目の報告が落ちた段の診断: 落ちたのは経験や判断の段ではなく、行から「物の名詞」を取り出す段。11 行のうち通過 7、物の名詞が付かない 3、場所の行として拾えない 1（開発用の診断。T8 の入力は以後 診断用の材料。採点ではない） | 部品 | 開発 | — | #669・#670・#671・#668 | — | 12409 |
| 266 | 「直しの小さな輪」v0.1 の固定点（測る前に書く。開発用の試し。独立した試験ではない）: 本物の文を 1 か所崩し、語板が「今ある語をどれだけ意外に思うか」で場所を当て、埋め直して元と比べる | — | 開発 | — | — | — | 12450 |
| 267 | 「直しの小さな輪」v0.1 の結果: 崩した場所は、語板が今ある語を意外に思う度合いだけで、当てずっぽうの 3 倍近く当たる（1 位 63.0%、目安 22.8%）。しかし崩していない文の 91.5% でも「怪しい間」の選びは今ある語と違い、直すかどうかは決められない。通しで元に戻った文は 27.0%（開発用の試し。試しの文は使い古しの取りおきで、独立した試験ではない。固定点は 266 節・掲示板 #673） | — | 開発 | — | #673 | — | 12498 |
| 268 | 直しの小さな輪 v0.1 の追加の数え: 「直すべき文かどうか」は、文の中のいちばん低い確からしさだけでは分けきれない（崩した文の方が低い組は 0.66、語の入れ替えで 0.62。0.5 が分けられない、1.0 が完全）。崩していない文でも 3 割は確からしさが 0 に張り付いていて、そこで重なる（開発用。267 節の出力の読み直しだけで、新しい実行は無い。固定点は掲示板 #675、結果 #676） | — | 開発 | — | #675・#676・#665 | — | 12552 |
| 269 | 直しの小さな輪の追加の数え 2 と、268 節の読みの訂正: 順位や点の差で数えても「直すべき文か」は同じくらいしか分けられない（0.65〜0.66）。268 節で「確からしさが 0 に張り付く害」と読んだのは誤りで、0 の文は、どこかの間の今ある語が語板の手持ちに無い（「その他」）文だった（開発用。固定点は掲示板 #677、結果 #678） | — | 開発 | — | #677・#678 | — | 12581 |
| 270 | 直しの小さな輪の追加の数え 3: 語板の手持ちに無い語（「その他」）を含む文を除くと、「直すべき文か」は詰め物の替えで 0.85、語の入れ替えで 0.75 まで分けられる（除く前は 0.66・0.62）。分けられなかった主な理由は、手持ちの外の語だった（開発用。out_b.json の読み直しだけ。固定点は掲示板 #679、結果 #680） | — | 開発 | — | #679・#680 | — | 12613 |
| 271 | 直しの小さな輪 v0.2 の数え: 語板の手持ちに無い語の間を「分からない間」として違和感から外すと、文を 1 つも除かずに、崩れた場所の 1 位は 80.5%（v0.1 は同じ数え方で 65.2%）、崩れた文と崩れていない文を分ける割合は 0.84（v0.1 は 0.66）に成った（開発用。out_b.json の読み直しだけ。固定点は掲示板 #681、結果 #682） | — | 開発 | — | #681・#682 | — | 12639 |
| 272 | 直しの小さな輪の、丸めない値での数え直し: 271 節の数はほとんど変わらない。崩れた場所の 1 位は v0.1 の 63.0% から v0.2 の 80.8% へ、文を分ける割合は 0.66 から 0.84 へ。271 節の「差のうち約 2 点は丸めの分」という申告は当たっていなかった（開発用。固定点は掲示板 #683、結果 #684） | — | 開発 | — | #683・#684 | — | 12673 |
| 273 | 準備の 2 つ（読み直しだけ）: 違和感の値の分布と、逆順・長さ別の過去の数。違和感がごく強い所（確からしさが 100 万分の 1 より下）には、崩していない文は 1.0% しか無く、崩した文は 39.6% 在る。「まず確かな所だけ直す」境の候補が、手で置かずに見えた（開発用。固定点は掲示板 #688、結果 #689） | — | 開発 | — | #688・#689 | — | 12694 |
| 274 | 読み落としの追跡 v0.1（覗き口に 3 つの点を足す。計装だけ。開発用） | — | 開発 | — | #692 | `intervention/i49zzzzz_trace.py` | 12743 |
| 275 | 読み落としの追跡の最初の確認（開発用）と v0.2 | — | 開発 | — | #695・#696・#692 | — | 12770 |
| 276 | 読み落としの追跡 v0.2 での見直し（開発用）: 落ちた行の物は、述語が掛かる先の名詞だった | — | 開発 | — | #697・#698・#699・#669 | — | 12811 |
| 277 | 連体の先の名詞を「仮候補」として記録する診断（追跡 v0.3）の固定点（開発用。測る前に書いた） | 部品 | 開発 | — | #700 | — | 12842 |
| 278 | 連体の先の仮候補の診断の結果（追跡 v0.3、開発用）と、276 節の読みの訂正 | 部品 | 開発 | — | #703・#704・#702 | — | 12862 |
| 279 | 同じ場所を 2 つと読む件の下調べと、場所の連なりを比べる診断（追跡 v0.4）の固定点（開発用。測る前に書いた） | 部品 | 開発 | — | #700・#705 | — | 12900 |
| 280 | 場所の連なりを比べる診断の結果（追跡 v0.4、開発用） | 部品 | 開発 | — | #706・#707 | — | 12929 |
| 281 | 部分一致と名詞の欠落の下調べ（既に在る印を読んだだけ。開発用）と追跡 v0.5 | — | 開発 | — | #700・#705 | — | 12957 |
| 282 | 場所の対照 4 対の固定点（研究担当 #708、開発用。測る前に書いた）と、長い文の説明の訂正 | — | 開発 | — | #708・#694 | — | 12982 |
| 283 | 場所の対照 4 対の結果（追跡 v0.5、開発用）: 今の入口は 9 条件とも同じ保留に成り、連なりの形だけでは「内側」と「隣」を分けられない | — | 開発 | — | #709・#710・#708 | — | 13021 |
| 284 | 研究担当 #711 の決めと、次の 2 つの診断の固定点（追跡 v0.6、開発用。測る前に書いた） | 部品 | 開発 | — | #711 | — | 13056 |
| 285 | 付かない名詞の診断と、物の名の対照 4 つの結果（追跡 v0.6、開発用） | 部品 | 開発 | — | #712・#713・#711 | — | 13093 |
| 286 | 文の波の次元だけを替える穴埋めの比べ（案 B）の固定点（開発用。測る前に書いた） | — | 開発 | — | #694・#711 | — | 13149 |
| 287 | 「1 行足すと答えが変わり、前に言えた事は保てるか」の対（研究担当 #714）の固定点（開発用。測る前に書いた） | — | 開発 | — | #714 | — | 13174 |
| 288 | 「1 行足すと答えが変わり、前に言えた事は保てるか」の対の結果（追跡 v0.6、開発用） | — | 開発 | — | #715・#716・#714 | — | 13196 |
| 289 | 文の波の次元だけを替える穴埋めの比べ（案 B）の結果（開発用）: 8,192 を 4,096 にしても、順位が動いた間は 4,663 のうち 10 | — | 開発 | — | #717・#718 | — | 13226 |
| 290 | 修飾の動詞だけが違う 2 つの物の対（研究担当 #719）の固定点（開発用。測る前に書いた） | — | 開発 | — | #719 | — | 13262 |
| 291 | 修飾の動詞だけが違う 2 つの物の対の結果（開発用）: 4 条件とも後の行の場所を断定。期待と合う 2、誤った断定 2、見分けた 0 | — | 開発 | — | #720・#721 | — | 13284 |
| 292 | 修飾を残す比較（研究担当 #723）の部品と固定点（開発用。測る前に書いた） | — | 開発 | — | #723 | — | 13311 |
| 293 | 修飾を残す比較の結果（開発用）: 対照 3 つとも期待どおり。現行は 7 条件のうち誤った断定 4、修飾を残す側は 0 | — | 開発 | — | #724・#725 | — | 13349 |
| 294 | 文の波で物の出現どうしの近さを見る観測（研究担当 #726）の固定点（開発用。測る前に書いた） | — | 開発 | — | #726 | — | 13385 |
| 295 | 文の波で物の出現どうしの近さを見る観測の結果（開発用、観測だけ）: 今の単位では A と B の近さは完全に同じ。入口の 2 つの版も A と B を分けない | — | 開発 | — | #727・#728 | — | 13416 |
| 296 | 近さの差 0.09 が何に敏感かの切り分け（研究担当 #729）の固定点（開発用、観測だけ。測る前に書いた） | — | 開発 | — | #729 | — | 13464 |
| 297 | 近さの差 0.09 の切り分けの結果（開発用、観測だけ）: 差はほぼ全部、引いた架空の文の入れ替わりから。296 節の訂正 1 つ | — | 開発 | — | #730・#731・#729 | — | 13489 |
| 298 | 指示の語の欄を記録に写す切り替えと、A・B の観測の固定点（研究担当 #733、開発用、観測だけ。測る前に書いた） | — | 開発 | — | #733・#726 | — | 13520 |
| 299 | 指示の語の欄の観測の結果（開発用、観測だけ）: A の 2 文目は 1 文目の言及に決定、B の 2 文目は検出なし。3 文目への対応は欄からは確かめられない | — | 開発 | — | #734・#735・#733 | — | 13543 |
| 300 | 場所の無い行を後の対象の選択へ渡す道は在るか（研究担当 #736 への答え。読んだだけ、新しく測っていない） | — | — | — | #736・#737・#561・#563・#565・#503・#284・#287 ほか | — | 13574 |
| 301 | 出来事の控え v0.1（研究担当 #738）の部品と固定点（開発用の切り替え。測る前に書いた） | — | 開発 | — | #738・#726 | `intervention/i49zzzzz_event_note.py` | 13597 |
| 302 | 出来事の控え v0.1 の結果（開発用）: A は 3 文目 → 2 文目 → 1 文目の経路を質問の前に復元。B は 2 文目で不明。対照は成り立たない。回答は変わらない | — | 開発 | — | #739・#740・#738 | — | 13628 |
| 303 | 経路を場所の読み出しに使う比較（研究担当 #741）の部品と固定点（開発用。測る前に書いた） | — | 開発 | — | #741 | — | 13664 |
| 304 | 経路を場所の読み出しに使う比較の結果（開発用）: A だけ、つないで初めて回答が変わった。記録の欄の抜けが 1 つ（直しと、欄を読むための再走の固定点） | — | 開発 | — | #742・#743・#741 | — | 13690 |
| 305 | 使った経路の欄の読み直し（再取得）と、今期の締め（開発用） | — | 開発 | — | #745・#746・#744・#723・#702 | — | 13730 |
| 306 | 経験の持ち越し口の確認（読むだけ、測定なし） | — | — | — | #747・#749・#750・#748・#744 | — | 13766 |
| 307 | 持ち越す値・書き込みの時点・読み出し先の対応（設計、読むだけ、測定なし） | — | — | — | #753・#749・#752 | — | 13790 |
| 308 | 文字の雲 v0.1: 文字の式で「数で学ぶ雲」を 3 回試した（開発用の小さな計算。入口・循環・語板には未接続） | — | 開発 | — | — | `intervention/i49zzzzz_moji_cloud.py`<br>`tools/i49zzzzz_moji_cloud_run.py` | 13835 |
| 309 | 小さな BOT の入口 v0.1 と、達成の状況の表 | — | — | — | — | `intervention/kotoyui_bot.py`<br>`tools/kotoyui_bot_cli.py` | 13887 |
| 310 | 小さな BOT の入口 v0.2: 口と中身（核）を分け、名前で差し替えられる形にした | — | — | — | — | — | 13901 |
| 311 | 読み合い v0.1 の道具と固定点（開発用。LLM 2 役 + 確かめ役と、ことゆいで文章を読み合う最小の試し） | — | 開発 | — | — | `intervention/kotoyui_yomiai.py`<br>`tools/kotoyui_yomiai_run.py` | 13914 |
| 312 | 読み合い v0.1 の最初の 1 回（開発用）: 最後まで流れたが、2 体の答えは 6 問とも同じ文で、割れも聞き返しも経験も 0 | — | 開発 | — | #757 | — | 13936 |
| 313 | 言い直しの効きを比べる道具と固定点（研究担当 #758 の依頼、開発用） | — | 開発 | — | #758 | `tools/kotoyui_restate_run.py` | 13972 |
| 314 | 言い直しの効きの比べの結果（研究担当 #758、開発用）: 予定の条件だけ、言い直しを挟むと現在地が合った。ただし予定の意味は言い直しで落ちた | — | 開発 | — | #758・#760 | — | 13990 |
| 315 | 読み合い v0.2: 渡した行ごとの「拾えたか」と、聞き手の見え方を分ける切り替え（開発用）と、固定点 | — | 開発 | — | — | `intervention/kotoyui_yomiai.py` | 14014 |
| 316 | 研究担当 #762 への対応: 出来事を保つ読み手の指示で、言い直しの比べをもう 1 回（固定点）。読み合いの A・B は後に回す | — | — | — | #762 | `tools/kotoyui_restate_run.py` | 14033 |
| 317 | 出来事を保つ読み手の指示での言い直しの比べの結果（研究担当 #762、開発用）: 予定は残ったが、言い直しではなく写しになり、ことゆいの答えは単独と同じに戻った | — | 開発 | — | #762・#763 | — | 14052 |
| 318 | 読み合いの再取得（315 節 A、研究担当 #765、開発用）: 312 節と全部同じ。渡した行は 10 行とも拾えていた | — | 開発 | — | #765・#766・#768 | — | 14072 |
| 319 | 小さな BOT の入口 v0.3: 割れた時に、場所の候補を割合付きで並べる（責任者 12/12、開発用）と、「波を何割か残す」の過去の試し | — | 開発 | — | #753 | — | 14101 |
| 320 | 時刻の刻みの波 v0.1: 素数の周期の波で「いつの報告か」を結ぶ（責任者 12/12、開発用）と、固定点 | — | 開発 | — | — | `intervention/i49zzzzz_time_clock.py` | 14113 |
| 321 | 時刻の刻みの波 v0.2: 日の素数を選び直す（開発用）と、固定点 | — | 開発 | — | — | — | 14152 |
| 322 | 時刻の刻みの波 v0.3: 行の刻み 1 本で日をまたぐ（責任者 12/12、開発用）と、固定点 | — | 開発 | — | — | — | 14181 |
| 323 | 時刻の刻みの波 v0.4: 目の粗さを、速い波と倍音で比べる（責任者 12/12、開発用）と、固定点 | — | 開発 | — | — | — | 14209 |
| 324 | 時刻の核 v0.1: 語り（状況）だけを時刻の刻みの波に入れ、日をまたいで持ち越す（研究担当 #775、開発用）と、固定点 | — | 開発 | — | #775 | `intervention/kotoyui_time_core.py` | 14245 |
| 325 | 代名詞（PRON）に成る品名と、指し先の無い代名詞の対照（研究担当 #778、開発用） | — | 開発 | — | #778・#779 | — | 14287 |
| 326 | 問いの側に代名詞（PRON）を足す診断用の切り替え（研究担当 #781、開発用）と、固定点 | 部品 | 開発 | — | #781 | `tools/kotoyui_pron_switch_run.py` | 14309 |
| 327 | 単独の代名詞を指す側に数える切り替え（研究担当 #784・#786、開発用、観測だけ）と、固定点 | — | 開発 | — | #784・#786・#785・#787 | `tools/kotoyui_alone_pron_run.py` | 14344 |
| 328 | 時刻の核の診断口: 外から与えた時点で、刻みの波と整数の所在を比べる（研究担当 #789、開発用）と、固定点 | 部品 | 開発 | — | #789・#790 | `tools/kotoyui_time_point_run.py` | 14391 |
| 329 | 虚部の符号で前後を分ける読み（研究担当 #792、開発用の診断）と、固定点 | 部品 | 開発 | — | #792・#793 | — | 14436 |
| 330 | 同じ場所への再訪で、重ねた虚部の符号が前後を混ぜるか（研究担当 #795、開発用の反証例）と、固定点 | — | 開発 | — | #795・#796・#798 | — | 14484 |
| 331 | 読み合い v0.3: A の記録を写して、聞き手の見え方だけを変える B 固定（研究担当 #798・#800、開発用）と、固定点 | — | 開発 | — | #798・#800・#801 | — | 14539 |
| 332 | B 固定の再取得: 写した問いを、聞き手の見る物が空でも使う（研究担当 #803、開発用）と、固定点 | — | 開発 | — | #803・#804・#806 | — | 14590 |
| 333 | 予定・否定の最小の動詞の対: 語りの行が場所の報告に入るかと、解析に何が残っているか（自主、研究担当 #806 の次の候補、開発用、観測だけ）と、固定点 | — | 開発 | — | #806・#808・#809 | `tools/kotoyui_plan_neg_run.py` | 14644 |
| 334 | 係り方（acl）だけで場所の報告を落とす別集計と、完了の対照 2 行（研究担当 #811、開発用、観測だけ）と、固定点 | — | 開発 | — | #811・#812 | — | 14686 |
| 335 | 外側の名詞が文の根の時だけ落とす別集計 2 と、「望んだ」「忘れた」の対照（研究担当 #814、開発用、観測だけ。この系列の一区切り）と、固定点 | — | 開発 | — | #814・#815 | — | 14726 |
| 336 | 出来事に付く印が、どの段まで届いて使われているかの一覧（研究担当 #817、既存の記録とコードを読んだだけ。新しく測っていない） | — | — | — | #817 | — | 14770 |
| 337 | 語りの疑問は時刻の核の報告に入るか（研究担当 #819 の観測候補、336 節の未確かめ、開発用、観測だけ）と、固定点 | — | 開発 | — | #819・#820 | — | 14784 |
| 338 | 保存した出来事と、現在地の根拠への使用を別欄で読む表（研究担当 #819・#822、333〜337 節の記録を読んだだけ。新しく測っていない） | — | — | — | #819・#822 | — | 14818 |
| 339 | 今と「さっき」の所在を読み分けられるか（研究担当 #836 の依頼、現行版の通常入口、開発用、観測だけ）と、固定点 | 通常入口 | 開発 | — | #836 | `tools/kotoyui_time_order_run.py` | 14839 |
| 340 | 時点の表現を物の候補から除いて別欄に残せるか（研究担当 #840、339 節の続き、観測だけ）と、固定点 | — | — | — | #840 | `tools/kotoyui_time_mark_run.py` | 14876 |
| 341 | 時点の札の取り違えを短い対照で数える（研究担当 #843、340 節の続き、観測だけ）と、固定点 | — | — | — | #843 | `tools/kotoyui_time_mark2_run.py` | 14910 |
| 342 | 文の全部の語から「副詞可能・の で係る語なし」で時点を拾う（研究担当 #846、341 節の続き、観測だけ）と、固定点 | — | — | — | #846 | `tools/kotoyui_time_mark3_run.py` | 14954 |
| 343 | 文から拾った時点と問いの時点を対応付ける診断（研究担当 #849、342 節の続き、観測だけ）と、固定点 | 部品 | — | — | #849 | `tools/kotoyui_time_match_run.py` | 14994 |
| 344 | 印の無い報告を「今」の根拠にできるか（研究担当 #852、343 節の続き、診断、観測だけ）と、固定点 | 部品 | — | — | #852 | `tools/kotoyui_time_now_run.py` | 15033 |
| 345 | 過去形の語りと無印の予定で、何が「今」の候補に残るか（研究担当 #855、344 節の決まりのまま、反証、観測だけ）と、固定点 | — | — | — | #855 | `tools/kotoyui_time_now_run.py` | 15073 |
| 346 | 「今」の所在の組み合わせの読み（研究担当 #857・#858、344・345 節の 8 条件の再取得と反証 1 つ、道具の中だけの診断）と、固定点 | 部品 | — | — | #857・#858 | `tools/kotoyui_time_combo_run.py` | 15109 |
| 347 | 時間の枠の受け継ぎの診断（研究担当 #861、実行済みの出来事だけ、道具の中だけ）と、固定点 | 部品 | — | — | #861 | `tools/kotoyui_time_frame_run.py` | 15145 |
| 348 | 振り返り: 今と過去の所在を読む流れ（339〜347 節、研究担当 #864 の区切り方、新しく測っていない） | — | — | — | #864 | — | 15184 |
| 349 | 基準を尋ねた経験の対照 P / E / C（研究担当 #868・#871、責任者 12/12 23:01 の方針、道具の中だけ、開発用の比較 1 回）と、固定点 | — | 開発 | — | #868・#871 | `tools/kotoyui_word_base_core.py`<br>`tools/kotoyui_word_base_run.py` | 15207 |
| 350 | BOT の節目の比較: 直前版の核と候補版の核を、経験が空の同じ初期条件で比べる（研究担当 #869・#874、開発用、1 回）と、固定点 | — | 開発 | — | #869・#874 | `tools/kotoyui_bot_compare_run.py` | 15249 |
| 351 | 読み合いの節目の比較: 同じ抜粋・同じ写しで、直前版の核と候補版の核（研究担当 #871・#874、開発用、1 回ずつ）と、固定点 | — | 開発 | — | #871・#874・#877 | `tools/kotoyui_yomiai_run.py` | 15285 |
| 352 | 前の行に基準が在る「中」の反証の対（研究担当 #879、349 節の P/E/C と同じ保存状態から、観測だけ）と、固定点 | — | — | — | #879 | `tools/kotoyui_word_base_run.py` | 15321 |
| 353 | 前の行の「何を開けるよう求めたか」は、既存の出来事の控えで読めているか（研究担当 #882、観測だけ、答え・経験は変えない）と、固定点 | — | — | — | #882・#738・#879 | `tools/kotoyui_word_base_note_run.py` | 15357 |
| 354 | 解析の口 v0.1: GiNZA をいずれ置き換える為の互換の口と控え（責任者 12/13、動きは変えない。測っていない） | — | — | — | — | `intervention/kotoyui_parser.py`<br>`tools/i49zzzzz_shiori_run.py`<br>`tools/kotoyui_parser_run.py` | 15389 |
| 355 | 前の行からの補いと、自発の聞き返しの基準を現行の BOT で取る（研究担当 #893、開発用、観測だけ）と、固定点 | — | 開発 | — | #893・#900 | `tools/kotoyui_bot_compare_run.py` | 15417 |
| 356 | 355 節の 10 例で、既存の出来事の控えは前の行の名詞を拾えているか（研究担当 #893 の「失敗時の切り分け」、観測だけ）と、固定点 | — | — | — | #893・#901 | `tools/kotoyui_word_base_note_run.py` | 15465 |
| 357 | 基準の候補を「直接のみ」と「一段追加」で比べる（研究担当 #904、観測だけ）と、固定点 | — | — | — | #904・#903・#905 | `tools/kotoyui_base_candidate_run.py` | 15501 |
| 358 | 聞き返しの経験を持つ核に、前の行の候補を渡す（研究担当 #907、道具の中だけ、開発用の比較）と、固定点 | — | 開発 | — | #907・#908 | `tools/kotoyui_prev_base_core.py`<br>`tools/kotoyui_prev_base_run.py` | 15546 |
| 359 | 聞き返しへの返事を取り込み、その場で答え直し、候補の形の経験を翌日読み出す（研究担当 #910、道具の中だけ、開発用の比較）と、固定点 | — | 開発 | — | #910・#911 | `tools/kotoyui_prev_base_core.py`<br>`tools/kotoyui_base_learn_run.py` | 15610 |
| 360 | 候補の選び方を 3 通りで比べる（研究担当 #913、診断、道具の中だけ）と、固定点 | 部品 | — | — | #913・#914 | `tools/kotoyui_prev_base_core.py`<br>`tools/kotoyui_base_choose_run.py` | 15684 |
| 361 | 行を渡した直後に、不足は内部で観測できるか（研究担当 #916、観測だけ、道具の中だけ）と、固定点 | — | — | — | #916・#917 | `tools/kotoyui_after_line_run.py` | 15739 |
| 362 | 開いた問いを今日の状態に置く口の有無を比べる（研究担当 #919、道具の中だけ、開発用の比較）と、固定点 | — | 開発 | — | #919・#920 | `tools/kotoyui_open_question_core.py`<br>`tools/kotoyui_open_question_run.py` | 15801 |
| 363 | 解消した開いた問いを、候補の形の経験へ渡す（研究担当 #922、道具の中だけ、開発用の比較）と、固定点 | — | 開発 | — | #922・#923 | `tools/kotoyui_open_question_core.py`<br>`tools/kotoyui_open_relation_run.py` | 15857 |
| 364 | 関係の経験を 2〜3 件にした時の支持の差（研究担当 #925、道具の中だけ、開発用の診断 1 回）と、固定点 | 部品 | 開発 | — | #925・#926・#922 | `tools/kotoyui_open_relation_more_run.py` | 15908 |
| 365 | 開いた問いに、別の主語や話題の切り替えを含む返事が来た時（研究担当 #922 の次回用・#928、道具の中だけ、開発用の比較）と、固定点 | — | 開発 | — | #922・#928・#929 | `tools/kotoyui_open_subject_run.py` | 15961 |
| 366 | 基準の名に 357 節の句の取り方を使う（研究担当 #931、道具の中だけ、開発用の比較）と、固定点 | — | 開発 | — | #931・#924・#930・#932 | `tools/kotoyui_open_question_core.py`<br>`tools/kotoyui_open_subject_run.py` | 16003 |
| 367 | 話題の切り替えの後の補いと、誤った結び付きが経験に残るか（研究担当 #931・#934、道具の中だけ、開発用の比較）と、固定点 | — | 開発 | — | #931・#934・#922・#935 | `tools/kotoyui_open_subject_run.py` | 16032 |
| 368 | 結び先の対照 A・B・C（研究担当 #937、道具の中だけ、開発用の比較）と、固定点 | — | 開発 | — | #937・#938・#931 | `tools/kotoyui_open_question_core.py`<br>`tools/kotoyui_open_subject_run.py` | 16078 |
| 369 | 話題を移す行・二つ続く話題の行・指す語の行で、A と C を比べる（研究担当 #940、道具の中だけ、開発用の比較）と、固定点 | — | 開発 | — | #940・#941 | `tools/kotoyui_open_subject_run.py` | 16126 |
| 370 | 後から名指しされた名と、話題の行の控えの役割の対応を読み出す（研究担当 #943、道具の中だけ、読み出しだけ）と、固定点 | — | — | — | #943・#936・#944 | `tools/kotoyui_role_readout_run.py` | 16169 |
| 371 | 名指しされた名の助詞と、二つの品の出た順の交差集計（研究担当 #946、370 節の数え直しだけ） | — | — | — | #946・#947・#948・#945 | — | 16208 |
| 372 | 話を移す行の後の省略文に、開いた問いがどう当たるか（研究担当 #947・#948・#952、道具の中だけ、開発用の観測 1 回）と、固定点 | — | 開発 | — | #947・#948・#952・#951・#953・#954 | `tools/kotoyui_elision_run.py` | 16232 |
| 373 | 答え直しの根拠を、問いの主語と開いた問いの対象の照合を通った解消だけにする比較（研究担当 #956、道具の中だけ、比較 1 回）と、固定点 | — | — | — | #956・#957 | `tools/kotoyui_open_question_core.py`<br>`tools/kotoyui_elision_run.py` | 16277 |
| 374 | 確かめの問いで品の名が返った 6 件と、残る 10 件の分かれ目の読み出し（研究担当 #959、道具の中だけ、観測 1 回）と、固定点 | — | — | — | #959・#960 | `tools/kotoyui_elision_run.py` | 16325 |
| 375 | 波の解析 v0.1: GiNZA を先生に例を覚え、候補を 40 まで持つ最初の形（責任者 12/14、測る前の固定点） | — | — | — | — | `intervention/kotoyui_wave_parser.py`<br>`tools/kotoyui_wave_parser_run.py` | 16356 |
| 376 | 波の解析 v0.2: 札ごとにいちばん近い例だけを支持にする（375 節の次の一手、測る前の固定点） | — | — | — | — | — | 16394 |
| 377 | 縛りの見直し（責任者 12/14 16:04〜16:13）: 学んだ状態は保存して良い、測定の条件はその回だけ | — | — | — | — | `intervention/kotoyui_bot.py` | 16423 |
| 378 | 語板の本体の、学んだ状態の保存と読み込み v0.1（377 節の次の作業、`intervention/kotoyui_board_state.py`） | — | — | — | — | `intervention/kotoyui_board_state.py` | 16450 |
| 379 | 同じ物の 3 回の移動を、行の順を入れ替えて渡した時の読み出し（研究担当 #972・#976 の G、`tools/kotoyui_move_order_run.py`、測る前の固定点） | — | — | — | #972・#976・#981 | `tools/kotoyui_move_order_run.py` | 16488 |
| 380 | 時点の語を、品詞に関わらず行の名として渡すと、時点の問いはどう変わるか（研究担当 #985、自主の小さな比較、道具の中だけ、測る前の固定点） | — | — | — | #985・#986・#987・#989 | — | 16558 |
| 381 | 問いの票を「新しさ」と「問いの語との重なり」に分けて読む（研究担当 #989、道具の中だけ、測る前の固定点） | — | — | — | #989・#992・#990 | — | 16615 |
| 382 | 行に無い語の票を「聞いていない」という候補に置いて読み直す（自主、381 節の出力の読み直し、新しい測定ではない、固定点） | — | — | — | #994・#996・#995 | — | 16682 |
| 383 | 同じ時点に 2 回動く話と、予定の行（研究担当 #991・#995・#998、381 節の見方で 1 回、測る前の固定点） | — | — | — | #991・#995・#998 | — | 16748 |
| 384 | 11 月の土台をつないだ核と元の核の横並べ（研究担当 #1010・#1014、設計担当の試作、開発用の比較）と、固定点 | — | 開発 | — | #1010・#1014・#1016 | `intervention/i49_foundation.py` | 16793 |
| 385 | 明示の文を決着として語板へ渡す口（研究担当 #1018 の (2)、開発用の比較）と、固定点 | — | 開発 | — | #1018・#1020 | — | 16831 |
| 386 | 所在の記録を、薄れで読むか時点で読むか（研究担当 #1022 の (a)、責任者の案、開発用の比較）と、固定点 | — | 開発 | — | #1022・#1024 | `tools/kotoyui_decay_or_time_run.py` | 16870 |
| 387 | 問いの時点までの最後の記録を読めるか（研究担当 #1026 の (ii)、開発用の比較）と、固定点 | — | 開発 | — | #1026・#1027 | `tools/kotoyui_decay_or_time_run.py` | 16920 |
| 388 | 刻みの波の虚部の符号は、どこまで前後を示すか（研究担当 #1029、開発用の点検）と、固定点 | — | 開発 | — | #1029・#1030 | `tools/kotoyui_sign_range_run.py` | 16958 |
| 389 | 戻した記録を足した時、近さで読む今の形と「問いより後を除いた最後」を比べる（研究担当 #1032）と、固定点 | — | — | — | #1032・#1033 | `tools/kotoyui_decay_or_time_run.py` | 16999 |
| 390 | 近さの読みを記録ごとの寄与に分ける（研究担当 #1035 の (1)）と、固定点 | — | — | — | #1035・#1036 | `tools/kotoyui_decay_or_time_run.py` | 17040 |
| 391 | 文から出来事の日を取り出す入口は、今の解析でどこまで取れるか（研究担当 #1038）と、固定点 | — | — | — | #1038・#1025・#1039 | `tools/kotoyui_day_entry_run.py` | 17083 |
| 392 | 言い方を替えた日の句を、今の解析と問いの入口はどう残すか（研究担当 #1041）と、固定点 | — | — | — | #1041・#1042 | `tools/kotoyui_day_entry_run.py` | 17120 |
| 393 | 時の欄 v0.1（形の観測と基準の候補まで）を作り、言い方の例と対照で読む（研究担当 #1046）と、固定点 | — | — | — | #1046・#1044・#1047 | `intervention/i49_time_slot.py`<br>`tools/kotoyui_time_slot_run.py` | 17162 |
| 394 | 時の欄を最小の認知循環の入口の横に置き、欄が記録まで届くかを確かめる（研究担当 #1049）と、固定点 | — | — | — | #1049・#1050 | `intervention/i49zzzzz_small_loop.py`<br>`tools/kotoyui_time_slot_loop_run.py` | 17207 |
| 395 | 問いの中の「移した」を基準の条件として残す（研究担当 #1052）と、固定点 | — | — | — | #1052・#1053 | `intervention/i49_time_slot.py`<br>`tools/kotoyui_time_cond_run.py` | 17245 |
| 396 | 「時のみ」の句を入口の場所の候補から外す比較は、既存の例に対象が無い（研究担当 #1055、事前の分類） | — | — | — | #1055 | — | 17283 |
| 397 | 役の経験 v0.1: 時か場所かの確認の出典を、時の欄の句の横に並べる（研究担当 #1057・#1059）と、固定点 | — | — | — | #1057・#1059・#1058 | `intervention/i49_role_exp.py`<br>`tools/kotoyui_role_exp_run.py` | 17302 |
| 398 | 役の経験 v0.1 の結果（397 節の固定点 #1060） | — | — | — | #1060 | — | 17323 |
| 399 | 返事の語順で場所の句の数が残るか（研究担当 #1062）と、固定点 | — | — | — | #1062 | `tools/kotoyui_role_word_order_run.py` | 17365 |
| 400 | 返事の語順の結果（399 節の固定点 #1063） | — | — | — | #1063・#1062 | — | 17384 |
| 401 | 形の単位と頭だけの単位の比べ（研究担当 #1065、診断）と、固定点 | 部品 | — | — | #1065・#1064 | `intervention/i49_role_exp.py`<br>`tools/kotoyui_role_head_only_run.py` | 17417 |
| 402 | 頭だけの単位の比べの結果（401 節の固定点 #1066） | — | — | — | #1066 | — | 17438 |
| 403 | 訂正と移動を分ける入口（研究担当 #1068、既存の部品の読み出しと設計）と、固定点 | — | — | — | #1068・#1021 | `tools/kotoyui_correction_entry_run.py` | 17464 |
| 404 | 訂正と移動の入口の結果（403 節の固定点 #1069） | — | — | — | #1069 | — | 17485 |
| 405 | 所在の記録の表 v0.1: 訂正と移動を、明示して渡した情報で分ける（研究担当 #1071）と、固定点 | — | — | 「明示して渡」 | #1071・#1068 | `intervention/i49_place_ledger.py`<br>`tools/kotoyui_place_ledger_run.py` | 17514 |
| 406 | 所在の記録の表 v0.1 の結果（405 節の固定点 #1072） | — | — | 「明示して渡」 | #1072 | — | 17535 |
| 407 | 入口から所在の記録の表へ v0.1（研究担当 #1074）と、固定点 | — | — | 「試験側が」 | #1074・#1031 | `intervention/i49_ledger_entry.py`<br>`tools/kotoyui_ledger_entry_run.py` | 17559 |
| 408 | 入口から表への小試験の結果（407 節の固定点 #1075） | — | — | — | #1075 | — | 17580 |
| 409 | 入口から表へ v0.1 を別の題材で確かめる（研究担当 #1077）と、固定点 | — | — | — | #1077 | `tools/kotoyui_ledger_entry_other_run.py` | 17610 |
| 410 | 別の題材での結果（409 節の固定点 #1078） | — | — | — | #1078・#1031 | — | 17633 |
| 411 | 先の場所の語だけを置き換えた写し（研究担当 #1080）と、固定点 | — | — | — | #1080 | `tools/kotoyui_ledger_entry_swap_run.py` | 17670 |
| 412 | 先の場所の語を置き換えた結果（411 節の固定点 #1081） | — | — | — | #1081・#1080 | — | 17689 |
| 413 | 元の場所の語も置き換えた写し（研究担当 #1083）と、固定点 | — | — | — | #1083 | `tools/kotoyui_ledger_entry_swap_run.py` | 17731 |
| 414 | 元の場所の語も置き換えた結果（413 節の固定点 #1084） | — | — | — | #1084・#1083 | — | 17749 |
| 415 | 移動の述語の枠: 意向・否定・引用・伝言（研究担当 #1086）と、固定点 | — | — | — | #1086 | `tools/kotoyui_report_frame_run.py` | 17771 |
| 416 | 移動の述語の枠の結果（415 節の固定点 #1087） | — | — | — | #1087 | — | 17792 |
| 417 | 主な述語に直接付く否定（入口から表へ v0.2、研究担当 #1089）と、固定点 | — | — | — | #1089 | `intervention/i49_ledger_entry.py`<br>`tools/kotoyui_negation_run.py` | 17816 |
| 418 | 主な述語の否定の結果（417 節の固定点 #1090） | — | — | — | #1090 | — | 17833 |
| 419 | 否定の言い方を広げて v0.2 の効く範囲を見る（研究担当 #1092）と、固定点 | — | — | — | #1092 | `intervention/i49_ledger_entry.py`<br>`tools/kotoyui_negation_forms_run.py` | 17861 |
| 420 | 否定の言い方を広げた結果（419 節の固定点 #1093） | — | — | — | #1093 | — | 17882 |
| 421 | 報告の出典を横に残す読み出し（研究担当 #1095）と、固定点 | — | — | — | #1095・#1088 | `tools/kotoyui_report_source_run.py` | 17912 |
| 422 | 報告の出典を横に残した結果（421 節の固定点 #1096） | — | — | — | #1096 | — | 17932 |
| 423 | 報告の出典の並べ方を分けて見る（研究担当 #1098）と、固定点 | — | — | — | #1098 | `tools/kotoyui_report_display_run.py` | 17962 |
| 424 | 報告の出典の並べ方を分けた結果（423 節の固定点 #1099） | — | — | — | #1099 | — | 17981 |
| 425 | 道の形の混ぜ過ぎと分け過ぎ（研究担当 #1101）と、固定点 | — | — | — | #1101 | `tools/kotoyui_report_shape_run.py` | 18004 |
| 426 | 道の形の混ぜ過ぎと分け過ぎの結果（425 節の固定点 #1102） | — | — | — | #1102 | — | 18024 |
| 427 | ③ の測り直し: 時の語から「に」を外す（研究担当 #1104）と、固定点 | — | — | — | #1104 | `tools/kotoyui_report_shape_run.py` | 18057 |
| 428 | ③ の測り直しの結果（427 節の固定点 #1105） | — | — | — | #1105・#1104 | — | 18073 |
| 429 | 記憶の読み直し: 所在の表の保存口の確認と設計（研究担当 #1107） | — | — | — | #1107・#1073 | `intervention/i49_place_ledger.py`<br>`intervention/kotoyui_board_state.py` | 18107 |
| 430 | 所在の表の保存口（所在の記録の表 v0.2）と読み直しの比べ（研究担当 #1109）と、固定点 | — | — | — | #1109 | `intervention/i49_place_ledger.py`<br>`tools/kotoyui_ledger_reload_run.py` | 18132 |
| 431 | 所在の表の読み直しの結果（430 節の固定点 #1110） | — | — | — | #1110 | — | 18154 |
| 432 | 保存した語板と所在の表を同じ問いに当てられるか: 段ごとの確かめ（研究担当 #1112） | — | — | — | #1112・#1104 | — | 18179 |
| 433 | 保存した語板を読み、時点の無い問いの点を所在の表の横の参考欄に置く（研究担当 #1114）と、固定点 | — | — | — | #1114 | `tools/kotoyui_board_ledger_ref_run.py` | 18197 |
| 434 | 保存した語板と所在の表の参考欄の結果（433 節の固定点 #1115） | — | — | — | #1115・#1104 | — | 18219 |
| 435 | 時の欄と報告の経路を、別々に作ったまま同じ文・述語に照らす（研究担当 #1117）と、固定点 | — | — | — | #1117 | `tools/kotoyui_time_source_run.py` | 18254 |
| 436 | 時の欄と報告の経路の照らしの結果（435 節の固定点 #1120） | — | — | — | #1120・#1104 | — | 18270 |
| 437 | 10 行の所在と日付の位置（研究担当 #1122、責任者の提案から）と、固定点 | — | — | — | #1122 | `tools/kotoyui_place_time_position_run.py` | 18299 |
| 438 | 10 行の所在と日付の位置の結果（437 節の固定点 #1123） | — | — | — | #1123 | — | 18322 |
| 439 | 日付の形の変種と保留の仮集計（研究担当 #1125、438 節の候補（1））と、固定点 | — | — | — | #1125 | `tools/kotoyui_date_form_variants_run.py` | 18378 |
| 440 | 日付の形の変種と保留の仮集計の結果（439 節の固定点 #1126） | — | — | — | #1126・#1125 | — | 18415 |
| 441 | 入れ物の語の置き場所の 9 文と 23日目 の観測（研究担当 #1128、440 節の候補（1））と、固定点 | — | — | — | #1128 | `tools/kotoyui_container_word_run.py` | 18473 |
| 442 | 入れ物の語の置き場所の結果（441 節の固定点 #1129） | — | — | — | #1129・#1128 | — | 18504 |
| 443 | 部分的に読めた時の答えと聞き返し（研究担当 #1131、442 節の候補（1））と、固定点 | — | — | — | #1131 | `tools/kotoyui_partial_answer_run.py` | 18550 |
| 444 | 部分的に読めた時の答えと聞き返しの結果（443 節の固定点 #1132） | — | — | — | #1132 | — | 18595 |
| 445 | 再確認の候補の選び方の比べ（研究担当 #1134、444 節の候補（1））と、固定点 | — | — | — | #1134 | `tools/kotoyui_candidate_order_run.py` | 18637 |
| 446 | 再確認の候補の選び方の結果（445 節の固定点 #1135） | — | — | — | #1135 | — | 18672 |
| 447 | 所在の表の不足を開いた問いへ渡す口の設計メモ（研究担当 #1137、446 節の候補（2）、文書だけ） | — | — | — | #1137 | `tools/kotoyui_open_question_core.py`<br>`tools/kotoyui_prev_base_core.py`<br>`tools/kotoyui_word_base_core.py`<br>`intervention/i49_place_ledger.py`<br>ほか | 18711 |
| 448 | 447 節の設計メモへの追記（研究担当 #1139、文書だけ） | — | — | — | #1139 | — | 18760 |
| 449 | 200 行の文章で崩れ方を測る（研究担当 #1153、測る側の提案 #1151）と、固定点 | — | — | — | #1153・#1151・#1152・#1154 | `tools/kotoyui_station_run.py` | 18770 |
| 450 | 200 行の文章の崩れ方の結果（449 節の固定点 #1155） | — | — | — | #1155・#1156・#1153 | — | 18799 |
| 451 | 旧土台と保存した語板の、入るもの・残るもの・出るものと観測口（研究担当 #1153 の後半、文書だけ） | — | — | — | #1153 | `intervention/i49_foundation.py`<br>`intervention/i48_wave_board.py` | 18851 |
| 452 | 200 行の結果の仮集計: 明示の語の一致の前後で再確認の候補がどう減るか（研究担当 #1158 の（2）、開発用）と、固定点 | — | 開発 | — | #1158 | `tools/kotoyui_station_tally_run.py` | 18892 |
| 453 | 200 行の結果の仮集計の結果（452 節の固定点 #1160） | — | — | — | #1160・#1158・#1162 | — | 18916 |
| 454 | 200 行を保存した語板の横で読み、行ごとの揺れが困難の行と重なるか（研究担当 #1162、451 節の候補（1））と、固定点 | — | — | — | #1162 | `tools/kotoyui_station_board_run.py` | 18959 |
| 455 | 200 行と保存した語板の揺れの結果（454 節の固定点 #1163） | — | — | — | #1163・#1165 | — | 18986 |
| 456 | 455 節の出力の読み直し: 上位 6 行の数え直しと、間の数をそろえた比べ（研究担当 #1165）と、固定点 | — | — | — | #1165 | `tools/kotoyui_station_board_tally_run.py` | 19043 |
| 457 | 455 節の出力の読み直しの結果（456 節の固定点 #1166） | — | — | — | #1166・#1165 | — | 19063 |
| 458 | 絞った行だけを読み直す模擬（研究担当 #1168 の次期（1）、453 節の候補（1））と、固定点 | — | — | — | #1168・#1165 | `tools/kotoyui_station_reread_run.py` | 19100 |
| 459 | 絞った行だけを読み直す模擬の結果（458 節の固定点 #1176） | — | — | — | #1176 | — | 19124 |
| 460 | 欠けた欄だけを聞き返し、開いた問いの口へ渡す設計（研究担当 #1180、459 節の候補（2）、文書だけ） | — | — | — | #1180・#1146 | — | 19171 |
| 461 | 欠けた欄の聞き返しを台本で渡して数える（研究担当 #1183、460 節の候補（2）と対照の（1））と、固定点 | — | — | — | #1183・#1146 | `tools/kotoyui_ask_field_script_run.py` | 19219 |
| 462 | 欠けた欄の聞き返しの台本の結果（461 節の固定点 #1184） | — | — | — | #1184・#1146 | — | 19253 |
| 463 | 聞き返しの入口を台本から抜いて数える（研究担当 #1189、462 節の次の候補）と、固定点 | — | — | — | #1189 | `tools/kotoyui_ask_entry_run.py` | 19288 |
| 464 | 聞き返しの入口 v0 の結果（463 節の固定点 #1194） | — | — | — | #1194 | — | 19320 |
| 465 | 問いの文から 日・先・尋ねる欄 を取る読み（研究担当 #1197、464 節の次の候補（1））と、固定点 | — | — | — | #1197 | `tools/kotoyui_ask_question_read_run.py` | 19365 |
| 466 | 問いの読み v0 の結果（465 節の固定点 #1198） | — | — | — | #1198 | — | 19403 |
| 467 | 問いの読み v0 を、係り受けを見る前に固定した未見の言い回しで数え直す（研究担当 #1202、466 節の次の候補（1））と、固定点 | — | 初見 | — | #1202 | `tools/kotoyui_ask_question_unseen_run.py` | 19440 |
| 468 | 未見の言い回しの問いの結果（467 節の固定点 #1205） | — | 初見 | — | #1205 | — | 19475 |
| 469 | 記録の文の読みに 2 つの規則を足した時の切り分け（研究担当 #1207、468 節の次の候補（1））と、固定点 | — | — | — | #1207 | `tools/kotoyui_ask_record_rules_run.py` | 19524 |
| 470 | 記録の文の読みの規則の切り分けの結果（469 節の固定点 #1208） | — | — | — | #1208・#1207 | — | 19547 |
| 471 | 先に固定した未見の文で、記録の文の読みの規則 1・2 と問いの読み v0 を数える（研究担当 #1210、470 節の次の候補（2））と、固定点 | — | 初見 | — | #1210 | `tools/kotoyui_ask_unseen2_run.py` | 19589 |
| 472 | 先に固定した未見の文の結果（471 節の固定点 #1211） | — | 初見 | — | #1211 | — | 19626 |
| 473 | 有無の問いで、保留の行の実行・否定の欄も参照する（研究担当 #1215、472 節の次の候補（3））と、固定点 | — | — | — | #1215 | `tools/kotoyui_ask_exist_ref_run.py` | 19679 |
| 474 | 有無の問いで保留の行を参照した結果（473 節の固定点 #1216） | — | — | 「参照（」 | #1216・#1215 | — | 19717 |
| 475 | 先の縮みの衝突（研究担当 #1220、474 節の次の候補（1））と、固定点 | — | — | — | #1220 | `tools/kotoyui_ask_shrink_collision_run.py` | 19753 |
| 476 | 先の縮みの衝突の結果（475 節の固定点 #1223） | — | — | — | #1223・#1217 | — | 19784 |
| 477 | 名詞句の先を「の」で繋がる名詞ごと持つ読みを、記録・問いの片側と両方で比べる（研究担当 #1227、476 節の次の候補（1））と、固定点 | — | — | — | #1227 | `tools/kotoyui_ask_np_dst_run.py` | 19828 |
| 478 | 名詞句の先の読みの結果（477 節の固定点 #1228） | — | — | — | #1228 | — | 19856 |
| 479 | 先に固定した未見の文で、規則 1〜2 と規則 1〜3（両側）を比べる（研究担当 #1230、478 節の次の候補（1））と、固定点 | — | 初見 | — | #1230 | `tools/kotoyui_ask_unseen3_run.py` | 19892 |
| 480 | 先に固定した未見の文で規則 1〜3 を比べた結果（479 節の固定点 #1231） | — | 初見 | — | #1231 | — | 19926 |
| 481 | 要る情報が初めて抜けた段を数える物差しの設計（研究担当 #1233、480 節の次の候補（2）、文書だけ） | — | — | — | #1233 | — | 19965 |
| 482 | 物差しを道具にして既出の 24 問で確かめる（研究担当 #1235、481 節の次の（1））と、固定点 | — | — | — | #1235 | `tools/kotoyui_ask_loss_stage_run.py` | 20013 |
| 483 | 物差しを既出の 24 問で確かめた結果（482 節の固定点 #1236） | — | — | — | #1236 | — | 20057 |
| 484 | 崩れた形の新しい文を物差しで数える（研究担当 #1238、483 節の次の（1）に（2）を含める）と、固定点 | — | — | — | #1238 | `tools/kotoyui_ask_loss_stage2_run.py` | 20092 |
| 485 | 崩れた形の新しい文を物差しで数えた結果（484 節の固定点 #1239） | — | — | — | #1239・#1238 | — | 20138 |
| 486 | 物の名を知らないのに名を答える X3 で、品名を尋ねて補う所までがどこまで続くか（研究担当 #1241、485 節の次の候補（1））と、固定点 | — | — | — | #1241 | `tools/kotoyui_ask_followup_run.py` | 20188 |
| 487 | 品名を尋ねて補う所までの続き方の結果（486 節の固定点 #1242） | — | — | — | #1242 | — | 20224 |
| 488 | 粗い値を詳しくする補足を、誤りの訂正と分けて持つ形の設計（研究担当 #1244、487 節の次の候補（1）、文書だけ） | — | — | — | #1244 | — | 20261 |
| 489 | 宛先の無い返事を、開いた問いのどれに結ぶかを既存の部品でどこまで決められるか（研究担当 #1246、487 節の次の候補（2））と、固定点 | — | — | — | #1246 | `tools/kotoyui_ask_unaddressed_run.py`<br>`intervention/i49zzzzz_writer_reference.py`<br>`intervention/i49zzzzz_situation200.py` | 20294 |
| 490 | 宛先の無い返事の結び先の結果（489 節の固定点 #1247） | — | — | — | #1247・#1248 | — | 20326 |
| 491 | 開いていない問いの名指しと、誤った相手が有効な記録の時を足して、宛先の無い返事の結び先を数える（研究担当 #1250、490 節の次の候補（1））と、固定点 | — | — | — | #1250 | `tools/kotoyui_ask_unaddressed2_run.py` | 20363 |
| 492 | 開いていない問いの名指しを足した結び先の結果（491 節の固定点 #1251） | — | — | — | #1251・#1248 | — | 20396 |
| 493 | 否定や複数の名を含む返事で、宛先の無い返事の結び先がどう崩れるか（研究担当 #1253、492 節の次の候補（1））と、固定点 | — | — | — | #1253 | `tools/kotoyui_ask_unaddressed3_run.py` | 20438 |
| 494 | 否定や複数の名を含む返事の結び先の結果（493 節の固定点 #1254） | — | — | — | #1254 | — | 20468 |
| 495 | 宛先の無い返事の扱いの設計: 名が出る・結べる・更新してよいを分け、止めた返事を外に持つ（研究担当 #1253 の（2）、文書だけ） | — | — | — | #1253 | — | 20500 |
| 496 | 状況波の宛先に、対象を区別できる入力が届いているかの切り分け（研究担当 #1256）と、固定点 | — | — | — | #1256 | `tools/kotoyui_ask_wave_input_run.py` | 20531 |
| 497 | 状況波に届く入力の切り分けの結果（496 節の固定点 #1257） | — | — | — | #1257 | — | 20564 |
| 498 | 助詞が変わっても同じ名が入力に届くか: 文字の二つ組と語の単位を並べる（研究担当 #1259）と、固定点 | — | — | — | #1259 | `tools/kotoyui_ask_word_input_run.py` | 20597 |
| 499 | 助詞が変わっても同じ名が届くかの結果（498 節の固定点 #1260） | — | — | — | #1260 | — | 20631 |
| 500 | 入力の単位と演算を分けて並べる（研究担当 #1262）と、固定点 | — | — | — | #1262 | `tools/kotoyui_ask_word_wave_run.py` | 20663 |
| 501 | 入力の単位と演算を分けた結果（500 節の固定点 #1263） | — | — | — | #1263・#1267 | — | 20698 |
| 502 | 文全体と節ごとの内容語を比べる（研究担当 #1267）と、固定点 | — | — | — | #1267・#1255 | `tools/kotoyui_ask_clause_run.py` | 20736 |
| 503 | 文全体と節ごとの内容語の結果（502 節の固定点 #1268） | — | — | — | #1268 | — | 20762 |
| 504 | 手の区切りと、既存の係り受けの部品による自動のまとまりを比べる（研究担当 #1272）と、固定点 | — | — | — | #1272 | `tools/kotoyui_ask_auto_clause_run.py` | 20796 |
| 505 | 手の区切りと自動のまとまりの結果（504 節の固定点 #1273） | — | — | — | #1273 | — | 20828 |
| 506 | 否定の付く先と対象の対応を、出所付きで残す設計（研究担当 #1275、文書だけ） | — | — | — | #1275 | — | 20873 |
| 507 | 否定の出所の状態と印を、未見の文の組で 1 度だけ確かめる（研究担当 #1281）と、固定点 | — | 初見 | — | #1281 | `tools/kotoyui_ask_neg_source_run.py` | 20914 |
| 508 | 否定の出所の確かめの結果（507 節の固定点 #1282）と、497〜508 節の振り返り | — | — | — | #1282 | — | 20950 |
| 509 | 次期の会話例の初日 8 例を、現行の部品のまま流す（研究担当 #1297）と、固定点 | — | — | — | #1297・#1291・#1293 | `tools/kotoyui_ask_day1_run.py` | 20989 |
| 510 | 初日 8 例の現行版の結果（509 節の固定点 #1300） | — | — | — | #1300 | — | 21033 |
| 511 | 問いの入口の診断（研究担当 #1302）と、固定点 | 部品 | — | — | #1302 | `tools/kotoyui_ask_question_entry_run.py` | 21102 |
| 512 | 問いの入口の診断の結果（511 節の固定点 #1303） | 部品 | — | — | #1303 | — | 21141 |
| 513 | 問いの側だけで、名詞の候補から動詞へ辿る診断（研究担当 #1305）と、固定点 | 部品 | — | — | #1305 | `tools/kotoyui_ask_question_reach_run.py` | 21195 |
| 514 | 問いの側の到達の診断の結果（513 節の固定点 #1306） | 部品 | — | — | #1306 | — | 21232 |
| 515 | 求める情報の読み（b）と品名の不足（c）を、同じ問いで分けて比べる（研究担当 #1308）と、固定点 | — | — | — | #1308 | `tools/kotoyui_ask_request_compare_run.py` | 21287 |
| 516 | 要求の読みと品名の不足の比べの結果（515 節の固定点 #1309） | — | — | — | #1309 | — | 21334 |
| 517 | (c) のやり直しの固定点: 語順を替えた記録の文と、読みを人が渡す枠 | — | — | — | — | — | 21376 |
| 518 | (c) のやり直しの結果（517 節の固定点 #1310） | — | — | — | #1310 | — | 21404 |
| 519 | 入れ先の不足: 保留が立った時、本当に人に尋ねる必要が在るか（研究担当 #1312）と、固定点 | — | — | — | #1312 | `tools/kotoyui_ask_dst_gap_run.py` | 21454 |
| 520 | 入れ先の不足の診断の結果（519 節の固定点 #1313） | 部品 | — | — | #1313 | — | 21500 |
| 521 | 記録に成った誤りを、後の報との関係で拾えるか（研究担当 #1315）と、固定点 | — | — | — | #1315 | `tools/kotoyui_ask_later_report_run.py` | 21555 |
| 522 | 後の報との関係の診断の結果（521 節の固定点 #1316） | 部品 | — | — | #1316 | — | 21592 |
| 523 | 未確定の時に、根拠の行と出典の原文で関係がどこまで分かれるか（研究担当 #1318）と、固定点 | — | — | — | #1318 | `tools/kotoyui_ask_source_back_run.py` | 21652 |
| 524 | 出典から原文へ戻る診断の結果（523 節の固定点 #1321） | 部品 | — | 「参照（」 | #1321 | — | 21689 |
| 525 | 物の名の省略と、同じ日の別の時刻を交差させる（研究担当 #1323）と、固定点 | — | — | — | #1323 | `tools/kotoyui_ask_recall_cross_run.py` | 21740 |
| 526 | 省略と時刻の交差の診断の結果（525 節の固定点 #1324） | 部品 | — | — | #1324 | `tools/kotoyui_ask_recall_cross_run.py` | 21777 |
| 527 | 広く拾った後、どの点だけ確かめればよいかを差として残す（研究担当 #1326）と、固定点 | — | — | — | #1326 | `tools/kotoyui_ask_diff_points_run.py` | 21826 |
| 528 | 点ごとの差の診断の結果（527 節の固定点 #1327） | 部品 | — | — | #1327 | `tools/kotoyui_ask_diff_points_run.py` | 21865 |
| 529 | 拾う所から点ごとの差までを通す（研究担当 #1329）と、固定点 | — | — | — | #1329 | `tools/kotoyui_ask_search_to_diff_run.py` | 21929 |
| 530 | 拾う所から差までを通す診断の結果（529 節の固定点 #1330） | 部品 | — | — | #1330 | `tools/kotoyui_ask_search_to_diff_run.py` | 21968 |
| 531 | 同じ差でも、質問が変わると確認の要否が変わるか（研究担当 #1332）と、固定点 | — | — | — | #1332 | `tools/kotoyui_ask_need_by_question_run.py` | 22048 |
| 532 | 質問ごとの確認の要否の診断の結果（531 節の固定点 #1333） | 部品 | — | — | #1333 | `tools/kotoyui_ask_need_by_question_run.py` | 22090 |
| 533 | 有無の要求を、どちらの口へ渡すと今在る記録から答えられるか（研究担当 #1335）と、固定点 | — | — | — | #1335 | `tools/kotoyui_ask_exist_route_run.py` | 22160 |
| 534 | 有無の要求の渡し先の診断の結果（533 節の固定点 #1336） | 部品 | — | — | #1336 | `tools/kotoyui_ask_exist_route_run.py` | 22228 |
| 535 | 否定の報が在る時に、「無し」の根拠がどこまで運ばれるか（研究担当 #1338）と、固定点 | — | — | — | #1338 | `tools/kotoyui_ask_negation_route_run.py` | 22315 |
| 536 | 否定の根拠の運ばれ方の診断の結果（535 節の固定点 #1339） | 部品 | — | — | #1339 | `tools/kotoyui_ask_negation_route_run.py` | 22371 |
| 537 | 各口の答えに照らしを添えると、何に印が立つか（研究担当 #1341）と、固定点 | — | — | — | #1341 | `tools/kotoyui_ask_answer_check_run.py` | 22457 |
| 538 | 答えへの照らしの診断の結果（537 節の固定点 #1342） | 部品 | — | — | #1342 | `tools/kotoyui_ask_answer_check_run.py` | 22505 |
| 539 | 537 節の印を変えずに、欠け・予定・別の先・別の日で反証を試す（研究担当 #1344）と、固定点 | — | — | — | #1344 | `tools/kotoyui_ask_answer_check2_run.py` | 22590 |
| 540 | 答えへの照らしの反証の診断の結果（539 節の固定点 #1345） | 部品 | — | — | #1345 | `tools/kotoyui_ask_answer_check2_run.py` | 22659 |
| 541 | 裏付けに数える時だけ「問いが指定した点の欠けを通さない」に変えた対照（研究担当 #1347）と、固定点 | — | — | — | #1347 | `tools/kotoyui_ask_answer_check3_run.py` | 22735 |
| 542 | 裏付けの条件を変えた対照の結果（541 節の固定点 #1348） | — | — | — | #1348 | — | 22807 |
| 543 | 答えに必要な点だけ聞き、返事でどう変わるかを既存の部品で診断する（研究担当 #1350）と、固定点 | 部品 | — | — | #1350 | `tools/kotoyui_ask_reply_recheck_run.py` | 22861 |
| 544 | 必要な点だけ聞いて問い直す診断の結果（543 節の固定点 #1351） | 部品 | — | — | #1351 | — | 22892 |
| 545 | 問いへの短い返事から時刻の語を取り戻せるかの最小の診断（研究担当 #1355）と、固定点 | 部品 | — | — | #1355 | `tools/kotoyui_ask_reply_time_run.py` | 22952 |
| 546 | 短い返事から時刻の語を取り戻す診断の結果（545 節の固定点 #1356） | 部品 | — | — | #1356 | — | 23018 |
| 547 | 返事のどこまでを一緒に残せば判断の材料が消えないか（研究担当 #1358）と、固定点 | — | — | — | #1358 | `tools/kotoyui_ask_reply_scope_run.py` | 23067 |
| 548 | 返事のどこまでを残すかの診断の結果（547 節の固定点 #1359） | 部品 | — | — | #1359 | — | 23140 |
| 549 | 別の時の語で辿るのを止めるかどうかの対照（研究担当 #1361、診断だけ）と、固定点 | 部品 | — | — | #1361 | `tools/kotoyui_ask_reply_stop_run.py` | 23189 |
| 550 | 別の時の語で止める対照の結果（549 節の固定点 #1362） | — | — | — | #1362 | — | 23266 |
| 551 | 困り方の形を手掛かりに、教えた少数の経験から解き方を取り出せるか（持ち主 12-17 の考え）と、固定点 | — | — | — | #1376 | `tools/kotoyui_ask_trouble_recall_run.py` | 23329 |
| 552 | 困り方の形で解き方を取り出す診断の結果（551 節の固定点 #1378） | 部品 | — | — | #1378・#1376 | — | 23400 |
| 553 | 形の欄に口の答えの語をそのまま使う対照（研究担当 #1380 の（イ））と、固定点 | — | — | — | #1380 | — | 23469 |
| 554 | 形の欄に口の答えの語を使う対照の結果（553 節の固定点 #1381） | — | — | — | #1381・#1380 | — | 23490 |
| 555 | 取り出した解き方を既に在る口に渡すと、実際の動作が変わるか（研究担当 #1380 の（ア））と、固定点 | — | — | — | #1380 | `tools/kotoyui_ask_trouble_act_run.py` | 23532 |
| 556 | 取り出した解き方を既に在る口に渡す診断の結果（555 節の固定点 #1382） | 部品 | — | — | #1382・#1380 | — | 23590 |
| 557 | 教える経験だけを差し替えると、同じ問いで動作が変わるか（研究担当 #1384）と、固定点 | — | — | — | #1384 | `tools/kotoyui_ask_trouble_swap_run.py` | 23636 |
| 558 | 教える経験だけを差し替えた診断の結果（557 節の固定点 #1385） | 部品 | — | — | #1385・#1384 | — | 23681 |
| 559 | 解けた時の形と解き方を、道具が自分で経験の組に足す（研究担当 #1387 の（カ））と、固定点 | — | — | — | #1387 | `tools/kotoyui_ask_trouble_keep_run.py` | 23733 |
| 560 | 解けた時の形を自分で残す診断の結果（559 節の固定点 #1388） | 部品 | — | — | #1388・#1387 | — | 23798 |
| 561 | 否定の返事を別の行にする・結果も記録する・余計な確認を観測する（研究担当 #1390）と、固定点 | — | — | — | #1390 | — | 23845 |
| 562 | 否定の返事を別の行にする・結果も記録する・余計な確認の観測の結果（561 節の固定点 #1391） | — | — | — | #1391・#1390 | — | 23901 |
| 563 | 聞いた履歴が無い時と在る時の比べ（研究担当 #1393 の（き））と、固定点 | — | — | — | #1393 | `tools/kotoyui_ask_trouble_asked_run.py` | 23959 |
| 564 | 聞いた履歴の有無の診断の結果（563 節の固定点 #1394） | 部品 | — | — | #1394・#1393 | — | 24012 |
| 565 | 止めた直後の 1 手の比べ（研究担当 #1396）と、固定点 | — | — | — | #1396 | `tools/kotoyui_ask_trouble_asked_run.py` | 24078 |
| 566 | 止めた直後の 1 手の比べの結果（565 節の固定点 #1397） | — | — | — | #1397・#1396 | — | 24129 |
| 567 | 答えの出口の材料を人が並べる診断（研究担当 #1399） | 部品 | — | — | #1399 | — | 24194 |
| 568 | 行の値が会話のどちらから来たかを追う観測（研究担当 #1401）と、固定点 | — | — | — | #1401 | `tools/kotoyui_ask_trouble_origin_run.py` | 24262 |
| 569 | 行の値の由来を追う観測の結果（568 節の固定点 #1402） | — | — | — | #1402・#1401 | — | 24305 |
| 570 | 返事を合わせる前の見比べ（研究担当 #1404）と、固定点 | — | — | — | #1404 | `tools/kotoyui_ask_trouble_origin_run.py`<br>`tools/kotoyui_ask_trouble_asked_run.py` | 24356 |
| 571 | 返事を合わせる前の見比べの結果（570 節の固定点 #1405） | — | — | — | #1405・#1404 | — | 24407 |
| 572 | 形に入れる保留の行を絞る対照（研究担当 #1407）と、固定点 | — | — | — | #1407 | `tools/kotoyui_ask_trouble_origin_run.py` | 24468 |
| 573 | 形に入れる保留の行を絞る対照の結果（572 節の固定点 #1408） | — | — | — | #1408・#1407 | — | 24514 |
| 574 | 選んだ解き方を返す値に繋ぐ最小の診断（研究担当 #1410）と、固定点 | 部品 | — | — | #1410 | `tools/kotoyui_ask_trouble_answer_run.py` | 24567 |
| 575 | 選んだ解き方を返す値に繋ぐ最小の診断の結果（574 節の固定点 #1411） | 部品 | — | — | #1411・#1410 | — | 24627 |
| 576 | 条件では決まらず、経験で選ぶしか無い場面の可否（研究担当 #1413。流していない） | — | — | — | #1413 | — | 24693 |
| 577 | 同じ形に、違う解き方や結末が当たった例の一覧（576 節の (な)。自主。流していない） | — | — | — | #1416 | — | 24748 |
| 578 | 確認の結末を、埋まった時も埋まらなかった時も写しに残せるか（研究担当 #1416 の (に)。固定点） | — | — | — | #1416 | `tools/kotoyui_ask_trouble_outcome_run.py` | 24782 |
| 579 | 確認の結末を写しに残した結果（578 節の続き。1 回、開発用の観測） | — | 開発 | — | #1417・#1419 | — | 24803 |
| 580 | 問いから遡る時に、元の問いと元の行の波を重ねる比べ（研究担当 #1427・#1432。固定点） | — | — | — | #1427・#1432 | `tools/kotoyui_ask_trace_back_run.py` | 24858 |
| 581 | 遡りと元の行の重ねの比べの結果（580 節の続き。1 回、開発用の診断） | 部品 | 開発 | — | #1433・#1432 | — | 24902 |
| 582 | 誘い込む行を入れて、重ねが迷子を防ぐかを見る（研究担当 #1435 の (a)。固定点、一度だけ） | — | — | — | #1435 | `tools/kotoyui_ask_trace_back_run.py` | 24949 |
| 583 | 誘い込む行を入れた比べの結果（582 節の続き。1 回、開発用の診断） | 部品 | 開発 | — | #1436・#1435 | — | 24983 |
| 584 | 行の波を、字でなく語板の語の性質から作れるかの下調べ（研究担当 #1435 の (b)。読むだけ、流していない） | — | — | — | #1435 | — | 25027 |
| 585 | 「同じ品か」「その場の習慣が当てはまるか」を、今までに何から得たかの下調べ（研究担当 #1438 の (c2)。読むだけ、流していない） | — | — | — | #1438 | — | 25045 |
| 586 | 章の中で品に付いた動作の控えを使うと、習慣の当てはめの候補がどう変わるか（研究担当 #1440 の (g)。固定点、一度だけ） | — | — | — | #1440 | `tools/kotoyui_ask_habit_note_run.py` | 25098 |
| 587 | 品に付いた動作の控えで、習慣の当てはめの候補を出した結果（586 節の続き。1 回、開発用の診断） | 部品 | 開発 | — | #1441・#1440 | — | 25129 |
| 588 | 習慣の候補と報告の場所の選び方が、別の章の経験で変わるか（研究担当 #1443 の (h)。固定点、一度だけ、上限診断） | 部品 | — | — | #1443 | `tools/kotoyui_ask_habit_source_run.py` | 25172 |
| 589 | 習慣の候補と報告の場所の選び方の上限診断の結果（588 節の続き。1 回、開発用の診断） | 部品 | 開発 | — | #1444・#1443 | — | 25201 |
| 590 | 検索の候補から元の文へ位置で戻ると、読み直しで何が増えるか（研究担当 #1448・#1465・#1467。固定点、一度だけ、開発用の診断） | 部品 | 開発 | — | #1448・#1465・#1467 | `tools/kotoyui_ask_source_return_run.py` | 25239 |
| 591 | 検索の候補から元の文へ戻る読み直しの結果（590 節の続き。1 回、開発用の診断） | 部品 | 開発 | — | #1468 | — | 25276 |
| 592 | 長い記事で、控えの効き目と、原文へ戻る道の値打ちを分けて見る（研究担当 #1470。固定点、一度だけ、開発用の診断） | 部品 | 開発 | — | #1470 | `tools/kotoyui_ask_source_return_run.py` | 25322 |
| 593 | 長い記事の結果: 原文へ戻って出る関係の多くは、絞った欄ではなく、語の掛かりの全部にだけ在った（592 節の結果、一度だけ、開発用の診断） | 部品 | 開発 | — | #1473・#1472 | — | 25351 |
| 594 | 同じ文の中の「どの関係を使うか」を、3 つの方式で順位づけて比べる（研究担当 #1475・#1477。固定点、一度だけ、開発用の診断） | 部品 | 開発 | — | #1475・#1477 | `tools/kotoyui_ask_relation_pick_run.py` | 25404 |
| 595 | 関係の順位づけの結果: 3 つの方式の首位は中身では変わらず、多くは候補を作る所で決まっていた（594 節の結果、一度だけ、開発用の診断） | 部品 | 開発 | — | #1478 | — | 25433 |
| 596 | 束の深さだけを外す対照（研究担当 #1480。固定点、一度だけ、開発用の診断） | 部品 | 開発 | — | #1480・#1478 | `tools/kotoyui_ask_relation_pick_run.py` | 25468 |
| 597 | 深さの対照の結果: 語を落とさなければ平らな一致の同点は解けるが、正しい根拠だけで解けた問いは 0。役つき一致の順位は 4 条件で 1 つも変わらない（596 節の結果、一度だけ、開発用の診断） | 部品 | 開発 | — | #1483・#1478 | — | 25493 |
| 598 | 新しい長い記事で、候補の範囲を広げた時に「入る」と「競合に負ける」を分けて見る（研究担当 #1485・#1487。固定点、一度だけ、開発用の診断） | 部品 | 開発 | — | #1485・#1487・#1465 | `tools/kotoyui_ask_relation_scope_run.py` | 25545 |
| 599 | 範囲を広げた結果: 正解の候補は増えたが、新たに入った正解が単独の首位を取った物は 0。残りは全部、束の外（598 節の結果、一度だけ、開発用の診断） | 部品 | 開発 | — | #1488 | — | 25580 |
| 600 | 未見の短い記事 2 本で、首位の候補に「直につながる別の述語」を 1 段だけ対にして読む（研究担当 #1490。固定点、一度だけ、開発用の診断） | 部品 | 初見・開発 | — | #1490 | `tools/kotoyui_ask_relation_scope_run.py` | 25641 |
| 601 | 対の結果: 主体が別の述語に在る関係は 1 つで、対で揃った。主体を取り違え得る形の対は、正しい組の 2 倍以上。否定は試せていない（600 節の結果、一度だけ、開発用の診断） | 部品 | 開発 | — | #1492・#1493・#1490 | — | 25673 |
| 602 | 材料を増やして、元の述語に主語が在るか無いかで、対の読みを分けて見る（研究担当 #1495。固定点、一度だけ、開発用の診断） | 部品 | 開発 | — | #1495 | `tools/kotoyui_ask_relation_scope_run.py` | 25722 |
| 603 | 主語の有無で分けた結果: 元に主語が在る対は 補える 0・誤り 7、主語が無い対は 補える 3・誤り 1。ただし「主語が無い」は「主体が無い」ではない（602 節の結果、一度だけ、開発用の診断） | 部品 | 開発 | — | #1497・#1498・#1495 | — | 25754 |
| 604 | 未見の 1 本を、先に読んだ 10 行と全体の 23 行で別々に流し、後から読んだ行が根拠と候補をどう変えるかを見る（研究担当 #1500・#1502。固定点、一度だけ、開発用の診断） | 部品 | 初見・開発 | — | #1500・#1502 | `tools/kotoyui_ask_relation_scope_run.py` | 25804 |
| 605 | 先に読んだ 10 行と全体の 23 行を比べた結果: 後から読んだ行は首位を取らなかったが、言い直しと別件は点で分けられず、根拠が無い事は 0 点に現れる時と現れない時が在った（604 節の結果、一度だけ、開発用の診断） | 部品 | 開発 | — | #1503・#1504・#1502 | — | 25844 |
| 606 | 自作の場面で、返答が「聞き返した時の問い」と「別の問い」のどちらに寄るかを、既存の点の差だけで見る（研究担当 #1506・#1508。固定点、一度だけ、開発用の診断） | 部品 | 開発 | — | #1506・#1508・#1507 | `tools/kotoyui_ask_reply_lean_run.py` | 25902 |
| 607 | 返答の寄りの結果: 時の語だけが違う組では差が反転し、言い換えた 2 組のうち 1 組では朝の返答も昼に寄った。手の表とのずれ 8 は、物の語 1 つの解析で束が割れた為（606 節の結果、一度だけ、開発用の診断） | 部品 | 開発 | — | #1509・#1506 | — | 25941 |
| 608 | 既に読んだ記事の後ろに別の記事を足した時、先頭の記事の問いに、別の記事の候補がどう混ざるかを見る（研究担当 #1511。固定点、一度だけ、開発用の診断） | 部品 | 開発 | — | #1511・#1513・#1493・#1498 | `tools/kotoyui_ask_cross_article_run.py` | 25983 |
| 609 | 別の記事を足した結果: 本表 20 のうち 影響なし 18・後続が同点に入った 2・首位を取った 0。ただし 2 組とも主題が別で、後続の点は 1 までだった（608 節の結果、一度だけ、開発用の診断） | 部品 | 開発 | — | #1514 | — | 26021 |
| 610 | 出来事に名を付けて仮につなぎ、確かめで読みを変え、取り消しで戻す形が、壊れずに動くかを見る（研究担当 #1516・#1518。固定点の案。測定は研究担当の確認の後、開発用の診断） | 部品 | 開発 | 「試験側が」 | #1516・#1518・#1520・#1521 | `tools/kotoyui_ask_event_board_run.py` | 26078 |
| 611 | 出来事の板の結果: 表は 5 段とも壊れず、名で分けた波は 1 行なら 1024 次元で 178／178、記事を 1 つに足すと 395／475（83.2%）。名の無い波は主語を 17 のうち 8 で取り違えた（610 節の結果、一度だけ、開発用の診断） | 部品 | 開発 | — | #1521・#1520 | — | 26164 |
| 612 | 語の数を渡さずに引いた時、表に無い役の点が、在る役の点と重なるかを見る（研究担当 #1523。固定点の案。開発用の診断、一度だけ） | 部品 | 開発 | 「試験側が」 | #1523・#1524 | — | 26222 |
| 613 | 無い役の点の結果: 1 行の板・1024 次元では、表に無い組の最高点は在る組と重ならなかった。64 次元では対の 23.6% で無い組が在る組以上（612 節の結果、一度だけ、開発用の診断） | 部品 | 開発 | — | #1524 | — | 26268 |
| 614 | 宛先を引く手掛かりの下調べ: 607 節の 4 組では、元の問いを添えても点は同じ。問いが何を聞いているかは、今の束には残っていない（研究担当 #1526・#1528。手の数えだけ、測定なし） | — | — | — | #1526・#1528・#1527・#1529・#1530 | — | 26313 |
| 615 | 問いの形を 2 通りにした時、返事の語が疑問語と同じ役に入るか（研究担当 #1536。自作の 3 文、読み取りだけ、一度だけ） | — | — | — | #1536・#1539・#1541・#1538 | — | 26357 |
| 616 | 「〜のは」の形と、疑問語に が・を が直接付く形を並べ、返事の 5 条件で同じ役の語を見る（研究担当 #1538・#1541。研究担当の材料、読み取りだけ、一度だけ） | — | — | — | #1538・#1541・#1542 | — | 26382 |
| 617 | 「〜のは」の形の問いで、疑問語の束の接続の先から、空いた役が分かるか（研究担当 #1544。既存の出力の確かめだけ、解析も実行もなし） | — | — | — | #1544・#1545 | — | 26414 |
| 618 | 確かめた問答の経験から、「〜のは」の形の問いで聞かれた役の候補が出るか（研究担当 #1547・#1549。自作の材料、開発用、一度だけ） | — | 開発 | — | #1547・#1549・#1550 | — | 26432 |
| 619 | 学習の問いを「〜のは」の形にすると、返事から得た経験と、問いの形だけの経験が分かれるか（研究担当 #1552。618 節の続き、自作の材料、開発用、一度だけ） | — | 開発 | — | #1552・#1553 | — | 26470 |
| 620 | 同じ疑問語で、主語を聞く問いと目的語を聞く問いを入れ替えると、経験の引き方で分かれるか（研究担当 #1555・#1567。自作の材料、開発用、一度だけ） | — | 開発 | — | #1555・#1567・#1568 | — | 26503 |
| 621 | 620 節の対に、聞く役を変えない時の語だけを足すと、文の関係で引く経験は届くか（研究担当 #1570・#1579・#1582。自作の材料、開発用、一度だけ） | — | 開発 | — | #1570・#1579・#1582・#1580 | — | 26546 |
| 622 | 読んだ話の経験が、本文を除いた後の、初めて見る品の行き先の予想を変えるか（研究担当 #1579・#1582・#1591。架空の世界 6 組、開発用、下見 1 回と本試験 1 回） | — | 開発 | — | #1579・#1582・#1591・#1581・#1589・#1590・#1595・#1596 ほか | — | 26579 |
| 623 | 読書で変わった波を書き出し、別の処理で復元して使えるか（研究担当 #1599・#1601。622 節の続き、開発用、一度だけ） | — | 開発 | — | #1599・#1601・#1602・#1603・#1605 | — | 26612 |
| 624 | 読書で変わった波の想起を、自発的に話す思考ループの器に渡すと、最初の出力の向きが変わるか（研究担当 #1608・#1610。623 節の続き、診断、開発用、一度だけ） | 部品 | 開発 | — | #1608・#1610・#1611・#1613・#1612・#1614・#1615・#1616 ほか | — | 26644 |
| 625 | 同じ記憶に後から経験を足すと、その後の予想がどう動くか（研究担当 #1619・#1623。623 節の続き、開発用、一度だけ） | — | 開発 | — | #1619・#1623・#1624・#1625 | — | 26677 |
| 626 | 経験に刻みの波を結んで足すと、前半と後半を別々に引けるか（研究担当 #1622・#1625・#1627。持ち主の言葉「順番を保存する良い方法があるといいねぇ」12-22 07:51。625 節の続き、開発用、一度だけ） | — | 開発 | — | #1622・#1625・#1627・#1628・#1629・#1623 | — | 26707 |
| 627 | 4 区間のうち 1 区間だけ例外の経験を置くと、時刻を結んだ 1 本の記憶で、例外と通常を区間ごとに読めるか（研究担当 #1631・#1633。626 節の続き、診断、開発用、一度だけ） | 部品 | 開発 | — | #1631・#1633・#1632・#1634・#1635 | — | 26747 |
| 628 | 刻みの波の重なり方と、記憶を分けた時の区間の読み分け（研究担当 #1637・#1642。627 節の続き、診断、開発用、一度だけ） | 部品 | 開発 | — | #1637・#1642・#1643・#1644・#1645・#1640 | — | 26777 |
| 629 | 普段 → 一時的な例外 → 終了・継続・不明を、今の BOT に会話で渡すと（研究担当 #1646・#1651。628 節の続き、刻み未接続の BOT の診断、開発用、一度だけ） | 部品 | 開発 | — | #1646・#1651・#1652・#1653・#1648 | — | 26806 |
| 630 | 経験の数と記憶の分け方で、区間の読み分けがどこまで持つか（研究担当 #1656・#1660。628 節の続き、容量の診断、CPU、開発用、一度だけ） | 部品 | 開発 | — | #1656・#1660・#1661・#1662・#1669・#1664 | — | 26844 |
| 631 | 普段は足し算、刻みには直前の予測との差だけを入れると（研究担当 #1665・#1666・#1674。630 節の続き、CPU の診断、開発用、一度だけ） | 部品 | 開発 | — | #1665・#1666・#1674・#1670・#1672・#1676・#1678 | — | 26884 |
| 632 | 器の一番短い帯の山で切り替わりを取り、その直前だけを保存して、後から読めるか（研究担当 #1679・#1682。631 節の続き、CPU の診断、開発用、一度だけ） | 部品 | 開発 | — | #1679・#1682・#1681・#1683・#1684・#1686・#1687・#1688 ほか | — | 26923 |
| 633 | 経験の後で入力を止めた器に、何が残るか（研究担当 #1658・#1688・#1691。CPU の診断、開発用、一度だけ） | 部品 | 開発 | — | #1658・#1688・#1691・#1694・#1689・#1690・#1692・#1693 ほか | — | 26964 |
| 634 | 揃った器の向きを外から少しずらすと、元に戻るか（研究担当 #1694・#1698。633 節の続き、CPU の診断、開発用、一度だけ） | 部品 | 開発 | — | #1694・#1698・#1700・#1702・#1697・#1699・#1696 | — | 27007 |
| 635 | 経験の後の待ち方で、外からの新しい入力への切り替わりがどれだけ遅れるか（研究担当 #1702・#1704。634 節の続き、CPU の診断、開発用、一度だけ） | 部品 | 開発 | — | #1702・#1704・#1703・#1708・#1709・#1710・#1712・#1713 ほか | — | 27045 |
| 636 | 記憶の容量を 32 KiB から 1 GiB まで広げると、630 節の取りこぼしは減るか（研究担当 #1722・#1729。CPU と GPU の診断、開発用、各段一度だけ） | 部品 | 開発 | — | #1722・#1729・#1726・#1733・#1734・#1735・#1737・#1736 ほか | — | 27095 |
| 637 | 背景の場面を同じ記憶に重ねても、直後の問いを損なわずに、後で背景の問いに答えられるか（研究担当 #1724・#1731・#1740。CPU の診断、開発用、一度だけ） | 部品 | 開発 | — | #1724・#1731・#1740・#1743・#1744・#1746・#1748 | — | 27145 |
| 638 | 637 節の重ねた記憶で、次元を 1,024 から 16,384 に広げると、根拠の無い読みの点と正誤はどう変わるか（研究担当 #1747。CPU の診断、開発用、各一度だけ） | 部品 | 開発 | — | #1747・#1748・#1749・#1746 | — | 27194 |
| 639 | 2 つの場所で同じ印を逆の規則で使うと、印だけ・文脈で結ぶ・本を選ぶの読みは、場所の名前に追随できるか（研究担当 #1751・#1753。研究側の教材、CPU の診断、開発用、一度だけ） | 部品 | 開発 | — | #1751・#1753・#1754・#1755・#1759 | — | 27230 |
| 640 | 2 つの本文を境の印なしで続けて器に聞かせると、境で器の値が上がるか。同じ場所の導入をもう一度述べる対照と比べる（研究担当 #1759。639 節の続き、CPU の診断、開発用、一度だけ） | 部品 | 開発 | — | #1759・#1762・#1755・#1763 | — | 27284 |
| 641 | 本文に他所の写真・地図の一文が入ると、内容語の和で本を選ぶ読みは、場所の名前の問いと風景の問いでどう変わるか（研究担当 #1761・#1765。639 節の続き、研究側の教材、CPU の診断、開発用、一度だけ） | 部品 | 開発 | — | #1761・#1765・#1768・#1769 | — | 27313 |
| 642 | 場所の景色を一度聞き返した経験を残すと、後で別の印・別の品を場所の名前で問われた時の本の選び方は変わるか（研究担当 #1771・#1773・#1775。641 節の続き、研究側の教材、CPU の診断、開発用、一度だけ） | 部品 | 開発 | — | #1771・#1773・#1775・#1776・#1777・#1779 | — | 27360 |
| 643 | 636 節の 32 KiB の読みで、刻みの作りだけを替えると、取りこぼしはどう変わるか。点を、同じ区間・同じ本の隣・残りの寄与に分ける（研究担当 #1785、計画 research_plan_20261223_pm の 1・2。GPU の診断、開発用、各一度だけ） | 部品 | 開発 | — | #1785・#1788・#1789・#1791 | — | 27406 |
| 644 | 2 冊を混ぜた 1 つの記憶・見出しで選んだ冊・正しい冊を指定、の 3 つの読みと、その容量（研究担当 #1791、計画 research_plan_20261223_pm の 3。641 節の出力の再集計、新しく流していない） | — | — | — | #1791 | — | 27460 |
| 645 | 刻みの重なりを除いてから容量を 32 KiB から 128 KiB に増やすと、取りこぼしは減るか（研究担当 #1796。643 節の続き、GPU の診断、開発用、各一度だけ） | 部品 | 開発 | — | #1796・#1797・#1798・#1795 | — | 27499 |
| 646 | 直交の刻み D の 128 KiB で、周波数番号の割り当てだけを並べ替えると、取りこぼしの場所は動くか（研究担当 #1800。645 節の対照、GPU の診断、開発用、一度だけ） | 部品 | 開発 | — | #1800・#1801・#1802 | — | 27533 |
| 647 | 問いだけで、既にある思考ループの器に何が残るか（研究担当 #1811・#1812。624 節の器とループの写し、診断、開発用、一度だけ） | 部品 | 開発 | — | #1811・#1812・#1814・#1815 | — | 27566 |
| 648 | 2 つの道具が本文に同じ回数出る時、未提示の問いの後の向きは、動作と組んだ道具に従うか、文の順に従うか（研究担当 #1816。647 節の対照、診断、開発用、一度だけ） | 部品 | 開発 | — | #1816・#1820・#1821 | — | 27615 |
| 649 | 素数の刻みのまま、倍音（E）と 2 つの素数の倍音の和（F）で刻みの種類を増やすと、取りこぼしと容量の効きはどう変わるか（測る側の案 #1813、研究担当 #1816 で了承。643・645 節の続き、GPU の診断、開発用、各一度だけ） | 部品 | 開発 | — | #1813・#1816・#1822・#1823 | — | 27652 |
| 650 | 642 節の問答 → 経験 → 読み戻しの道は、動作の語と道具の組を残せるか（研究担当 #1827。648 節の続き、経験単体の診断、開発用、一度だけ） | 部品 | 開発 | — | #1827・#1829・#1830・#1832 | — | 27705 |
| 651 | 650 節の経験で、2 つの道具の点を分けると、無関係な問いへの漏れはどこから来るか（研究担当 #1832。650 節の続き、保存済みの経験を読むだけ、開発用、一度だけ） | — | 開発 | — | #1832・#1833・#1834・#1835 | — | 27744 |
| 652 | 別の題材の問答を先に教えた経験に、650 節の題材の経験を足すと、それぞれの判断は守られるか（研究担当 #1835。650・651 節の続き、経験単体の診断、開発用、一度だけ） | 部品 | 開発 | — | #1835・#1838・#1839 | — | 27773 |
| 653 | 652 節の経験の読み戻しを、624 節の想起の口に置くと、器と最初の出力は経験の首位を保つか（研究担当 #1841。外から想起を指示した開発試験、診断、一度だけ） | 部品 | 開発 | — | #1841・#1843・#1844・#1846・#1847・#1836 | — | 27807 |
| 654 | 経験を書く時に、書く側の器の外れで語の結びに重みを付けると、題材どうしの判断の守りは変わるか（研究担当 #1846。653 節の比べに限る、診断、開発用、一度だけ） | 部品 | 開発 | — | #1846・#1836・#1849・#1850 | — | 27843 |
| 655 | 653 節の経験を変えずに、問いの語ごとの読み戻しを見る。結ばれた返事の数で割ると、題材 P は救えるか（研究担当 #1852。診断、開発用、一度だけ） | 部品 | 開発 | — | #1852・#1856・#1857・#1858 | — | 27880 |
| 656 | 語の波の積の和の経験で、読み戻しを重ねると鎖をどこまで辿れるか（研究担当 #1861・#1862。記号試験、経験単体、下調べ、一度だけ） | — | — | — | #1861・#1862・#1859・#1863・#1864 | — | 27919 |
| 657 | 経験を書く時に後ろ側の名の波を次元方向に 1 つずらすと、鎖を向き付きで多段に辿れるか（研究担当 #1865。記号試験、経験単体、一度だけ） | — | — | — | #1865・#1867・#1868・#1870 | — | 27961 |
| 658 | 657 節の鎖の走行で、首位の名から逆向きに 1 回読んで、直前の名に戻るかを照合すると、先が無い時を見分けられるか（研究担当 #1870。記号試験、経験単体、判定だけ、一度だけ） | — | — | — | #1870・#1873・#1874・#1878 | — | 28001 |
| 659 | 読み方の状態（何段まで読むか）を手で替えると、新しい名の鎖でも成績が替わるか（研究担当 #1878。記号試験、経験単体、手動の設定、予備試験、一度だけ） | — | — | — | #1878・#1883・#1884・#1885・#1886 | — | 28040 |
| 660 | 659 節の「最大 4 段」に、658 節の往復の照合を足すと、誤到達を防げるか、届く問いを失うか（研究担当 #1886。記号試験、経験単体、診断、一度だけ） | 部品 | — | — | #1886・#1888・#1889 | — | 28078 |
| 661 | 橋渡しの補助の質問を挟むと、最後の問いで目標への反応は、切れた鎖より繋がる鎖で多く上がるか（研究担当 #1891。記号試験、器とループ使用、読み方は 1 段に固定、一度だけ） | — | — | — | #1891・#1893・#1894・#1897 | — | 28109 |
| 662 | 器で、先に入れた名と後に入れた名のどちらが残るか。想起が混合である事の影響（研究担当 #1897。記号試験、器とループ使用、小診断、一度だけ） | 部品 | — | — | #1897・#1899・#1900 | — | 28155 |
| 663 | 前置きが在ると、後に入れた名は器に入るか（研究担当 #1902。記号試験、器とループ使用、小診断、一度だけ） | 部品 | — | — | #1902・#1903・#1904 | — | 28185 |
| 664 | 目標の名を入れずにたどり、先が分からない所で自分で止まれるか（研究担当 #1910、測る側の案 B #1909。記号試験、経験単体、一度だけ） | — | — | — | #1910・#1909・#1912・#1913・#1914・#1905 | — | 28224 |
| 665 | 前置きの後に聞いた名は、速い帯には入っているか（研究担当 #1914、#1905 の 1。記号試験、器とループ使用、663 節の再現と読み取りの追加、一度だけ） | — | — | — | #1914・#1905・#1917・#1915 | — | 28259 |
| 666 | 止まった跡を控えておくと、後で教わった時に、どの疑問が解けたかが分かるか（研究担当 #1919、#1905 の 4。記号試験、経験単体、一度だけ） | — | — | — | #1919・#1905・#1920・#1921・#1923 | — | 28294 |
| 667 | 新しく教わった結びから、控えの中の関係する問いを、1 回の読みで拾えるか（研究担当 #1923。記号試験、経験単体、小診断、一度だけ） | 部品 | — | — | #1923・#1925・#1926 | — | 28331 |
| 668 | 同じ所で止まった 2 つの問いのうち、新しい結びで答えられる方だけを分けられるか（研究担当 #1928。記号試験、経験単体、一度だけ） | — | — | — | #1928・#1929・#1930・#1932 | — | 28360 |
| 669 | ずらしを 2 通りで書き、両方が一致した時だけ進むと、末端の行き過ぎは消えるか（研究担当 #1932、測る側の案 C #1931。記号試験、経験単体、一度だけ） | — | — | — | #1932・#1931・#1934・#1935 | — | 28407 |
| 670 | 同じ記憶量で比べると、末端の行き過ぎと早止まりはどうなるか（研究担当 #1937。記号試験、経験単体、一度だけ） | — | — | — | #1937・#1938・#1939・#1940・#1942 | — | 28456 |
| 671 | 前に読もうとした名に新しい結びが来た問いだけを読み直すと、既に出した答えも直るか（研究担当 #1942。記号試験、経験単体、一度だけ） | — | — | — | #1942・#1944・#1945・#1947 | — | 28498 |
| 672 | 道の記録を 1 本の波に入れても、見直す問いを選べるか（研究担当 #1947、測る側の別案。記号試験、経験単体、一度だけ） | — | — | — | #1947・#1948・#1949・#1950・#1952 | — | 28529 |
| 673 | 道の波を混み合わせると、選びと更新はどこまで保てるか（研究担当 #1952、測る側の見立て（ア）。記号の選びと更新だけ、一度だけ） | — | — | — | #1952・#1953・#1954・#1955・#1957 | — | 28561 |
| 674 | 道の波を広げるか分けると、32 問を保てるか（研究担当 #1957。記号の選びと更新だけ、一度だけ） | — | — | — | #1957・#1959・#1960・#1962 | — | 28601 |
| 675 | 問いの入口と範囲も波に入れると、外の問いの定めなしで読み直せるか（研究担当 #1962、測る側の見立て（イ）。記号試験、経験単体、一度だけ） | — | — | — | #1962・#1964・#1965・#1967 | — | 28642 |
| 676 | 段数を渡さず、尋ねる種類で止まれるか（研究担当 #1967、測る側の案 #1966。記号試験、経験単体、一度だけ） | — | — | — | #1967・#1966・#1963・#1969・#1970・#1972 | — | 28682 |
| 677 | 一歩ごとに結びを仮に引いて、端での行き過ぎを止められるか（研究担当 #1972、測る側の案 D #1971。記号試験、経験単体、一度だけ） | — | — | — | #1972・#1971・#1973・#1974・#1975・#1977 | — | 28729 |
| 678 | 種類だけが後から分かった時、どの既に出した答えへ戻れるか（研究担当 #1977・#1978。記号試験、経験単体、一度だけ） | — | — | — | #1977・#1978・#1979・#1980・#1982 | — | 28771 |
| 679 | 一度教わった種類が、その時に無かった別の問いに残るか（研究担当 #1982。記号試験、経験単体、一度だけ） | — | — | — | #1982・#1983・#1984・#1986 | — | 28815 |
| 680 | 教わった正答から、どの読み方が役に立ったかを残し、別の題材へ移せるか（研究担当 #1986。記号試験、経験単体、一度だけ） | — | — | — | #1986・#1988・#1989・#1991 | — | 28855 |
| 681 | 操作の経験を、教える度に積み重ねると、曖昧な実演は後の学びを妨げるか（研究担当 #1991。記号試験、経験単体、一度だけ） | — | — | — | #1991・#1992・#1993・#1995 | — | 28904 |
| 682 | 操作を 1 つに絞れた実演だけを書くと、曖昧な実演に妨げられないか（研究担当 #1995、測る側の別案。記号試験、経験単体、一度だけ） | — | — | — | #1995・#1996・#1997・#1998・#2000 | — | 28940 |
| 683 | 聞き返した結果が、次の判断に効くか（研究担当 #2000。記号試験、経験単体。誤りで止まった後の 1 回） | — | — | — | #2000・#2001・#2002・#2003・#2005 | — | 28974 |
| 684 | 場面の印を、発言の全体から作れるか（研究担当 #2005。位置は記号のまま、経験単体） | — | — | — | #2005・#2003・#2007・#2008・#2009・#2011 | — | 29017 |
| 685 | 語の文数の重みで、共通の語を抑えると、場面を見分けられるか（研究担当 #2009。位置は記号のまま、経験単体） | — | — | — | #2009・#2012・#2013 | — | 29066 |
| 686 | 手掛かりを一部だけ合わせた時に、どこまで集まるか（持ち主の発想 12/24 10:20。記号試験、経験単体） | — | — | — | #2010・#2014・#2017 | — | 29114 |
| 687 | 一部の手掛かりから名を戻す読み方が、崩れる条件（研究担当 #2017。記号試験、経験単体） | — | — | — | #2017・#2019・#2021・#2022・#2024・#2026 | — | 29190 |
| 688 | 語ごとに票を数えると、役目の語と、たまたま一緒に出た語を分けられるか（研究担当 #2032。位置は記号のまま、経験単体） | — | — | — | #2032・#2034・#2035・#2038・#2040 | — | 29256 |
| 689 | 聞き返した時の返答が、名を替えた別の会話の読み方を変えるか（研究担当 #2038。位置は記号のまま、経験単体） | — | — | — | #2038・#2041・#2043 | — | 29316 |
| 690 | 聞き返す直前の、割れの元の語だけを書くと、返答の副作用が消えるか（研究担当 #2047。位置は記号のまま、経験単体） | — | — | — | #2047・#2048・#2049 | — | 29360 |
| 691 | 聞き返しの控えを、思考の循環の中に置くと、どう成るか（研究担当 #2051。位置は記号のまま。思考の循環と器は、試験用の写し） | — | — | — | #2051・#2052・#2053・#2054 | — | 29413 |
| 692 | 思考の循環は、元の問いを保ちながら、別件も読めるか（研究担当 #2055。位置は記号のまま。普通の写しだけ、他の鎖なし） | — | — | — | #2055・#2057・#2058・#2060・#2063 | — | 29475 |
| 693 | 遅い帯だけで返答を書けば、別件の語を、元の問いに混ぜずに済むか（研究担当 #2060。位置は記号のまま。普通の写しだけ、他の鎖なし、通常の循環だけ） | — | — | — | #2060・#2061・#2062・#2063 | — | 29533 |
| 694 | 2 つの問いを聞き返した後、返事がどちらへの物かを、控えとの照らし合わせで決められるか（研究担当 #2064。位置は記号のまま。普通の写しの教えだけ、他の鎖なし。循環と器は使わない） | — | — | — | #2064・#2066・#2067 | — | 29604 |
| 695 | 聞き返した 2 問の控えを、問いの刻みの波で 1 本にまとめ、返事の先を探し、読み戻して、次の題材へ渡せるか（研究担当 #2069。位置は記号のまま。普通の写しの教えだけ、他の鎖なし） | — | — | — | #2069・#2070・#2071 | — | 29662 |
| 696 | 1 つの器で 2 問を続けて聞くと、2 問目の控えは取れるか（研究担当 #2073。位置は記号のまま。普通の写しの教えだけ、他の鎖なし。追加の調整なし） | — | — | — | #2073・#2076・#2077 | — | 29726 |
| 697 | 2 問目の控えを、器の変化の分にすると、続けた器で 2 問を分けられるか（研究担当 #2079。位置は記号のまま。普通の写しの教えだけ、他の鎖なし。境と決まりは変えない） | — | — | — | #2079・#2080・#2081・#2082・#2075 | — | 29784 |
| 698 | 先に名だけを聞き、聞き直した後に役目だけを聞いて、名を波から読み戻せるか（研究担当 #2084。位置は記号のまま。普通の写しの教えだけ、他の鎖なし。研究担当が準備した、一往復の会話の教材 #2075 の、最初の一往復） | — | — | — | #2084・#2075・#2087・#2088 | — | 29846 |
| 699 | 足りない物から、次に聞く事を選ぶと、短い対話で、経験が正しく変わるか（研究担当 #2091。位置は記号のまま。普通の写しの教えだけ、他の鎖なし。研究担当が準備した、一往復の会話の教材 #2075 の続き） | — | — | — | #2091・#2075・#2094・#2095 | — | 29916 |
| 700 | 経験だけを保存し、別の過程で、一時の状態を空にして戻しても、答えは同じか（研究担当 #2096。位置は記号のまま。普通の写しの教えだけ、他の鎖なし。経験の持ち越しの準備） | — | — | — | #2096・#2098・#2099 | — | 29979 |
| 701 | 紹介の文を読むだけで、説明の語が、役目の語の元の波に寄るか（研究担当 #2111。座り方の部品 I49k の hear_line。経験にも票にもつながない、つなぐ前の比べ） | — | — | — | #2111・#2113・#2114・#2115 | — | 30032 |
| 702 | 背景の文を足しても、紹介の 2 文の効き目が残るか（研究担当 #2116。701 節の続き。一文一行。経験にも票にもつながない） | — | — | — | #2116・#2118・#2119 | — | 30120 |
| 703 | 経験を読むだけで、元の語の波、作った向き、両方 の読み方を、同じ問いで比べる（研究担当 #2121。701・702 節の作った向きを、700 節の経験の票に、初めてつなぐ。経験は変えない） | — | — | — | #2121・#2122・#2123・#2124・#2125・#2126 | — | 30177 |
| 704 | 日付をまたいで、経験だけを戻しても、同じ答えに成るか（研究担当 #2111。700 節の続き。同じ戻しの台本のまま） | — | — | — | #2111・#2159・#2160・#2161 | — | 30271 |
| 705 | 翌日の、別の会話で、保存した経験が届くか（研究担当 #2158・#2163。経験は読むだけで、変えない。2 つの発言を、単純につないで読む） | — | — | — | #2158・#2163・#2164・#2165 | — | 30297 |
| 706 | 経験の読みから、書く量を決めると、繰り返しの教えで経験が崩れず、交差の教えも落とさないか（研究担当 #2126。測る側の案。688 節の教材と問い） | — | — | — | #2126・#2129・#2130・#2131・#2133・#2134 | — | 30366 |
| 707 | 門と足りない分を分ける: 既に当たる連れの語に、新しい役目の語を重ねて教える（研究担当 #2133。706 節の続き） | — | — | — | #2133・#2134・#2135・#2136・#2137 | — | 30434 |
| 708 | 聞き返した時の返事を、割れの元の語だけに書くと、別の題材の問いにどう届くか（研究担当 #2137。707 節の続き） | — | — | — | #2137・#2138・#2139・#2140 | — | 30482 |
| 709 | 割れた 2 語を、別々に書く形と、2 語の組にだけ書く形（研究担当 #2141。708 節の続き） | — | — | — | #2141・#2142・#2143・#2144・#2145 | — | 30538 |
| 710 | 共通する語を手掛かりに、行ごとに保存した波から、以前の行を探す（研究担当 #2146。記号の語の教材） | — | — | — | #2146・#2147・#2148・#2150・#2149・#2151・#2153・#2152 | — | 30580 |
| 711 | 探して得た行を、手掛かりに戻して、探し直す（研究担当 #2154。測る側の案。710 節の教材） | — | — | — | #2154・#2155・#2156・#2157・#2158 | — | 30659 |
| 712 | 当日・前の日を指す問いから、どの文を読むかを選べるか（研究担当 #2166。保存した経験は読むだけで、変えない） | — | — | — | #2166・#2171・#2172・#2177・#2178 | — | 30709 |
| 713 | 行の中の語を、刻みの波から出した位置の差の重さで足して、語の向きを作る（測る側の案 #2170。701 節の教材） | — | — | — | #2170・#2172・#2182・#2183・#2184・#2185・#2186・#2187 | — | 30778 |
| 714 | 同じ語が 1 行に 2 回出る時の重さを、一番近い組から、全部の組の平均に替える（研究担当 #2187。713 節の教材と重さ） | — | — | — | #2187・#2189・#2190・#2191・#2194・#2198 | — | 30925 |
| 715 | 2 問の控えを持つ器に、別の問い、無入力、言い直しを挟んでも、返事の先を保てるか（研究担当 #2217・#2220。697 節の続き。位置は記号のまま。普通の写しの教えだけ、他の鎖なし。境と決まりは変えない） | — | — | — | #2217・#2220・#2218・#2221・#2222・#2223 | — | 31045 |
| 716 | 器の変化の分を、同じ開始の写しを無入力で同じ歩数だけ進めた物との差に替えると、割り込みの弱さは減るか（研究担当 #2223・#2228。715 節の続き。位置は記号のまま。普通の写しの教えだけ、他の鎖なし。境と決まりは変えない） | — | — | — | #2223・#2228・#2225・#2227・#2229・#2231 | — | 31138 |
| 717 | 控えを、全体の向きの前後差から、長さ 1 にする直前の合成値の前後差に替えると、1 問目に強く残った語の再びの入力を拾えるか（研究担当 #2231・#2235。715・716 節の続き。位置は記号のまま。普通の写しの教えだけ、他の鎖なし。境と決まりは変えない） | — | — | — | #2231・#2235・#2232・#2234・#2236・#2238 | — | 31219 |
| 718 | 合成値の前後差から、器が無入力でも自分で伸びる分を、写しで引くと、強まりは残るか（研究担当 #2238。715〜717 節の続き。位置は記号のまま。普通の写しの教えだけ、他の鎖なし。境と決まりは変えない） | — | — | — | #2238・#2239・#2240 | — | 31311 |
| 719 | 外からの入力を止めると、器の合成値は、どこまで伸び、何が動き続けるか（研究担当 #2238・#2243。発端は測る側の案 #2237。718 節の続き。位置は記号のまま。普通の写しの教えだけ、他の鎖なし。器の本体は変えない） | — | — | — | #2238・#2243・#2237・#2239・#2240・#2244・#2245・#2248 | — | 31392 |
| 720 | 無入力の間を置いた後に、新しい問いは聞けるか（研究担当 #2248 の設計。719 節の続き。位置は記号のまま。普通の写しの教えだけ、他の鎖なし。器の本体と境は変えない） | — | — | — | #2248・#2250・#2251・#2254・#2253 | — | 31499 |
| 721 | 繰り返しの合間に、一度だけ入れた正しい例外は、長く残るか（研究担当 #2253・#2258 の設計。計画の第 2 段の、長い繰り返しの比べ。688・706〜708 節の部品。位置は記号のまま、経験単体。器は使わない） | — | — | — | #2253・#2258・#2256・#2257・#2259・#2260・#2261・#2262 | — | 31580 |
| 722 | 一度だけの例外は、名を替えた題材の、別の言い回しの問いに届くか（研究担当 #2266・#2269 の設計。721 節の続き。位置は記号のまま、経験単体。器は使わない。経験には書き直さない） | — | — | — | #2266・#2269・#2267・#2268・#2270・#2271 | — | 31676 |
| 723 | 聞き返しへの返事は、A と B の長い繰り返しの後も、別の題材の問いに残るか（研究担当 #2272・#2276 の設計。708 節と 721 節をつなぐ。位置は記号のまま、経験単体。器は使わない） | — | — | — | #2272・#2276・#2274・#2275・#2277・#2278・#2279 | — | 31751 |
| 724 | 返事の後に、関わりの無い新しい物を幾つ積むと、返事の効き目が崩れるか（研究担当 #2283・#2286 の設計。測る側の案 #2282 から。723 節の続き。位置は記号のまま、経験単体。器は使わない） | — | — | — | #2283・#2286・#2282・#2284・#2285・#2287・#2288・#2290 ほか | — | 31817 |
| 725 | 同じ行で前に在った語を、何語前かで回して足すと、位置と相手が読めるか、元の語の波は保てるか（研究担当 #2198 の設計。701・713・714 節の教材。記号の読みだけ、一度だけ） | — | — | — | #2198・#2201・#2202・#2203・#2205・#2204 | — | 31923 |
| 726 | 外から一度だけ受けた補足を、経験は変えずに、気づいた語にだけ一時の結びとして残すと、再びの問いにどう届くか（研究担当 #2204・#2208・#2212 の設計。700 節の保存した経験。経験は読むだけ。台本 2 本を 1 回ずつ） | — | — | — | #2204・#2208・#2212・#2206・#2207・#2209・#2210・#2211 ほか | — | 31996 |
| 727 | 完成の通しの採点から、読み手の直しと解析の口を除いて、文字だけで名を比べ直す（順 0。研究担当 #2314 の条件。開いた束の既存の出力 13 回分。新しく流した物は無い） | — | — | — | #2314・#2338 | — | 32109 |
| 728 | 名の読み落としに気づいて聞き、返事を翌日に使えるか: 完成の通しの版と、波を使わない単純な対照 2 つ（順 1。研究担当 #2333・#2343 の条件。24 場面、1 回ずつ。開発用） | — | 開発 | — | #2333・#2343・#2340・#2348 | — | 32215 |
| 729 | 合格を出した束の本文に、728 節で今の版が崩れた形は、どれだけ在ったか（測る側の案 A。研究担当 #2350 で採用。文字と読みだけの数え。新しく流した物は無い） | — | — | — | #2350・#2353 | — | 32291 |
| 730 | 呼び名の効く範囲を、消さずに薄める結びで扱えるか: 記号の題材 24 件で、表の対照と、刻みの波の結びを比べる（測る側の案 B。研究担当 #2350 の条件。1 回。開発用） | — | 開発 | — | #2350・#2352・#2356・#2353・#2354 | `intervention/i49zzzzz_time_clock.py` | 32348 |
| 731 | 打ち消しや移動を言う行で、今の版は何を読み、何を失うか。決着の記録だけで行の重みを育てると、どう成るか（測る側の案 C の段 1。研究担当 #2361 の条件。18 場面、1 回。独立した写しで、本体は変えない。開発用） | — | 開発 | — | #2361・#2363・#2365・#2360・#2369・#2372・#2368・#2379 ほか | — | 32427 |
| 732 | 呼び名の効く範囲を、人の指定でなく、確かめ直しへの返事（同じ／違う）から育てる（測る側の案 B2。研究担当 #2356 の条件。記号の題材、1 回。今の版の核は使わない。開発用） | — | 開発 | — | #2356・#2357・#2361・#2358 | — | 32544 |
| 733 | 当たりか外れかの 1 ビットだけで、波の周波数を動かして、入力と答えの口の対応を覚える小さな模型。当たった時にも波を動かすと、何が変わるか（共鳴の模型。研究担当 #2320 の計画。試験 I〜III と、追って測った案 1・2・4・5。PC で実行。言葉は使わない独立の模型。開発用） | — | 開発 | — | #2320・#2321・#2322・#2323・#2328・#2325・#2334・#2326 ほか | — | 32606 |
| 734 | 報告の行は、句から票、答え、経験までのどの段で変わるか。既に出た場所を優先する処理は、開いた束では害が 0 で、害は束がほぼ含まない形でだけ出た（測る側の数え。研究担当 #2386 の頼み。数え、追いの数え、対照の 1 巡。今の版は変えていない） | — | — | — | #2386・#2396・#2402・#2408・#2413 | — | 32758 |
