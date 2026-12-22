# 動作確認と再検査

Linux x86-64、Python 3.12、Node.js 24の作業環境で、セットアップ後に13種類の `python studio.py test 名前` を再実行した結果です。OSをまたいだ動作、制作時間の短縮、生成物の商用利用可否は未確認です。

| 名前 | 合格を確認した範囲 |
|---|---|
| web | Three.jsの箱の頂点属性が24件 |
| canvas | Motion CanvasのVector2とRectを使うコードをesbuildでバンドル |
| remotion | 0〜10の中点を0.5に補間 |
| hyper | CLI 0.10.59で検査用HTMLをlintし、エラーと警告が0件 |
| meshy | Meshy MCP 0.7.0をビルド。模擬応答の公式テスト32件が合格。外部生成は未実施 |
| video | MoviePyで連結した2つの色面を時刻指定で確認 |
| blender-mcp | 2.7.0で安全モードを確認。無害な例を構文検査し、19のツール定義を読み込み。アドオン未接続 |
| demucs | [原作者が案内する後継版](https://github.com/adefossez/demucs) 4.1.0。未学習モデルにダミー信号を入れ、4パート・2チャンネル・44,100サンプルの有限値を確認。分離品質は未検証 |
| rea | 取得したREA VideoのPythonモジュールを読み込み |
| manim / manimgl / rembg | 各環境で依存の整合性とインストール版を確認。描画やモデル推論は検査対象外 |
| comfy | CPU版PyTorchとComfyUIの引数処理を読み込み。画像生成は未検証 |

## 映像の検査

[無音の検査用HTML](examples/pulse/index.html) では、0.5、1.5、2.5秒に左から順にランプを点灯させます。ChromeまたはChromiumとFFmpeg、ffprobeを別途用意します。ブラウザの場所は必要に応じて環境変数 `HYPERFRAMES_BROWSER_PATH` で指定します。

```sh
python studio.py setup hyper
node .local/packages/hyper/node_modules/hyperframes/bin/hyperframes.mjs check examples/pulse
node .local/packages/hyper/node_modules/hyperframes/bin/hyperframes.mjs render examples/pulse --fps 24 --workers 1 -o .local/pulse.mp4
python tests/frames.py
```

1280×720、24fps、3秒、全72フレームを復号し、先頭を0とした12、36、60フレーム目から点灯することを検証しました。音声や歌詞との対応はこの検査の対象外です。検証時はChromiumのサンドボックスが起動せず、CLIが自動的に無効の状態で続行しました。自作した検査例だけで実行し、この条件で未検証のHTMLを開かないでください。

## ゲームの検査

```sh
python studio.py game
python tests/game.py
```

2行目はPython版PlaywrightとChromiumを用意した環境で使います。必要に応じて `STUDIO_CHROME` で実行ファイルを指定します。検査時だけループバックで配信し、ブラウザから他のホストへの要求を遮断します。エンジンが仮想ポインターを隠した直後は入力を受け付けないため、クリック前に待機します。

点灯で `1 / north`、消灯で `0 / south`、再選択で `-1 / select` を確認しました。修正後に3回連続で合格しました。ゲーム本体を再配布する場合は [ティラノスクリプトの条件](https://github.com/ShikemokuMK/tyranoscript/blob/4868f30bca2d9bfdfd8239d9d1471e0ce7381730/LICENCE.txt) を確認してください。

## 追加取得の検査

```sh
python studio.py fetch classic design sfx
python tests/extras.py
```

Node.js 24を使用。OpenCut Classicはベジェ補間4点を検査しました。NodeがTypeScriptのモジュール形式を再判定する警告が出ました。編集アプリは起動していません。Superdesignの後継スキルは説明文書3点の存在を確認し、自動登録やログインは行っていません。SFX Kitは320点のハッシュを配布元の一覧と照合しました。

## 保留した機能

- [Wan2.2](https://github.com/Wan-Video/Wan2.2#quickstart)、[TRELLIS.2](https://github.com/microsoft/TRELLIS.2)、[UniRig](https://github.com/VAST-AI-Research/UniRig#system-requirements) はGPUと重みの要件を満たす環境で改めて判断します。
- [Fish Speech](https://github.com/fishaudio/fish-speech/blob/0f8a12e8a651062fdee9c33a894bdccd3a8513f1/docs/en/install.md)、[Chatterbox](https://github.com/resemble-ai/chatterbox)、[AudioCraft](https://github.com/facebookresearch/audiocraft/blob/main/LICENSE_weights) はそれぞれモデルの条件、保守終了、非商用条件を考慮して自動導入を見送りました。声の利用には別途同意と権利の確認が必要です。
