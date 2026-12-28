# 分解できる人体模型

クリックで分解できる、ブラウザで動く3Dの人体模型です。骨・筋肉・臓器・脳・血管・神経の983パーツに、日本語名・英語名・働きの解説が付いています。

**公開ページ: https://cent11363.github.io/human-body-model/**

![筋肉、骨格、内臓、血管、神経を横に並べた画面](screenshot.png)

**鶏版: https://cent11363.github.io/human-body-model/chicken/**([説明](chicken/README.md))

## できること

- パーツを1つずつ、左右セットで、または系統ごとに外す・動かす・戻す
- 全身を広げる、系統を横に並べる、外側からめくる、断面で切る
- 血液の循環、呼吸、消化など9テーマの「しくみ」解説
- 日本語・英語・支配神経での検索
- スマホ(縦・横)、タブレット、パソコンの画面幅に対応

## 手元での動かし方

`fetch` でデータを読むため、`index.html` を直接開いても動きません。簡易サーバーを使います。

```sh
python3 -m http.server 8000
# http://localhost:8000 を開く
```

three.js と meshoptimizer(どちらも MIT)は CDN から読み込むので、ネット接続が必要です。

## 構成

| 場所 | 内容 |
|---|---|
| `index.html` `app.js` `tours.js` | 画面、3D表示と操作、「しくみ」の台本 |
| `data/` | 加工済みの3Dデータ |
| `chicken/` | 鶏版の模型一式 |
| `tools/` | 原データから `data/` を作り直すスクリプト |

作り直すには Python 3 と Node.js が必要です。

```sh
pip install -r tools/requirements.txt
tools/build.sh
```

## 注意

- 学習用です。診断や治療には使えません。日本語名と解説は専門家の監修を受けていません。
- 形は成人男性1体のものです。リンパ管、女性の生殖器、内耳などは含みません。
- 末梢神経、四肢の血管、脊髄、甲状腺、舌などは位置を推定した模式図で、画面にも「模式図」と表示されます。

## ライセンス

人体の3Dデータ: BodyParts3D, © The Database Center for Life Science licensed under CC Attribution-Share Alike 2.1 Japan

鶏版の3Dデータは独自に作ったもので、BodyParts3D を使っていません。

変更点と条件は [LICENSE-DATA.md](LICENSE-DATA.md) を見てください。プログラム部分のライセンスは未設定です。
