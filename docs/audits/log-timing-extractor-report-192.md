# log-timing-extractor 構築レポート（チケット192）

- slug: u-hazel-marten-61-8892-smallest-log-timing-extractor-2f77fd34
- ブランチ: maint/log-timing-extractor-build-192
- 状態: 作業中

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
