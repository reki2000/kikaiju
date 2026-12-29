# kikaiju 機械獣図鑑100

オリジナルデザインの機械獣100種の3Dモデルと、ブラウザで動かすビューア。形状は [sculta](https://github.com/wrong-nebula/sculta) で生成する。16動作×10変化のアニメーションと、自動で視点が切り替わるカメラ演出つき。

- `docs/`: three.jsビューア。`docs/m/*.glb` が100種のモデル（配布用）、`docs/p/*.bin` がビューアの読む軽量版
- `scripts/*.sculta`: 100種のscultaスクリプト（Z-up、+X前方、メートル）
- `src/species.py`: 種の定義（寸法・頭部・装備・配色）。1種はおおむね1〜2行
- `src/plans.py`: 体型の生成器（二足・四足・這行・蛇・飛行・魚・節足・頭足）
- `src/details.py`: エンジン（吸気口・圧縮機・可変ノズル）・配管・ルーバー・標識
- `src/arms.py`: 武装8種と、種ごとの搭載表
- `src/sensors.py`: 固定式アレイ・回転レーダー・投光器・航行灯
- `src/build.py`: ティラノ・オオカミ・トリケラの手作り定義
- `src/pack.py`: sculta出力を軽量化し、骨格定義を同梱するGLB変換

## 機械獣生態紀行

通常起動では、字幕付きの「生態紀行」が全100種を一巡して繰り返す。標準速度で1機あたり約5秒。速度を0にすると停止する。端末で動きの低減を指定している場合は手動で開始する。

- 「生態紀行」では、採食や水飲み、異種間の挨拶、攻撃・回避、群れでの移動を観察できる。機体を一覧から選ぶと、その1機のシナリオに切り替わる。
- 「ドローン」は自動撮影。「固定」は動作中の追従と揺れを止める。機体の交代時は同じ方向から全体が入るよう距離を調整する。ドラッグで視点を変えられる。
- 「背景・自動」は機体ごとの環境を使う。草原・森林・岩山・乾湖・海中を直接選ぶこともできる。
- 「足先」は接地できる足がある機体で、内向き15度から外向き25度まで調整できる。初期値は外向き7度。
- 「手動」で従来の16動作と各10種類の変化を選べる。

字幕と行動の指定は `docs/field.js`、背景の生成は `docs/habitat.js`。環境と小道具はthree.jsの基本形状を使って生成する。外部のモデルやテクスチャは使っていない。

`npm install` 後に `node tools/check-field.mjs` で全機の軽量版を読み込み、紹介順・字幕・姿勢・口先の高さ・足の角度・左右の腕の動きを検査できる。

## GLBについて

KHR_mesh_quantization を使う。関節は階層ノードで、位置は関節の回転中心にある。
骨格・標識・放出口の定義は `asset.extras.rig` に入っている。
アニメーション（16動作×10変化）、標識の図柄、推力炎・弾は含まない（ビューア側の `anim.js` `decals.js` `app.js` で描く）。

## 再生成

```
git clone https://github.com/wrong-nebula/sculta && cd sculta && cargo build --release
export SCULTA=/path/to/sculta/target/release/sculta
python3 src/all.py out docs/m          # 全種（numpyが必要）
python3 src/all.py out docs/m lion     # 1種だけ
```

続けて、ビューア用の軽量版を作り直す。`all.py` は `catalog.json` を書き換えるので、必ずこの後に実行する。

```
npm install
npm run compact                          # docs/m/*.glb → docs/p/*.bin
```

軽量版は、標識の貼り付けと材質ごとの統合を済ませ、左右対称の部品を片側だけ持つ。転送量はgzip済みGLBの約3分の1。

一覧のサムネイル `docs/thumbs.jpg` は `catalog.json` の並び順に10列で並べた画像。種を増減したら作り直す。

## 表示

`docs` で `python3 -m http.server` を実行し、ブラウザで開く。

`docs/` はGitHub Pagesの公開元（main ブランチの /docs）としてそのまま使える構成。

操作: ドラッグで回転、ピンチで拡大（触るとカメラ演出は止まる）。同じ動作をもう一度押すと次の変化に進む。`#lion` のように機体IDをURLに付けると直接開く。

## ライセンス

MIT（コード、scultaスクリプト、3Dモデルを含む）。
