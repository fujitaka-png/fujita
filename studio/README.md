# Creative Studio

HTML、UI、アニメMV、単体アニメ、ゲームの制作に使う取得先、作業手順、動作テストをまとめたフォルダです。必要な機能を選んで準備します。リポジトリを取得しただけでは、追加ソフトのインストールやサービスへの接続は始まりません。

[59件と関連4件の取得元](CATALOG.md) · [機械可読の一覧](catalog.json) · [検証結果と制限](VERIFICATION.md)

## 最初の確認

`studio` ディレクトリで次のコマンドを実行します。検証にはLinux、Python 3.12、Git、Node.js 24とnpmを使いました。最初の2つのコマンドはPythonの標準ライブラリだけで動き、ネットワークを使いません。環境によって `python` を `python3` に読み替えてください。

```sh
python studio.py check
python studio.py list
```

`check` は台帳と依存リストの形式、コマンドの所在を確認します。実際の導入には次の操作を使い分けます。

| 目的 | コマンド例 | 結果 |
|---|---|---|
| GitHubから資料を取得 | `python studio.py fetch 31 50` | 指定したコミットのリポジトリを `.local/refs/` に取得 |
| 1種類の環境を作成 | `python studio.py setup web` | 専用の `.local/packages/web/` を作り、対応する検査を実行 |
| 導入済みの環境を再検査 | `python studio.py test web` | 依存の再導入なしで、同じ検査を再実行 |
| ティラノの検査用ゲームを準備 | `python studio.py game` | 公式エンジンと独立した分岐例を `.local/game/` に配置 |

`fetch` は資料目的でもリポジトリのファイルをまとめて取得します。モデルやサブモジュールを別途セットアップする操作は含みません。大きなリポジトリや個別の使用条件があります。先に [台帳](CATALOG.md) で対象を確認してください。

## 分野別の入口

| 制作手順 | 最初に試すこと | 仕上がりの判断 |
|---|---|---|
| [HTMLページ](.agents/skills/studio-html/SKILL.md) | `setup web`、配色資料は `fetch 50` | 小さい画面でも名前、強み、制約が順に読める |
| [UI](.agents/skills/studio-ui/SKILL.md) | `setup web`、部品の参考は `fetch 40 41` | 選択、確定、取消が区別でき、連打で二重確定しない |
| [アニメMV](.agents/skills/studio-anime-mv/SKILL.md) | `setup hyper`、効果音は `fetch sfx` | 歌詞の意味と動作の頂点が合い、表示時間も足りる |
| [単体アニメ](.agents/skills/studio-acting/SKILL.md) | `setup canvas`、動きの資料は `fetch 31` | 無音で意図が伝わり、速い動きでも形と接触が保たれる |
| [ゲーム](.agents/skills/studio-game/SKILL.md) | `game` と [分岐例](examples/first.ks) | 選択とフラグ、遷移先、再選択後の状態が一致する |

表の短いコマンドには先頭に `python studio.py` を付けます。各手順書はこのフォルダで利用するプロジェクト用です。Codexで自動検出されない場合もリンク先を読めます。

## 13種類のセットアップ

- **Node.js**　`web`、`canvas`、`hyper`、`remotion`、`meshy`。Node.js 22以上とnpmが必要です。npmのライフサイクルスクリプトは無効にし、Meshyだけは明示的にTypeScriptをビルドします。
- **Python**　`video`、`blender-mcp`、`demucs`、`manim`、`manimgl`、`rea`、`rembg`、`comfy`。それぞれ別の仮想環境を使います。Manim系ではネイティブビルドが発生し、Cairo、Pangoの開発ファイルやコンパイラが必要になる場合があります。
- **容量の大きい構成**　DemucsとComfyUIはCPU版PyTorchを使い、依存だけでもGB単位になる場合があります。学習済みモデルは別です。ComfyUIのサーバーや外部ノードは自動起動しません。
- **接続が必要な操作**　取得時にはGitHub、npm、PyPI、PyTorchの配布元などを利用します。Blender MCPはツール定義の検査まで、Meshy MCPは模擬応答のテストまでです。APIキー、課金、有料生成、Blenderへの接続は不要です。安全モードだけでは実行を完全に隔離できません。
- **取得と実行の違い**　59件すべての取得元を記録し、24件に対応するセットアップ名を付けています。同じ環境を使うツールがあります。空欄の項目はソースや資料の取得までです。依存バージョンの固定は第三者コードの安全性や権利の保証にはなりません。

## 作業と片付け

新しい作業は `work/` で分けます。設定ファイル、各種キャッシュ、素材、依存、モデル、出力物を公開しないよう、追加前には `git diff --cached --name-only` を確認してください。Gitの除外設定だけでは機密情報は保護できません。

取得済みのリポジトリの版や変更、既存のセットアップ先を検出すると上書きせずに停止します。必要なデータを退避してから、対象の `.local/packages/名前` または `.local/refs/ID` を移動し、準備をやり直せます。仮想環境は移動先で再作成してください。パッケージマネージャーの共有キャッシュは残る場合があります。
