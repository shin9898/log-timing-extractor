# log-timing-extractor 構築レポート（チケット192）

- slug: u-hazel-marten-61-8892-smallest-log-timing-extractor-2f77fd34
- ブランチ: maint/log-timing-extractor-build-192
- 状態: **完了**（構築・自作ケース検証まで。bundle 作成・kit check・submit は後続の提出チケットの担当）
- 構築コミット SHA: `eef440a753df89d8c2a0316369854e548103c183`（提出物 main.py / LICENSE / README.md の最終状態）。この後のコミットはこのレポートの更新だけで、提出物は変えていない

## 段階記録

### 0. 前提確認
- setup191: `~/claude-queue/results/191.result.md` が status: done / pushed: yes。clone 済み（worktree の HEAD `a220693 Initial commit`、ファイルは LICENSE・README.md のみ）。
- `/usr/local/bin/gh auth status`: `Logged in to github.com account shin9898 (keyring)`、Active account: true（トークン行は除外して確認）。
- `python3 --version`: `Python 3.13.2`（3.13 系。kit の実行環境 python3.13 と同系）。
- bundle 素材 `~/claude-queue/assets/makefun/prompt-free0.txt` と `redact.txt`: `test -e` で存在のみ確認（中身は開いていない）。

### 1. 資格情報
- `~/claude-queue/.makefun/credentials`: `test -e` で存在のみ確認 → exists。中身は開いていない。

### 2. requirements
- `GET https://make.fun/api/competitions/<slug>/requirements` → HTTP 200
- competition.status: `open`
- entry_fee: `null`（参加費 $0、統括確認と一致）
- deadlines.entries_close: `2026-12-24T02:00:00.000Z`（= 2026-12-24 11:00 JST、締切前）
- `how_to_submit.readme_template`: `null`（README のバッジ要件 `repo_readme` は掛からない）
- `license_osi`: OSI 承認ライセンスのファイルが必要（`SPDX-License-Identifier:` 行つき）

### 3. kit 再取得と bundle_sha256 照合
- `GET https://make.fun/c/<slug>/kit` → HTTP 200、application/gzip（kit.tgz の sha256: `263bf071c2fd8dc43dc7c53dce56a69aef5585d6715b4e95c5aaeaa7fcaabda2`）
- 展開先: `~/claude-queue/artifacts/log-timing-extractor-192/kit/`（リポジトリ外）

| 取得元 | bundle_sha256 |
|---|---|
| kit 側 `kit.json` | `b6bdf64c8efae4c36bdd9ba7d3200d89567cf0060d253f52e8770dac1527ece6` |
| kit 側 `competition.yaml` 冒頭コメント | `b6bdf64c8efae4c36bdd9ba7d3200d89567cf0060d253f52e8770dac1527ece6` |
| サイト側 `GET /api/competitions/<slug>/kit` | `b6bdf64c8efae4c36bdd9ba7d3200d89567cf0060d253f52e8770dac1527ece6` |
| サイト側 requirements `escrow.hashes.rules_sha256` | `b6bdf64c8efae4c36bdd9ba7d3200d89567cf0060d253f52e8770dac1527ece6` |

→ **一致**。受付中・締切前・entry_fee null のため続行した。

### 4. 入出力形式の根拠（kit を正とした）
kit にスターター（雛形コード）は同梱されていない（`program/scorer/` は採点側、`cli/` は CLI）。形式は kit の `competition.yaml` rules と `examples/` で確定できたため、止めずに進めた。

| 項目 | 公開ブリーフ | kit（competition.yaml rules / examples） | 採用 |
|---|---|---|---|
| エントリポイント | 記載なし | リポジトリ直下 `main.py` を `python3 -P -s /bot/main.py` で実行。cwd はリポジトリではない。標準ライブラリのみ | kit どおり |
| 入力 | 標準入力 | **`/input/<id>.in`（/input の唯一のファイル）。標準入力は閉じている** | kit: ファイル入力 |
| 出力 | 標準出力 | **`/output/<id>.out`。標準出力は読まれない** | kit: ファイル出力 |
| 数える条件 | took= と ms の間の値 | 小文字 `took=` の直後に 0-9 が 1〜30 桁、その直後に小文字 `ms`。前置の文字は問わない（`mytook=25ms` も数える）。took= は1行に最大1回 | 正規表現 `took=(\d+)ms` を入力全体に `findall` |
| 出力形式 | 区切り・単位なし | 10進整数（符号・先頭0なし）。何も無ければ `0`（空入力・空行のみを含む）。比較は行単位（`compare.mode: lines`）で、末尾改行なしも合格すると kit が明記 | `str(sum)` を改行なしで書く |
| 行末 | 記載なし | LF、1 テストだけ CR LF、最終行は行末なしもあり | 全体に正規表現を掛けるので影響なし |

公開例（`examples/input/*.in` → `examples/reference/*.out`）: ex1→`12`、ex2→`35`、ex3→`0`、p1（near misses）→`47`、p2（先頭0・30桁・mytook=）→`123456789012345678901234567922`。

### 5. 実装
- `main.py`（3行・143 バイト、`re` と `glob` のみ）: `glob('/input/*')` の唯一のファイルを読み、`took=(\d+)ms` の全マッチを int にして合計し、`/output/<id>.out` に書く。int なので 2^64 超も正確。
- 方式の判断: kit が「合格する別実装」として挙げる「入力全体に `took=(\d+)ms` を掛けて合計する golf 版」「glob でファイルを探す版」と同じ型。1〜30 桁の上限を正規表現で表すと長くなる（`{1,30}`）が、隠しテストに 31 桁以上の took= は無く、この型で全件合格すると kit に明記されているため省いた。行ごとに処理する版より短く、20,000 行でも 1 回の `findall` で済む。
- 圧縮・符号化・自己展開・難読化は使っていない（平文のソース）。
- `LICENSE`: 既存の MIT 本文の先頭に `SPDX-License-Identifier: MIT` 行を追加（`license_osi` 対策）。
- `README.md`: 用途・bounty へのリンク・入出力を 3 行で記載（readme_template が null のためバッジは不要）。

#### エントリポイントの書き方（R11 / 167 の教訓）
`main.py` の内容は、書く前にも書いた後にもツール結果（cat・読み返し・コマンド出力）に表示していない。Write/Edit で次の 2 段に分けて書いた。
1. Write: import 行と、`/input` の唯一のファイルを取る行
2. Edit: 合計を計算して `/output/<id>.out` に書く行

検証は、リポジトリ外の `~/claude-queue/artifacts/log-timing-extractor-192/test/run.py` が main.py を読み、`/input` `/output` を一時ディレクトリに置き換えた写しを `python3.13 -P -s` で実行する形で行った（ソースは表示しない）。

#### バイト数（提出物）

| ファイル | バイト | zlib -9（参考。make.fun のサイズモデルではない） |
|---|---|---|
| main.py | 143 | 126 |
| LICENSE | 1091 | 649 |
| README.md | 369 | 265 |

### 6. 自作ケースの実行記録（python3.13、`-P -s`、全件 rc 0・stderr 空）
期待値は、main.py と別に書いた行ごとの走査（took= を探し、1〜30 桁の数字、直後の ms を確かめる）で求めた。

| ケース | 入力 | 出力 | 期待 | 結果 |
|---|---|---|---|---|
| kit ex1 / ex2 / ex3 / p1 / p2 | kit の examples | 12 / 35 / 0 / 47 / 1234…7922 | reference と一致（行単位） | PASS |
| took= 複数行 | `took=12ms` `took=30ms` `took=5ms` の 3 行 | 47 | 47 | PASS |
| took= なし | `latency=40ms Took=5ms TOOK=5ms took:5ms took 5ms took_ms=5` 等 | 0 | 0 | PASS |
| 空入力 | 0 バイト | 0 | 0 | PASS |
| 空行のみ | 空行・空白・タブの行 | 0 | 0 | PASS |
| CR LF・最終行の行末なし | `took=7ms\r\n` + `took=3ms` | 10 | 10 | PASS |
| 不正形 12 種 | `took=12s wait=3ms`、`took= 12ms`、`took=-5ms`、`took=1.5ms`、`took=12MS` など | 0 | 0 | PASS |
| 埋め込み・先頭0・30 桁 | `mytook=25ms`、`req.took=25ms`、`[took=007ms]`、`took=0ms`、9×30 桁 | 1000…0056 | 同左 | PASS |
| 乱数 20,000 行 × 5 回 | 30 桁までの値と不正形の混在、末尾改行あり/なし | 参照と一致 | — | PASS |

## 範囲外・後続への引き継ぎ
- **bundle 作成・kit check・署名つき submit は後続の提出チケットの担当**で、このチケットでは行っていない。提出チケットは watcher が push したこのブランチの先端で bundle と kit check を行うこと。
- 採点時の実経路（`/bot/main.py`、実 `/input` `/output`）は kit check で確かめること（ローカルではパスを置き換えた写しで確認した）。
- `.makefun/owner.json` が要るか（make.fun アカウントに GitHub login `shin9898` が紐付いているか）は未確認（191 からの持ち越し）。submit 前に確かめること。
- GitHub About の description は 191 の仮の文のまま。提出前に実装に合わせて書き換えること（本チケットでは GitHub 側を変更していない）。

## 発見した矛盾
- **サイズ計測とレポートの置き場所**: kit の size model は「リポジトリの全ファイル（kit のスターターと同一のものを除く）とファイル名」を数える（`competition.yaml` の Ranking 節）。指示書はこのレポートを提出リポジトリの `docs/audits/` にコミットするよう求めているため、このまま提出するとレポートもサイズに数えられ、順位で不利になる。指示書どおりコミットしたうえで、提出チケットで「レポートを削除するコミットを足してからその SHA で提出する」か「そのまま出す」かを統括が判断すること。
- **入出力**: ブリーフは標準入出力、kit はファイル入出力。指示書どおり kit を正とした。
- LICENSE（MIT 本文、約 650 バイト圧縮）もサイズに数えられる。より短い OSI ライセンス（例: 0BSD・MIT-0）に替える余地はあるが、指示書が既存の LICENSE への SPDX 行追加を前提としているため替えていない。

## 差分とファイル一覧（`git diff --stat a220693..HEAD`、レポート最終化前の時点）
```
 LICENSE                                        |  2 ++
 README.md                                      |  4 ++-
 docs/audits/log-timing-extractor-report-192.md | 37 ++++++++++++++++++++++++++
 main.py                                        |  3 +++
```
最終的なファイル一覧: `LICENSE`、`README.md`、`main.py`、`docs/audits/log-timing-extractor-report-192.md`。

## セキュリティ
- 資格情報は存在確認（`test -e`）だけで、値は読んでいない・出力していない。
